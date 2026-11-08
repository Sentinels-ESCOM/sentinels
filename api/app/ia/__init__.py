"""Capa de abstracción para proveedores de modelos de lenguaje."""

from .contracts import (
    ContextItem,
    ExplanationRequest,
    ExplanationResponse,
    TestGenerationRequest,
    TestGenerationResponse,
)
from .factory import provider_from_environment
from .generador_pruebas import GeneradorPruebasService, TestGenerationOutcome, buscar_pruebas_existentes
from .gemini import GeminiProvider
from .service import ExplanationOutcome, ExplanationService
from .simulated import SimulatedProvider

__all__ = [
    "ContextItem",
    "ExplanationOutcome",
    "ExplanationRequest",
    "ExplanationResponse",
    "ExplanationService",
    "GeneradorPruebasService",
    "GeminiProvider",
    "SimulatedProvider",
    "TestGenerationOutcome",
    "TestGenerationRequest",
    "TestGenerationResponse",
    "buscar_pruebas_existentes",
    "provider_from_environment",
]
