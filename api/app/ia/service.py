"""Orquestación con tope de tokens, timeout y validación de salida."""

import asyncio
from dataclasses import dataclass

from .contracts import ExplanationRequest, ExplanationResponse, ResponseValidationError
from .provider import LlmProvider, ProviderUnavailableError


@dataclass(frozen=True)
class ExplanationOutcome:
    status: str
    explanation: ExplanationResponse | None
    warning: str | None
    provider: str
    model: str


class ExplanationService:
    def __init__(
        self, provider: LlmProvider, max_tokens_per_analysis: int, timeout_seconds: float = 35.0,
        max_tokens_per_explanation: int = 1024,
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

    async def explain(self, request: ExplanationRequest) -> ExplanationOutcome:
        if self.remaining_output_tokens == 0:
            return ExplanationOutcome(
                status="sin_presupuesto",
                explanation=None,
                warning="La explicación de IA no se generó: tope de tokens por análisis agotado o en 0.",
                provider=self.provider.name,
                model=self.provider.model,
            )

        # Una instancia por análisis. Se reserva antes del await: incluso dos llamadas
        # concurrentes comparten el tope. Una falla no reembolsa la reserva, pues puede
        # haber consumo remoto aunque no llegue respuesta. No se reintenta automáticamente.
        reserved = min(self.remaining_output_tokens, self.max_tokens_per_explanation)
        self.remaining_output_tokens -= reserved
        try:
            payload = await asyncio.wait_for(
                self.provider.generate_explanation(request, reserved),
                timeout=self.timeout_seconds,
            )
            explanation = ExplanationResponse.from_mapping(payload)
            explanation.validate_against(request)
        except TimeoutError:
            return self._unavailable("El proveedor de IA agotó el tiempo de espera; se muestra el reporte estático.")
        except ProviderUnavailableError:
            return self._unavailable("El proveedor de IA no respondió; se muestra el reporte estático.")
        except ResponseValidationError:
            return ExplanationOutcome(
                status="descartada",
                explanation=None,
                warning="La respuesta de IA no cumplió el esquema y fue descartada.",
                provider=self.provider.name,
                model=self.provider.model,
            )

        return ExplanationOutcome(
            status="sin_validar",
            explanation=explanation,
            warning=None,
            provider=self.provider.name,
            model=self.provider.model,
        )

    def _unavailable(self, warning: str) -> ExplanationOutcome:
        return ExplanationOutcome(
            status="sin_respuesta",
            explanation=None,
            warning=warning,
            provider=self.provider.name,
            model=self.provider.model,
        )
