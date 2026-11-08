"""Servicio de alternativas de corrección con IA (SP7-A11, RF-35).

El proveedor solo propone `{diff, explicacion}` por alternativa. Todo lo demás lo pone el código:
las tres revisiones sin ejecutar (RF-33), la validación, las líneas cambiadas y «recomendada»
(RF-24 y ADR-0011: «óptima» no se le pregunta al modelo). La respuesta sale validada contra el
contrato v0.7 (`alternativas.schema.json`); si no lo cumple, se lanza `AlternativasInvalida` y la
ruta responde 503 sin mostrar nada del proveedor.
"""

import logging
import os
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from app.esquemas_s7 import AlternativasInvalida, validar_alternativas

from .contracts import CorrectionRequest
from .enmascarar import enmascarar_texto
from .provider import LlmProvider
from .verificador_correccion import verificar_correccion

registro_log = logging.getLogger(__name__)

MAX_ALTERNATIVAS = 3

MOTIVO_ENTORNO_APAGADO = "entorno aislado apagado"
MOTIVO_SIN_PRUEBAS = "sin pruebas generadas (SP7-A12 pendiente)"
ESTADO_CONSERVA = "conserva"


@dataclass(frozen=True)
class AlternativasOutcome:
    respuesta: dict[str, Any]
    tokens: dict[str, Any]


def contar_lineas_cambiadas(diff: str) -> int:
    """Por bloque, el mayor entre líneas quitadas y agregadas (cambiar 1 línea = 1, no 2)."""
    total = quitadas = agregadas = 0
    for linea in diff.splitlines():
        if linea.startswith("@@"):
            total += max(quitadas, agregadas)
            quitadas = agregadas = 0
        elif linea.startswith(("---", "+++")):
            continue
        elif linea.startswith("-"):
            quitadas += 1
        elif linea.startswith("+"):
            agregadas += 1
    return total + max(quitadas, agregadas)


def normalizar_diff(diff: str) -> str:
    """Llave para comparar diffs (A11.2): sin CRLF, sin espacios al final ni líneas vacías.

    Solo sirve para saber si dos alternativas son la misma; el diff que se revisa y se responde es
    el que mandó el modelo (una línea de contexto en blanco sí cuenta al aplicarlo).
    """
    lineas = (linea.rstrip() for linea in diff.replace("\r\n", "\n").replace("\r", "\n").split("\n"))
    return "\n".join(linea for linea in lineas if linea)


def _sandbox_encendido() -> bool:
    # Mismo criterio que app/aislado.py: encendido solo si vale exactamente «true».
    return os.environ.get("SANDBOX_ENABLED", "false").strip().lower() == "true"


def validar_alternativa(
    archivos: list[dict], hallazgo: Mapping[str, Any], diff: str
) -> dict[str, Any]:
    """Validación de comportamiento de una alternativa (A11.3, RF-23, SP7-A12 Mau).

    Con el entorno aislado encendido, corre las pruebas generadas o existentes sobre el original
    y sobre el corregido con `ValidadorAlternativaService` y responde «conserva» o «rompe».
    Si no hay entorno aislado o faltan pruebas, responde «no se pudo validar».
    Sin pruebas nunca es «conserva» (A12.2).
    """
    from .validador_alternativa import ValidadorAlternativaService

    validador = ValidadorAlternativaService()
    # Extraer contenido de pruebas si vienen en los archivos del proyecto
    archivo_pruebas = None
    for a in archivos:
        r = a.get("ruta", "")
        if r.startswith("test_") or r.endswith("_test.py") or "tests/" in r:
            archivo_pruebas = a.get("contenido")
            break

    return validador.validar_alternativa_sync(
        archivos_proyecto=archivos,
        hallazgo=hallazgo,
        diff=diff,
        archivo_pruebas_contenido=archivo_pruebas,
    )


def elegir_recomendada(alternativas: list[dict[str, Any]]) -> int | None:
    """ADR-0011: cumple las tres revisiones **y** conserva; entre varias, la de menos líneas.

    Si empatan, la primera en el orden en que llegaron (`min` se queda con la primera). A lo más
    una; si ninguna pasa los dos filtros, ninguna. Lo que diga el modelo no entra aquí.
    """
    candidatas = [
        indice
        for indice, alternativa in enumerate(alternativas)
        if alternativa["veredicto"].get("cumple") is True
        and alternativa["validacion"].get("estado") == ESTADO_CONSERVA
    ]
    if not candidatas:
        return None
    return min(candidatas, key=lambda indice: alternativas[indice]["lineas_cambiadas"])


def _texto(valor: Any) -> str | None:
    return valor.strip() if isinstance(valor, str) and valor.strip() else None


def _leer_propuesta(propuesta: Any) -> tuple[str, dict[str, str]] | None:
    """`(diff, explicacion)` si la propuesta trae las cuatro piezas como texto; si no, None."""
    if not isinstance(propuesta, Mapping):
        return None
    diff = propuesta.get("diff")
    explicacion = propuesta.get("explicacion")
    if not isinstance(diff, str) or not diff.strip() or not isinstance(explicacion, Mapping):
        return None
    # El diff no se recorta: su última línea de contexto puede ser una línea en blanco (" ").
    if not diff.endswith("\n"):
        diff += "\n"
    # La marca [IA] no es un campo: la pinta la pantalla (como en RF-33 y regla-ahora).
    partes = {
        clave: _texto(explicacion.get(clave))
        for clave in ("que_cambia", "por_que_resuelve", "que_conserva")
    }
    textos = {clave: texto for clave, texto in partes.items() if texto is not None}
    if len(textos) != len(partes):
        return None
    return diff, textos


