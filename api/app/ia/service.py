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
        self, provider: LlmProvider, max_tokens_per_analysis: int, timeout_seconds: float = 5.0
    ) -> None:
        if max_tokens_per_analysis < 0:
            raise ValueError("max_tokens_per_analysis no puede ser negativo")
        self.provider = provider
        self.max_tokens_per_analysis = max_tokens_per_analysis
        self.timeout_seconds = timeout_seconds

    async def explain(self, request: ExplanationRequest) -> ExplanationOutcome:
        if self.max_tokens_per_analysis == 0:
            return ExplanationOutcome(
                status="sin_presupuesto",
                explanation=None,
                warning="La explicación de IA no se generó porque el tope de tokens por análisis es 0.",
                provider=self.provider.name,
                model=self.provider.model,
            )

        try:
            payload = await asyncio.wait_for(
                self.provider.generate_explanation(request, self.max_tokens_per_analysis),
                timeout=self.timeout_seconds,
            )
            explanation = ExplanationResponse.from_mapping(payload)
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
