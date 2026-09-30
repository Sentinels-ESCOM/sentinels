"""Interfaz y errores compartidos por los proveedores de IA."""

from collections.abc import Mapping
from typing import Any, Protocol

from .contracts import ExplanationRequest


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