def _razon_una_sola(raw: Mapping[str, Any], propuestas: int, repetidas: int, descartadas: int) -> str:
    """Por qué la respuesta trae una sola alternativa (A11.2): la del modelo o la nuestra."""
    if propuestas == 1:
        return _texto(raw.get("razon_una_sola")) or (
            "El modelo propuso una sola alternativa y no dio su razón."
        )
    partes = []
    if repetidas:
        partes.append(f"{repetidas} repetida{'s' if repetidas > 1 else ''}")
    if descartadas:
        partes.append(
            f"{descartadas} que no se pudo leer o aplicar" if descartadas == 1
            else f"{descartadas} que no se pudieron leer o aplicar"
        )
    verbo = "se quitó" if repetidas + descartadas == 1 else "se quitaron"
    return f"El modelo propuso {propuestas}; {verbo} {' y '.join(partes)}."


class AlternativesService:
    def __init__(self, provider: LlmProvider, max_output_tokens: int = 4096) -> None:
        self.provider = provider
        self.max_output_tokens = max_output_tokens

    async def propose_alternatives(
        self,
        request: CorrectionRequest,
        project_files: list[dict],
        hallazgo_motor: dict,
    ) -> AlternativasOutcome:
        """Una sola llamada al proveedor; la respuesta sale validada contra el contrato v0.7."""
        # Enmascarar la función afectada antes de enviarla (RN-10, SP5-A07.1), igual que RF-33.
        req_enmascarado = CorrectionRequest(
            finding_id=request.finding_id,
            file_path=request.file_path,
            line=request.line,
            rule=request.rule,
            severity=request.severity,
            function_code=enmascarar_texto(request.function_code),
            file_content=request.file_content,
            function_start_line=request.function_start_line,
            function_end_line=request.function_end_line,
        )
        raw = await self.provider.generate_alternatives(
            req_enmascarado, max_output_tokens=self.max_output_tokens
        )

        tokens = getattr(self.provider, "last_usage", None) or {
            "promptTokenCount": 0,
            "candidatesTokenCount": 0,
            "totalTokenCount": 0,
        }
        version = (
            getattr(self.provider, "last_model_version", None)
            or ("1.0.0" if self.provider.name == "simulado" else "v1")
        )

        propuestas = raw.get("alternativas") if isinstance(raw, Mapping) else None
        if not isinstance(propuestas, list):
            raise AlternativasInvalida(["El proveedor no devolvió una lista de alternativas."])

        alternativas: list[dict[str, Any]] = []
        vistas: set[str] = set()
        repetidas = descartadas = 0
        for propuesta in propuestas:
            leida = _leer_propuesta(propuesta)
            if leida is None:
                descartadas += 1
                continue
            diff, partes = leida
            llave = normalizar_diff(diff)
            if llave in vistas:
                repetidas += 1  # dos con el mismo diff normalizado cuentan como una (A11.2)
                continue
            if len(alternativas) == MAX_ALTERNATIVAS:
                continue  # el modelo mandó más de 3 distintas: se quedan las primeras 3
            veredicto = verificar_correccion(project_files, hallazgo_motor, diff)
            if not veredicto.criterios:
                # Sin criterios = el diff no se pudo aplicar sobre el archivo: no es alternativa.
                # Su llave no se registra: una copia igual que sí aplique (H1) no es «repetida» de ella.
                descartadas += 1
                continue
            vistas.add(llave)
            alternativas.append(
                {
                    "id": f"alt-{len(alternativas) + 1}",
                    "diff": diff,
                    "explicacion": partes,
                    "veredicto": veredicto.a_dict(),
                    "validacion": validar_alternativa(project_files, hallazgo_motor, diff),
                    # Contadas del diff por el código, nunca pedidas al modelo.
                    "lineas_cambiadas": contar_lineas_cambiadas(diff),
                    # Lo decide elegir_recomendada; cualquier «recomendada» del modelo se ignora.
                    "recomendada": False,
                }
            )

        recomendada = elegir_recomendada(alternativas)
        if recomendada is not None:
            alternativas[recomendada]["recomendada"] = True

        if repetidas or descartadas:
            # El contrato no tiene campo para contarlas cuando quedan varias; queda en el registro.
            registro_log.info(
                "Alternativas: %d propuestas, %d repetidas, %d descartadas, %d quedan",
                len(propuestas), repetidas, descartadas, len(alternativas),
            )

        respuesta = {
            "alternativas": alternativas,
            "razon_una_sola": (
                _razon_una_sola(raw, len(propuestas), repetidas, descartadas)
                if len(alternativas) == 1
                else None
            ),
            # Sin pruebas ejecutadas: el esquema admite null y no tiene un origen «ninguna».
            "pruebas": None,
            "modelo": self.provider.model,
            "version": version,
            "tokens": tokens,
        }
        return AlternativasOutcome(respuesta=validar_alternativas(respuesta), tokens=tokens)
