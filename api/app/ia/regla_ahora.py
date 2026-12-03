"""«Probar una regla ahora» (SP6-A25, contrato v0.5, `regla-ahora.schema.json`).

El usuario escribe una regla de negocio (≤ 300 caracteres) y el modelo señala líneas del proyecto que
coinciden. Las coincidencias NO son hallazgos del motor: no se guardan ni cambian los conteos (A25.2).

Qué garantiza este módulo:
- La regla y cada archivo salen **enmascarados** (`enmascarar_conservando_lineas`: la línea N del
  texto enviado es la línea N del archivo) y viajan como dato bajo `DATOS_NO_CONFIABLES` (RNF-16).
- Presupuesto de ENTRADA propio, `REGLA_MAX_TOKENS_ENTRADA` (50 000 por omisión, estimado a 4
  caracteres por token). Los archivos se recorren en orden de ruta; el que no cabe se salta y se
  sigue con los demás (`omitidos`). Si no se envía ninguno, no se llama al modelo
  (`motivo_sin_archivos`): nunca se responde «sin coincidencias» sin haber revisado nada (P3.1).
- Una respuesta que no cumple el esquema se rechaza entera (`ReglaRechazada`). Una coincidencia con un
  archivo que no se envió o una línea fuera de `1..número de líneas` se **descarta** sola.
"""

import asyncio
import json
import logging
import math
import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from app.esquemas_s6 import ESQUEMA_REGLA_AHORA, motivos_rechazo_regla_ahora, validar_regla_ahora

from .contracts import RuleCheckRequest, RuleFile
from .enmascarar import DetectorSecretos, detector_por_omision, enmascarar_conservando_lineas
from .poda import podar_y_registrar
from .provider import LlmProvider

MAX_CARACTERES_REGLA = 300
# Textos del contrato v0.5 (ejemplos del 422).
MENSAJE_REGLA_VACIA = "La regla no puede estar vacía."
MENSAJE_REGLA_LARGA = "La regla no puede exceder 300 caracteres."
TOKENS_SALIDA = 1024
CARACTERES_POR_TOKEN = 4
VARIABLE_MAX_ENTRADA = "REGLA_MAX_TOKENS_ENTRADA"
MAX_TOKENS_ENTRADA_POR_DEFECTO = 50_000
# 422 cuando no se revisaría nada (P3.1). No están en el contrato v0.5: pregunta para v0.6.
MENSAJE_SIN_ANALIZABLES = "El proyecto no tiene archivos analizables para probar la regla."
MENSAJE_DEMASIADO_GRANDES = (
    "Los archivos del proyecto son demasiado grandes para probar una regla con IA; ninguno se revisó."
)

registro_log = logging.getLogger(__name__)


def presupuesto_entrada_desde_entorno() -> int:
    """REGLA_MAX_TOKENS_ENTRADA; vacía, ausente, no numérica o menor que 1 = 50 000 (y se avisa)."""
    valor = (os.getenv(VARIABLE_MAX_ENTRADA) or "").strip()
    try:
        tokens = int(valor)
    except ValueError:
        tokens = 0
    if tokens < 1:
        if valor:
            registro_log.warning(
                "%s=%r no es un entero >= 1; se usa %d",
                VARIABLE_MAX_ENTRADA, valor, MAX_TOKENS_ENTRADA_POR_DEFECTO,
            )
        return MAX_TOKENS_ENTRADA_POR_DEFECTO
    return tokens


def motivo_regla_invalida(regla: str) -> str | None:
    """El texto del 422, o None si la regla vale. Los 300 se cuentan sobre la cadena tal cual
    (el contrato pone `maxLength: 300` a la cadena); «vacía» es vacía o solo espacios."""
    if not regla.strip():
        return MENSAJE_REGLA_VACIA
    if len(regla) > MAX_CARACTERES_REGLA:
        return MENSAJE_REGLA_LARGA
    return None


class ReglaRechazada(ValueError):
    """La respuesta del modelo no cumple `regla-ahora.schema.json`."""

    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


@dataclass(frozen=True)
class SolicitudPreparada:
    solicitud: RuleCheckRequest
    lineas_por_archivo: dict[str, int]
    omitidos: tuple[str, ...]
    analizables: int = 0


def motivo_sin_archivos(preparada: SolicitudPreparada) -> str | None:
    """El texto del 422 si no se enviaría ningún archivo; None si hay algo que revisar."""
    if preparada.solicitud.files:
        return None
    if preparada.analizables == 0:
        return MENSAJE_SIN_ANALIZABLES
    return MENSAJE_DEMASIADO_GRANDES


