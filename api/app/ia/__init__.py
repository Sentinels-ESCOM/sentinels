"""Capa de abstracción para proveedores de modelos de lenguaje."""

from .contracts import ContextItem, ExplanationRequest, ExplanationResponse
from .factory import provider_from_environment
from .gemini import GeminiProvider
from .service import ExplanationOutcome, ExplanationService
from .simulated import SimulatedProvider

__all__ = [
    "ContextItem",
    "ExplanationOutcome",
    "ExplanationRequest",
    "ExplanationResponse",
    "ExplanationService",
    "GeminiProvider",
    "SimulatedProvider",
    "provider_from_environment",
]
