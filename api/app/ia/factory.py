"""Selección del proveedor sin exponer secretos a la aplicación web."""

import os

from .gemini import GeminiProvider
from .provider import ProviderUnavailableError
from .simulated import SimulatedProvider


def provider_from_environment():
    provider_name = os.getenv("LLM_PROVIDER", "simulado").strip().lower()
    if provider_name == "simulado":
        return SimulatedProvider()
    if provider_name == "gemini":
        api_key = os.getenv("LLM_API_KEY", "")
        model = os.getenv("LLM_MODEL", "gemini-3.7-flash")
        return GeminiProvider(api_key=api_key, model=model)
    raise ProviderUnavailableError(f"Proveedor de IA no soportado: {provider_name}")
