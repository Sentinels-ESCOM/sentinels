"""Selección del proveedor sin exponer secretos a la aplicación web."""

import os

from app import configuracion

from .claude import ClaudeProvider
from .gemini import GeminiProvider
from .provider import ProviderUnavailableError
from .simulated import SimulatedProvider


def environment_setting(spanish_name: str, legacy_name: str, default: str) -> str:
    """Compatibilidad con las variables acordadas en SP2-A14 y las de Sprint 1."""
    return os.getenv(spanish_name) or os.getenv(legacy_name) or default


def proveedor_base() -> str:
    """El proveedor vigente: el que eligió un administrador (SP9-A04) o, si no, LLM_PROVEEDOR.

    El del administrador solo puede ser uno de PROVEEDORES_ELEGIBLES (nunca «simulado»).
    """
    elegido = configuracion.vigente().proveedor
    if elegido in configuracion.PROVEEDORES_ELEGIBLES:
        return elegido
    return environment_setting("LLM_PROVEEDOR", "LLM_PROVIDER", "simulado").strip().lower()


def proveedores_permitidos_por_cabecera() -> set[str]:
    """Retorna el conjunto de proveedores permitidos a ser elegidos por cabecera cliente.

    Por seguridad (SP7-A08 feedback Luis):
    - 'simulado' NUNCA se permite elegir por cabecera de cliente (evita forzar modo sin IA).
    - Solo se permiten los proveedores listados explícitamente en la variable de entorno
      LLM_PROVEEDORES_PERMITIDOS (ej: 'gemini,claude').
    - Si la variable no está definida o está vacía, solo se permite el proveedor configurado
      por defecto en LLM_PROVEEDOR (siempre que no sea 'simulado').
    """
    env_permitidos = os.getenv("LLM_PROVEEDORES_PERMITIDOS")
    if env_permitidos is not None:
        permitidos = {p.strip().lower() for p in env_permitidos.split(",") if p.strip()}
    else:
        permitidos = {proveedor_base()}

    # 'simulado' jamás se permite elegir por cabecera cliente
    permitidos.discard("simulado")
    return permitidos


def modelo_de_proveedor(provider_name: str) -> str:
    """El modelo que usa cada proveedor según el entorno, sin construirlo ni leer ninguna llave.

    Una sola regla para provider_from_environment y para GET /health (S033-P3).
    """
    if provider_name == "gemini":
        return environment_setting("LLM_MODELO", "LLM_MODEL", "gemini-3.5-flash-lite")
    if provider_name == "claude":
        # Si LLM_MODELO está fijado a un modelo de Gemini (ej. gemini-3.5-flash-lite),
        # usamos el modelo por defecto de Claude para no causar conflicto.
        modelo_env = os.getenv("LLM_MODELO") or os.getenv("LLM_MODEL")
        if modelo_env and modelo_env.startswith("claude-"):
            return modelo_env
        return "claude-haiku-5-5"
    return SimulatedProvider.model


def provider_from_environment(provider_override: str | None = None):
    configurado = proveedor_base()

    if provider_override:
        prov_candidato = provider_override.strip().lower()
        permitidos = proveedores_permitidos_por_cabecera()
        if prov_candidato in permitidos:
            provider_name = prov_candidato
        else:
            # Si el override no está en la lista blanca (o intentó pedir 'simulado'), se ignora y se usa el configurado
            provider_name = configurado
    else:
        provider_name = configurado

    if provider_name == "simulado":
        return SimulatedProvider()
    if provider_name == "gemini":
        api_key = os.getenv("LLM_API_KEY", "")
        model = modelo_de_proveedor("gemini")
        timeout_seconds = float(os.getenv("LLM_PROVIDER_TIMEOUT_SECONDS") or "30")
        return GeminiProvider(api_key=api_key, model=model, timeout_seconds=timeout_seconds)
    if provider_name == "claude":
        api_key = os.getenv("ANTHROPIC_API_KEY") or os.getenv("LLM_API_KEY", "")
        model = modelo_de_proveedor("claude")
        timeout_seconds = float(os.getenv("LLM_PROVIDER_TIMEOUT_SECONDS") or "30")
        return ClaudeProvider(api_key=api_key, model=model, timeout_seconds=timeout_seconds)
    raise ProviderUnavailableError(f"Proveedor de IA no soportado: {provider_name}")
