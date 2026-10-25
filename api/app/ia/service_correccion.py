"""Servicio de propuesta de correcciones con IA (SP5-A06, RF-33)."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .contracts import CorrectionRequest
from .enmascarar import DetectorSecretos, enmascarar_texto
from .provider import LlmProvider
from .verificador_correccion import verificar_correccion


@dataclass(frozen=True)
class CorrectionOutcome:
    diff: str | None
    model: str
    version: str
    tokens: dict[str, int]
    status: str
    verdict: dict[str, Any]
    warning: str | None = None


class CorrectionService:
    def __init__(
        self,
        provider: LlmProvider,
        max_output_tokens: int = 2048,
        detector: DetectorSecretos | None = None,
    ) -> None:
        self.provider = provider
        self.max_output_tokens = max_output_tokens
        self.detector = detector

    async def propose_correction(
        self,
        request: CorrectionRequest,
        project_files: list[dict],
        hallazgo_motor: dict,
    ) -> CorrectionOutcome:
        """Propone una corrección para el hallazgo, enmascarando secretos y verificando sin ejecutar."""
        # 1. Enmascarar la función afectada antes de enviar al modelo (RN-10, SP5-A07.1)
        funcion_enmascarada = enmascarar_texto(request.function_code, detector=self.detector)
        req_enmascarado = CorrectionRequest(
            finding_id=request.finding_id,
            file_path=request.file_path,
            line=request.line,
            rule=request.rule,
            severity=request.severity,
            function_code=funcion_enmascarada,
            file_content=request.file_content,
            function_start_line=request.function_start_line,
            function_end_line=request.function_end_line,
        )

        # 2. Consultar al proveedor
        raw = await self.provider.generate_correction(
            req_enmascarado, max_output_tokens=self.max_output_tokens
        )

        tokens_reales = getattr(self.provider, "last_usage", None) or {
            "promptTokenCount": 0,
            "candidatesTokenCount": 0,
            "totalTokenCount": 0,
        }
        version = (
            getattr(self.provider, "last_model_version", None)
            or ("1.0.0" if self.provider.name == "simulado" else "v1")
        )

        diff_raw = raw.get("diff") if isinstance(raw, Mapping) else None
        if not isinstance(diff_raw, str) or not diff_raw.strip():
            veredicto_fallido = {
                "cumple": False,
                "resumen": "no aplica: el modelo no devolvió un diff",
                "criterios": [],
            }
            return CorrectionOutcome(
                diff=None,
                model=self.provider.model,
                version=version,
                tokens=tokens_reales,
                status="sin corrección",
                verdict=veredicto_fallido,
                warning="No se pudo proponer una corrección.",
            )

        diff_str = diff_raw.strip() + "\n"

        # 3. Validar con verificar_correccion (SP5-A15, Luis)
        veredicto = verificar_correccion(project_files, hallazgo_motor, diff_str)
        veredicto_dict = veredicto.a_dict()

        # Si el diff no aplica sobre el archivo original (A06.3)
        if veredicto.resumen.startswith("no aplica:"):
            return CorrectionOutcome(
                diff=None,
                model=self.provider.model,
                version=version,
                tokens=tokens_reales,
                status="sin corrección",
                verdict=veredicto_dict,
                warning="No se pudo proponer una corrección: el diff no aplica sobre el original.",
            )

        return CorrectionOutcome(
            diff=diff_str,
            model=self.provider.model,
            version=version,
            tokens=tokens_reales,
            status="sin validar",
            verdict=veredicto_dict,
            warning=None,
        )
