"""Interfaz y errores compartidos por los proveedores de IA."""

from collections.abc import Mapping
from typing import Any, Protocol

from .contracts import (
    AgentStepRequest,
    CorrectionRequest,
    ExplanationRequest,
    RuleCheckRequest,
    TestGenerationRequest,
)


class ProviderUnavailableError(RuntimeError):
    """El proveedor no respondió, no tiene llave o devolvió un error externo."""

    def __init__(self, message: str, *, http_status: int | None = None) -> None:
        super().__init__(message)
        self.http_status = http_status


class LlmProvider(Protocol):
    """Un proveedor devuelve datos JSON; la capa de servicio los valida."""

    name: str
    model: str

    async def generate_explanation(
        self, request: ExplanationRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        ...

    async def generate_context_elements(
        self, context_text: str, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP3-A07: convierte el contexto en lenguaje natural en elementos (contexto.schema.json)."""
        ...

    async def generate_correction(
        self, request: CorrectionRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP5-A06: propone corrección mínima como diff unificado de la función afectada."""
        ...

    async def generate_alternatives(
        self, request: CorrectionRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP7-A11: hasta 3 alternativas {diff, explicacion}; el servicio calcula lo demás."""
        ...

    async def generate_agent_step(
        self, request: AgentStepRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP6-A06: un paso del agente de diagnóstico; pide una herramienta o entrega el resumen."""
        ...

    async def generate_rule_matches(
        self, request: RuleCheckRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP6-A25: líneas del proyecto que coinciden con una regla escrita por el usuario."""
        ...

    async def generate_tests(
        self, request: TestGenerationRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP7-A06 (RF-22): genera archivo pytest con pruebas unitarias para la función recibida."""
        ...
