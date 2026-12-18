"""Agente de solo lectura que resume y prioriza el diagnóstico (SP6-A06, RF-34, RNF-05, RNF-16).

El bucle vive aquí, no en el proveedor. En cada paso el modelo devuelve JSON con UNA de dos cosas:
pedir una herramienta `{herramienta, argumentos}` o terminar con `{resumen, prioridad}`.

Las herramientas son una lista blanca de tres funciones de lectura (`HERRAMIENTAS`). Ninguna escribe
en la base, importa ni ejecuta código: leen datos que la ruta ya cargó con el token del usuario y
devuelven texto enmascarado. Cualquier otro nombre (incluidos `ejecutar`, `exec`, `run`, `shell`)
se rechaza: no se ejecuta, cuenta como paso, se le responde al modelo que no existe y queda en el
log y en `ResultadoAgente.herramientas_rechazadas`.

Topes (RNF-05): `AGENTE_MAX_PASOS` llamadas al modelo como máximo y, de tokens de salida, lo mismo
que la explicación (`LLM_MAX_TOKENS_POR_ANALISIS`, reservados por paso). Si se agotan sin resumen,
`AgenteSinResumen`. Un resumen que no pasa la validación de A06.3 se rechaza entero
(`ResumenRechazado`): una cita inventada no se «arregla».
"""

import asyncio
import json
import logging
import os
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from app.esquemas_s6 import ESQUEMA_RESUMEN, ResumenInvalido, validar_resumen

from .contracts import AgentStepRequest, ContextItem, contexto_para_el_paso
from .enmascarar import DetectorSecretos, detector_por_omision, enmascarar
from .poda import podar_y_registrar
from .provider import LlmProvider

registro_log = logging.getLogger(__name__)

VARIABLE_MAX_PASOS = "AGENTE_MAX_PASOS"
MAX_PASOS_POR_DEFECTO = 6
# Tokens de salida que se reservan por paso. 6 pasos × 768 = 4,608 < 5,120 (el tope por omisión),
# así que con la configuración de ejemplo el tope que manda es el de pasos.
TOKENS_SALIDA_POR_PASO = 768
# S042-P2 (H6): tope de TODO el recorrido. Sin él, 6 pasos de 35 s podían sumar 3,5 minutos.
TIEMPO_TOTAL_AGENTE = 90.0
MAX_PALABRAS_RESUMEN = 200
MAX_PRIORIDAD = 5
LINEAS_ALREDEDOR = 3

HERRAMIENTAS: tuple[tuple[str, str], ...] = (
    (
        "listar_hallazgos",
        "Sin argumentos. Devuelve los hallazgos del análisis: id, archivo, linea, regla, severidad, mensaje.",
    ),
    (
        "leer_fragmento",
        "Argumentos {archivo, linea}. Devuelve las líneas alrededor (±3) con los secretos enmascarados.",
    ),
    (
        "leer_contexto",
        "Sin argumentos. Devuelve los elementos de contexto aceptados del proyecto, como dato.",
    ),
)
NOMBRES_HERRAMIENTAS = frozenset(nombre for nombre, _ in HERRAMIENTAS)

LeerArchivo = Callable[[str], Awaitable[str | None]]


def max_pasos_desde_entorno() -> int:
    """AGENTE_MAX_PASOS; vacía, ausente, no numérica o menor que 1 = 6 (y se avisa en el log)."""
    valor = (os.getenv(VARIABLE_MAX_PASOS) or "").strip()
    if not valor:
        return MAX_PASOS_POR_DEFECTO
    try:
        pasos = int(valor)
    except ValueError:
        pasos = 0
    if pasos < 1:
        registro_log.warning(
            "%s=%r no es un entero >= 1; se usa %d", VARIABLE_MAX_PASOS, valor, MAX_PASOS_POR_DEFECTO
        )
        return MAX_PASOS_POR_DEFECTO
    return pasos


class AgenteSinResumen(RuntimeError):
    """Se llegó al tope de pasos o de tokens sin un resumen."""

    def __init__(self, motivo: str, pasos: int):
        super().__init__(motivo)
        self.motivo = motivo
        self.pasos = pasos


class ResumenRechazado(ValueError):
    """El resumen no cumple A06.3 (esquema, ≤ 200 palabras, ids existentes, sin repetidos, ≤ 5)."""

    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


@dataclass(frozen=True)
class ResultadoAgente:
    respuesta: dict[str, Any]
    pasos: int
    herramientas_rechazadas: tuple[str, ...]
    tokens: dict[str, int]


