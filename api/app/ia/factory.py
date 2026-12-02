"""Selección del proveedor sin exponer secretos a la aplicación web."""

import os

from app import configuracion

from .claude import ClaudeProvider
from .gemini import GeminiProvider
from .provider import ProviderUnavailableError
from .respaldo import ProveedorConRespaldo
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


# S043-P1: variable del proveedor de respaldo. «ninguno» lo apaga aunque haya otro con llave.
VARIABLE_RESPALDO = "LLM_PROVEEDOR_RESPALDO"
SIN_RESPALDO = "ninguno"


def tiene_llave(provider_name: str) -> bool:
    """Si el proveedor tiene SU llave en el entorno (sin leerla más allá de saber si existe).

    Claude: solo ANTHROPIC_API_KEY. Gemini: solo LLM_API_KEY. Ninguno usa la llave del otro.
    """
    if provider_name == "claude":
        return bool(os.getenv("ANTHROPIC_API_KEY", "").strip())
    if provider_name == "gemini":
        return bool(os.getenv("LLM_API_KEY", "").strip())
    return False


def proveedor_respaldo_configurado(principal: str | None = None) -> str | None:
    """El proveedor de respaldo vigente o None (S043-P1, ADR-0014).

    - LLM_PROVEEDOR_RESPALDO=gemini|claude: ese, si no es el principal y tiene su llave.
    - LLM_PROVEEDOR_RESPALDO=ninguno: sin respaldo.
    - Sin la variable: el otro proveedor de LLM_PROVEEDORES_PERMITIDOS que tenga llave.
    Nunca «simulado», y nunca hay respaldo si el principal es «simulado».
    """
    principal = (principal or proveedor_base()).strip().lower()
    if principal not in configuracion.PROVEEDORES_ELEGIBLES:
        return None
    pedido = os.getenv(VARIABLE_RESPALDO)
    if pedido is not None and pedido.strip():
        candidatos = [pedido.strip().lower()]
        if candidatos[0] == SIN_RESPALDO:
            return None
    else:
        permitidos = os.getenv("LLM_PROVEEDORES_PERMITIDOS") or ""
        candidatos = [p.strip().lower() for p in permitidos.split(",") if p.strip()]
    for candidato in candidatos:
        if (
            candidato in configuracion.PROVEEDORES_ELEGIBLES
            and candidato != principal
            and tiene_llave(candidato)
        ):
            return candidato
    return None


def construir_proveedor(provider_name: str):
    if provider_name == "simulado":
        return SimulatedProvider()
    timeout_seconds = float(os.getenv("LLM_PROVIDER_TIMEOUT_SECONDS") or "30")
    if provider_name == "gemini":
        api_key = os.getenv("LLM_API_KEY", "")
        model = modelo_de_proveedor("gemini")
        return GeminiProvider(api_key=api_key, model=model, timeout_seconds=timeout_seconds)
    if provider_name == "claude":
        # S043-P1: Claude solo usa su llave. Antes caía a LLM_API_KEY y mandaba la llave de Gemini a
        # Anthropic (401 seguro); sin ANTHROPIC_API_KEY el proveedor queda «no configurado».
        api_key = os.getenv("ANTHROPIC_API_KEY", "")
        model = modelo_de_proveedor("claude")
        return ClaudeProvider(api_key=api_key, model=model, timeout_seconds=timeout_seconds)
    raise ProviderUnavailableError(f"Proveedor de IA no soportado: {provider_name}")


def _construir_opcional(provider_name: str | None):
    """Preferido o respaldo: si no se puede construir (sin llave, modelo inválido), no hay."""
    if not provider_name:
        return None
    try:
        return construir_proveedor(provider_name)
    except (ProviderUnavailableError, ValueError):
        return None


def provider_from_environment(provider_override: str | None = None):
    """El proveedor para una consulta.

    Sin cabecera ni respaldo devuelve el proveedor tal cual (como antes de S043). Con alguno de
    los dos devuelve `ProveedorConRespaldo`, que en cada llamada solo usa los proveedores que la
    aceptación vigente del proyecto incluye (RN-09): la cabecera X-Modelo-Preferido ya no puede
    mandar el código a un proveedor que el usuario no aceptó (S043-P1, hallazgo R12).
    """
    configurado = proveedor_base()

    preferido_nombre = None
    if provider_override:
        prov_candidato = provider_override.strip().lower()
        # Si el override no está en la lista blanca (o intentó pedir 'simulado'), se ignora.
        if prov_candidato in proveedores_permitidos_por_cabecera() and prov_candidato != configurado:
            preferido_nombre = prov_candidato

    principal = construir_proveedor(configurado)
    preferido = _construir_opcional(preferido_nombre)
    respaldo = _construir_opcional(proveedor_respaldo_configurado(configurado))
    if preferido is None and respaldo is None:
        return principal
    return ProveedorConRespaldo(principal, respaldo=respaldo, preferido=preferido)
