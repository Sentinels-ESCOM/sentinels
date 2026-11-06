"""Servicio de alternativas de corrección con IA (SP7-A11, RF-35).

El proveedor solo propone `{diff, explicacion}` por alternativa. Todo lo demás lo pone el código:
las tres revisiones sin ejecutar (RF-33), la validación, las líneas cambiadas y «recomendada»
(RF-24: «óptima» no se le pregunta al modelo). La respuesta sale validada contra el contrato v0.7
(`alternativas.schema.json`); si no lo cumple, se lanza `AlternativasInvalida` y la ruta responde
503 sin mostrar nada del proveedor.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from app.esquemas_s7 import AlternativasInvalida, validar_alternativas

from .contracts import CorrectionRequest
from .enmascarar import enmascarar_texto
from .provider import LlmProvider
from .verificador_correccion import verificar_correccion

# Mientras no esté conectada la validación con pruebas (SP7-A11.3 en P2, SP7-A12 de Mau).
MOTIVO_SIN_VALIDACION = "sin validar: la validación con pruebas todavía no está conectada"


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


def _validacion_pendiente() -> dict[str, Any]:
    return {
        "estado": "no se pudo validar",
        "pasan_original": 0,
        "pasan_corregido": 0,
        "total": 0,
        "rotas": [],
        "motivo": MOTIVO_SIN_VALIDACION,
    }


def _texto(valor: Any) -> str | None:
    return valor.strip() if isinstance(valor, str) and valor.strip() else None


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

        alternativas = []
        for propuesta in propuestas:
            if not isinstance(propuesta, Mapping):
                continue
            diff = _texto(propuesta.get("diff"))
            explicacion = propuesta.get("explicacion")
            if diff is None or not isinstance(explicacion, Mapping):
                continue
            # La marca [IA] no es un campo: la pinta la pantalla (como en RF-33 y regla-ahora).
            partes = {
                clave: _texto(explicacion.get(clave))
                for clave in ("que_cambia", "por_que_resuelve", "que_conserva")
            }
            if None in partes.values():
                continue
            diff = diff + "\n"
            veredicto = verificar_correccion(project_files, hallazgo_motor, diff)
            alternativas.append(
                {
                    "id": f"alt-{len(alternativas) + 1}",
                    "diff": diff,
                    "explicacion": partes,
                    "veredicto": veredicto.a_dict(),
                    "validacion": _validacion_pendiente(),
                    "lineas_cambiadas": contar_lineas_cambiadas(diff),
                    # Lo decide el código (P2); cualquier «recomendada» del modelo se ignora.
                    "recomendada": False,
                }
            )

        respuesta = {
            "alternativas": alternativas,
            "razon_una_sola": (
                _texto(raw.get("razon_una_sola")) if len(alternativas) == 1 else None
            ),
            # Sin pruebas ejecutadas: el esquema admite null y no tiene un origen «ninguna».
            "pruebas": None,
            "modelo": self.provider.model,
            "version": version,
            "tokens": tokens,
        }
        return AlternativasOutcome(respuesta=validar_alternativas(respuesta), tokens=tokens)
