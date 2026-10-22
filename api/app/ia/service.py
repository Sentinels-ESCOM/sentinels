"""Orquestación con tope de tokens, timeout y validación de salida."""

import asyncio
from dataclasses import dataclass

from .contracts import ExplanationRequest, ExplanationResponse, ResponseValidationError
from .enmascarar import DetectorSecretos, EnmascaradoFallo, detector_provisional, enmascarar_solicitud
from .provider import LlmProvider, ProviderUnavailableError


@dataclass(frozen=True)
class ExplanationOutcome:
    status: str
    explanation: ExplanationResponse | None
    warning: str | None
    provider: str
    model: str
    version: str = "v1"
    tokens: dict[str, int] | None = None


class ExplanationService:
    def __init__(
        self, provider: LlmProvider, max_tokens_per_analysis: int, timeout_seconds: float = 35.0,
        max_tokens_per_explanation: int = 1024,
        *,
        verify_citations: bool = False,
        project_files: set[str] | None = None,
        detector: DetectorSecretos = detector_provisional,
    ) -> None:
        if max_tokens_per_analysis < 0:
            raise ValueError("max_tokens_per_analysis no puede ser negativo")
        if max_tokens_per_explanation <= 0 or timeout_seconds <= 0:
            raise ValueError("Los topes por explicación y de tiempo deben ser positivos")
        self.provider = provider
        self.max_tokens_per_analysis = max_tokens_per_analysis
        self.timeout_seconds = timeout_seconds
        self.remaining_output_tokens = max_tokens_per_analysis
        self.max_tokens_per_explanation = max_tokens_per_explanation
        self.verify_citations = verify_citations
        self.project_files = project_files
        self.detector = detector

    async def explain(self, request: ExplanationRequest) -> ExplanationOutcome:
        if self.remaining_output_tokens == 0:
            return ExplanationOutcome(
                status="sin_presupuesto",
                explanation=None,
                warning="La explicación de IA no se generó: tope de tokens por análisis agotado o en 0.",
                provider=self.provider.name,
                model=self.provider.model,
            )

        # SP5-A07.1: al proveedor solo va una copia con los secretos enmascarados. Si el detector
        # falla no se envía nada (ni se gasta presupuesto). La validación de la respuesta sigue
        # contra `request`, el original: compara id, archivo, línea y regla, no el fragmento.
        try:
            enviado, _ = enmascarar_solicitud(request, self.detector)
        except EnmascaradoFallo:
            return self._unavailable(
                "No se pudo revisar el fragmento en busca de secretos; no se envió nada al proveedor."
            )

        # Una instancia por análisis. Se reserva antes del await: incluso dos llamadas
        # concurrentes comparten el tope. Una falla no reembolsa la reserva, pues puede
        # haber consumo remoto aunque no llegue respuesta. No se reintenta automáticamente.
        reserved = min(self.remaining_output_tokens, self.max_tokens_per_explanation)
        self.remaining_output_tokens -= reserved
        try:
            payload = await asyncio.wait_for(
                self.provider.generate_explanation(enviado, reserved),
                timeout=self.timeout_seconds,
            )
            raw_usage = getattr(self.provider, "last_usage", None)
            tokens = dict(raw_usage) if isinstance(raw_usage, dict) else None
            version = (
                getattr(self.provider, "last_model_version", None)
                or getattr(self.provider, "version", "v1")
            )
            explanation = ExplanationResponse.from_mapping(payload)
            if self.verify_citations:
                explanation.validate_citations(request, self.project_files)
            else:
                explanation.validate_against(request)
        except TimeoutError:
            return self._unavailable("El proveedor de IA agotó el tiempo de espera; se muestra el reporte estático.")
        except ProviderUnavailableError:
            return self._unavailable("El proveedor de IA no respondió; se muestra el reporte estático.")
        except ResponseValidationError:
            raw_usage = getattr(self.provider, "last_usage", None)
            tokens = dict(raw_usage) if isinstance(raw_usage, dict) else None
            version = (
                getattr(self.provider, "last_model_version", None)
                or getattr(self.provider, "version", "v1")
            )
            return ExplanationOutcome(
                status="descartada",
                explanation=None,
                warning="La respuesta de IA no cumplió el esquema y fue descartada.",
                provider=self.provider.name,
                model=self.provider.model,
                version=version,
                tokens=tokens,
            )

        return ExplanationOutcome(
            status="sin_validar",
            explanation=explanation,
            warning=None,
            provider=self.provider.name,
            model=self.provider.model,
            version=version,
            tokens=tokens,
        )

    def _unavailable(self, warning: str) -> ExplanationOutcome:
        return ExplanationOutcome(
            status="sin_respuesta",
            explanation=None,
            warning=warning,
            provider=self.provider.name,
            model=self.provider.model,
        )
