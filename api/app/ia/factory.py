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
        timeout_seconds = float(os.getenv("LLM_PROVIDER_TIMEOUT_SECONDS", "15"))
        return GeminiProvider(api_key=api_key, model=model, timeout_seconds=timeout_seconds)
    raise ProviderUnavailableError(f"Proveedor de IA no soportado: {provider_name}")
