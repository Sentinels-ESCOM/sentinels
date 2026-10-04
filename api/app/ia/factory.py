"""Selección del proveedor sin exponer secretos a la aplicación web."""

import os

from .gemini import GeminiProvider
from .provider import ProviderUnavailableError
from .simulated import SimulatedProvider


def environment_setting(spanish_name: str, legacy_name: str, default: str) -> str:
    """Compatibilidad con las variables acordadas en SP2-A14 y las de Sprint 1."""
    return os.getenv(spanish_name) or os.getenv(legacy_name) or default


def provider_from_environment():
    provider_name = environment_setting("LLM_PROVEEDOR", "LLM_PROVIDER", "simulado").strip().lower()
    if provider_name == "simulado":
        return SimulatedProvider()
    if provider_name == "gemini":
        api_key = os.getenv("LLM_API_KEY", "")
        model = environment_setting("LLM_MODELO", "LLM_MODEL", "gemini-3.5-flash-lite")
        timeout_seconds = float(os.getenv("LLM_PROVIDER_TIMEOUT_SECONDS") or "30")
        return GeminiProvider(api_key=api_key, model=model, timeout_seconds=timeout_seconds)
    raise ProviderUnavailableError(f"Proveedor de IA no soportado: {provider_name}")
