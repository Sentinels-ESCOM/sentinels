"""Selección del proveedor sin exponer secretos a la aplicación web."""

import os

from .claude import ClaudeProvider
from .gemini import GeminiProvider
from .provider import ProviderUnavailableError
from .simulated import SimulatedProvider


def environment_setting(spanish_name: str, legacy_name: str, default: str) -> str:
    """Compatibilidad con las variables acordadas en SP2-A14 y las de Sprint 1."""
    return os.getenv(spanish_name) or os.getenv(legacy_name) or default


def provider_from_environment(provider_override: str | None = None):
    provider_name = (
        provider_override
        or environment_setting("LLM_PROVEEDOR", "LLM_PROVIDER", "simulado")
    ).strip().lower()
    if provider_name == "simulado":
        return SimulatedProvider()
    if provider_name == "gemini":
        api_key = os.getenv("LLM_API_KEY", "")
        model = environment_setting("LLM_MODELO", "LLM_MODEL", "gemini-3.5-flash-lite")
        timeout_seconds = float(os.getenv("LLM_PROVIDER_TIMEOUT_SECONDS") or "30")
        return GeminiProvider(api_key=api_key, model=model, timeout_seconds=timeout_seconds)
    if provider_name == "claude":
        api_key = os.getenv("ANTHROPIC_API_KEY") or os.getenv("LLM_API_KEY", "")
        # Si LLM_MODELO está fijado a un modelo de Gemini (ej. gemini-3.5-flash-lite),
        # usamos el modelo por defecto de Claude (claude-haiku-4-5-20251001) para no causar conflicto.
        modelo_env = os.getenv("LLM_MODELO") or os.getenv("LLM_MODEL")
        if modelo_env and modelo_env.startswith("claude-"):
            model = modelo_env
        else:
            model = "claude-haiku-4-5-20251001"
        timeout_seconds = float(os.getenv("LLM_PROVIDER_TIMEOUT_SECONDS") or "30")
        return ClaudeProvider(api_key=api_key, model=model, timeout_seconds=timeout_seconds)
    raise ProviderUnavailableError(f"Proveedor de IA no soportado: {provider_name}")