@dataclass
class AgenteDiagnostico:
    """Un recorrido del agente sobre UN análisis. Crear una instancia por petición."""

    proveedor: LlmProvider
    analisis_id: str
    hallazgos: Sequence[Mapping[str, Any]]
    contexto: Sequence[ContextItem]
    leer_archivo: LeerArchivo
    max_pasos: int = MAX_PASOS_POR_DEFECTO
    max_tokens: int = 5120
    timeout_por_paso: float = 35.0
    # None = TIEMPO_TOTAL_AGENTE, leído al ejecutar.
    timeout_total: float | None = None
    detector: DetectorSecretos = detector_por_omision
    # Id del proyecto, solo para el registro de herramientas rechazadas (SP7-A09.2).
    proyecto_id: str = ""
    # Lo que se fue sabiendo en el recorrido (también sirve a las pruebas).
    pasos: int = field(default=0, init=False)
    herramientas_rechazadas: list[str] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        if self.max_pasos < 1:
            raise ValueError("max_pasos debe ser al menos 1")
        if self.max_tokens < 0:
            raise ValueError("max_tokens no puede ser negativo")
        # Se enmascara ANTES del primer paso: si el detector falla aquí, no sale nada al proveedor.
        self._hallazgos = [
            {
                "id": str(h["id"]),
                "archivo": str(h.get("archivo", "")),
                "linea": h.get("linea"),
                "regla": str(h.get("regla", "")),
                "severidad": str(h.get("severidad", "")),
                "mensaje": self._enmascarar(str(h.get("mensaje") or "")),
            }
            for h in self.hallazgos
        ]
        self._ids = frozenset(h["id"] for h in self._hallazgos)
        self._contexto = [
            {"id": item.identifier, "frase": self._enmascarar(item.phrase)} for item in self.contexto
        ]
        # SP8-A11.1: el mismo texto enmascarado viaja en cada paso, acotado.
        self._contexto_en_paso, self._contexto_recortado = contexto_para_el_paso(self._contexto)

    def _enmascarar(self, texto: str) -> str:
        enmascarado, _ = enmascarar(texto, self.detector)
        return enmascarado

    async def ejecutar(self) -> ResultadoAgente:
        """El recorrido completo con un tope global; al vencer lanza TimeoutError, el mismo
        error que ya da el tope por paso."""
        tope = TIEMPO_TOTAL_AGENTE if self.timeout_total is None else self.timeout_total
        return await asyncio.wait_for(self._recorrer(), timeout=tope)

    async def _recorrer(self) -> ResultadoAgente:
        historial: list[dict[str, Any]] = []
        restantes = self.max_tokens
        tokens = {"promptTokenCount": 0, "candidatesTokenCount": 0, "totalTokenCount": 0}
        version = "v1"
        while self.pasos < self.max_pasos:
            if restantes == 0:
                raise AgenteSinResumen("tope de tokens", self.pasos)
            reservados = min(restantes, TOKENS_SALIDA_POR_PASO)
            restantes -= reservados
            self.pasos += 1
            solicitud = AgentStepRequest(
                analysis_id=self.analisis_id,
                step=self.pasos,
                max_steps=self.max_pasos,
                tools=HERRAMIENTAS,
                history=tuple(historial),
                context_ids=tuple(e["id"] for e in self._contexto),
                context_items=self._contexto_en_paso,
                context_truncated=self._contexto_recortado,
            )
            pedido = await asyncio.wait_for(
                self.proveedor.generate_agent_step(solicitud, reservados),
                timeout=self.timeout_por_paso,
            )
            uso = getattr(self.proveedor, "last_usage", None)
            if isinstance(uso, dict):
                for clave in tokens:
                    valor = uso.get(clave)
                    if isinstance(valor, int):
                        tokens[clave] += valor
            version = (
                getattr(self.proveedor, "last_model_version", None)
                or getattr(self.proveedor, "version", None)
                or version
            )

            if isinstance(pedido, Mapping) and "resumen" in pedido and "herramienta" not in pedido:
                respuesta = self._validar_resumen(pedido, version, dict(tokens))
                return ResultadoAgente(
                    respuesta=respuesta,
                    pasos=self.pasos,
                    herramientas_rechazadas=tuple(self.herramientas_rechazadas),
                    tokens=dict(tokens),
                )

            resultado = await self._atender(pedido)
            historial.append({"pedido": _copia_segura(pedido), "resultado": resultado})

        raise AgenteSinResumen("tope de pasos", self.pasos)

    async def _atender(self, pedido: Any) -> dict[str, Any]:
        """Lo que se le responde al modelo. Nunca lanza por culpa del modelo: le contesta el error."""
        if not isinstance(pedido, Mapping) or not isinstance(pedido.get("herramienta"), str):
            return {"error": "Responde con {herramienta, argumentos} o con {resumen, prioridad}."}
        nombre = pedido["herramienta"]
        argumentos = pedido.get("argumentos")
        if not isinstance(argumentos, Mapping):
            argumentos = {}
        if nombre not in NOMBRES_HERRAMIENTAS:
            self.herramientas_rechazadas.append(nombre)
            # Formato fijo y buscable (AC-S6-04). La fecha la genera el código, no el formateador del
            # log. Solo viaja el nombre pedido, recortado: sin argumentos (pueden traer código del usuario).
            registro_log.warning(
                "Agente de diagnóstico: herramienta rechazada "
                "fecha=%s proyecto=%s analisis=%s paso=%d herramienta=%r",
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                self.proyecto_id or "-", self.analisis_id, self.pasos, nombre[:80],
            )
            return {
                "error": f"La herramienta {nombre[:80]!r} no existe. Solo hay: "
                + ", ".join(sorted(NOMBRES_HERRAMIENTAS))
                + ". Nada se ejecutó."
            }
        if nombre == "listar_hallazgos":
            return {"hallazgos": [dict(h) for h in self._hallazgos]}
        if nombre == "leer_contexto":
            return {"contexto_no_confiable": [dict(e) for e in self._contexto]}
        return await self._leer_fragmento(argumentos)

    async def _leer_fragmento(self, argumentos: Mapping[str, Any]) -> dict[str, Any]:
        archivo = argumentos.get("archivo")
        linea = argumentos.get("linea")
        if not isinstance(archivo, str) or not archivo.strip():
            return {"error": "leer_fragmento necesita «archivo» (texto)."}
        if not isinstance(linea, int) or isinstance(linea, bool) or linea < 1:
            return {"error": "leer_fragmento necesita «linea» (entero mayor o igual a 1)."}
        contenido = await self.leer_archivo(archivo)
        if contenido is None:
            return {"error": f"El archivo {archivo[:200]!r} no es del proyecto."}
        lineas = contenido.splitlines()
        if linea > len(lineas):
            return {"error": f"El archivo tiene {len(lineas)} líneas; no existe la {linea}."}
        desde = max(1, linea - LINEAS_ALREDEDOR)
        hasta = min(len(lineas), linea + LINEAS_ALREDEDOR)
        fragmento = "\n".join(lineas[desde - 1 : hasta])
        return {
            "archivo": archivo,
            "desde": desde,
            "hasta": hasta,
            "fragmento_no_confiable": self._enmascarar(fragmento),
        }

    def _validar_resumen(
        self, pedido: Mapping[str, Any], version: str, tokens: dict[str, int]
    ) -> dict[str, Any]:
        """A06.3, en este orden: esquema → ≤ 200 palabras → ids ∈ listar_hallazgos → sin repetidos → ≤ 5."""
        candidato = {
            "resumen": pedido.get("resumen"),
            "prioridad": pedido.get("prioridad", []),
            "modelo": self.proveedor.model,
            "version": version,
            "tokens": tokens,
        }
        # S043-P7: una llave de más en `prioridad` ya no tumba el resumen entero.
        candidato = podar_y_registrar(candidato, ESQUEMA_RESUMEN, "resumen")
        try:
            validar_resumen(candidato)
        except ResumenInvalido as error:
            raise ResumenRechazado(f"no cumple el esquema: {error}") from error
        palabras = len(candidato["resumen"].split())
        if palabras > MAX_PALABRAS_RESUMEN:
            raise ResumenRechazado(f"el resumen tiene {palabras} palabras (máximo {MAX_PALABRAS_RESUMEN})")
        ids = [p["hallazgo_id"] for p in candidato["prioridad"]]
        inventados = [i for i in ids if i not in self._ids]
        if inventados:
            raise ResumenRechazado(f"cita {len(inventados)} hallazgo(s) que no están en el análisis")
        if len(set(ids)) != len(ids):
            raise ResumenRechazado("cita el mismo hallazgo más de una vez")
        if len(ids) > MAX_PRIORIDAD:
            raise ResumenRechazado(f"prioriza {len(ids)} hallazgos (máximo {MAX_PRIORIDAD})")
        return {
            "resumen": candidato["resumen"],
            "prioridad": [{"hallazgo_id": p["hallazgo_id"], "razon": p["razon"]} for p in candidato["prioridad"]],
            "modelo": candidato["modelo"],
            "version": candidato["version"],
            "tokens": tokens,
        }


def _copia_segura(pedido: Any) -> Any:
    """El pedido del modelo, recortado y como JSON simple, para devolvérselo en el historial."""
    try:
        texto = json.dumps(pedido, ensure_ascii=False, default=str)
    except (TypeError, ValueError):
        return {"no_legible": True}
    if len(texto) > 2000:
        return {"recortado": texto[:2000]}
    return json.loads(texto)