@dataclass(frozen=True)
class ResultadoRegla:
    respuesta: dict[str, Any]
    descartadas: int
    enviados: int
    omitidos: tuple[str, ...]


def _tokens_estimados(texto: str) -> int:
    return math.ceil(len(texto) / CARACTERES_POR_TOKEN)


def preparar(
    regla: str,
    archivos: Sequence[Mapping[str, Any]],
    presupuesto_tokens: int,
    detector: DetectorSecretos = detector_por_omision,
) -> SolicitudPreparada:
    """Enmascara la regla y los archivos y arma la solicitud dentro del presupuesto.

    Lanza `EnmascaradoFallo` si el detector falla: entonces no se manda nada.
    """
    regla_enviada, _ = enmascarar_conservando_lineas(regla.strip(), detector)
    usados = _tokens_estimados(regla_enviada)
    enviados: list[RuleFile] = []
    lineas: dict[str, int] = {}
    omitidos: list[str] = []
    analizables = 0
    for fila in sorted(archivos, key=lambda f: str(f.get("ruta", ""))):
        ruta = str(fila.get("ruta", ""))
        contenido = fila.get("contenido")
        if not ruta or not isinstance(contenido, str):
            continue
        analizables += 1
        enmascarado, _ = enmascarar_conservando_lineas(contenido, detector)
        total_lineas = len(contenido.splitlines())
        if len(enmascarado.splitlines()) != total_lineas:
            # Un separador de línea raro dentro de un secreto: la numeración no sería la del archivo.
            omitidos.append(ruta)
            continue
        archivo = RuleFile(path=ruta, content=enmascarado)
        costo = _tokens_estimados(
            json.dumps({"ruta": ruta, "contenido_numerado": archivo.numbered()}, ensure_ascii=False)
        )
        if usados + costo > presupuesto_tokens:
            omitidos.append(ruta)  # no cabe: se salta y se sigue con los demás (P3.1)
            continue
        usados += costo
        enviados.append(archivo)
        lineas[ruta] = total_lineas
    return SolicitudPreparada(
        solicitud=RuleCheckRequest(rule=regla_enviada, files=tuple(enviados)),
        lineas_por_archivo=lineas,
        omitidos=tuple(omitidos),
        analizables=analizables,
    )


async def probar_regla(
    proveedor: LlmProvider, preparada: SolicitudPreparada, timeout_segundos: float = 35.0
) -> ResultadoRegla:
    """Una llamada al modelo; valida contra el esquema y descarta lo que no existe (A25.2)."""
    crudo = await asyncio.wait_for(
        proveedor.generate_rule_matches(preparada.solicitud, TOKENS_SALIDA),
        timeout=timeout_segundos,
    )
    uso = getattr(proveedor, "last_usage", None)
    tokens = (
        dict(uso) if isinstance(uso, dict)
        else {"promptTokenCount": 0, "candidatesTokenCount": 0, "totalTokenCount": 0}
    )
    version = (
        getattr(proveedor, "last_model_version", None) or getattr(proveedor, "version", None) or "v1"
    )
    candidato = {
        "coincidencias": crudo.get("coincidencias") if isinstance(crudo, Mapping) else None,
        "modelo": proveedor.model,
        "version": version,
        "tokens": tokens,
    }
    # S043-P7: un campo que el modelo inventa (`retorno`) ya no tumba la respuesta entera.
    candidato = podar_y_registrar(candidato, ESQUEMA_REGLA_AHORA, "probar una regla")
    motivos = motivos_rechazo_regla_ahora(candidato)
    if motivos:
        raise ReglaRechazada("; ".join(motivos))

    # Deduplicación y ordenamiento determinista por archivo y línea (PA-037.3)
    coincidencias_vistas: set[tuple[str, int]] = set()
    validas = []
    for c in sorted(candidato["coincidencias"], key=lambda x: (str(x.get("archivo", "")), int(x.get("linea", 0)) if isinstance(x.get("linea"), int) else 0)):
        arch = c.get("archivo")
        lin = c.get("linea")
        raz = c.get("razon")
        if (
            arch in preparada.lineas_por_archivo
            and isinstance(lin, int)
            and 1 <= lin <= preparada.lineas_por_archivo[arch]
        ):
            llave = (arch, lin)
            if llave not in coincidencias_vistas:
                coincidencias_vistas.add(llave)
                validas.append({"archivo": arch, "linea": lin, "razon": raz})
    respuesta = validar_regla_ahora(dict(candidato, coincidencias=validas))
    return ResultadoRegla(
        respuesta=respuesta,
        descartadas=len(candidato["coincidencias"]) - len(validas),
        enviados=len(preparada.solicitud.files),
        omitidos=preparada.omitidos,
    )
