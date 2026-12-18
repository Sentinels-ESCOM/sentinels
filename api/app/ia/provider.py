"""Interfaz y errores compartidos por los proveedores de IA."""

import json
import logging
import re
import time
from collections.abc import Mapping
from typing import Any, Protocol

from .contracts import (
    AgentStepRequest,
    CorrectionRequest,
    ExplanationRequest,
    RuleCheckRequest,
    TestGenerationRequest,
)

registro_log = logging.getLogger("app.ia.proveedor")

# S042-P2 (H6): un 429, 500 o 503 del proveedor suele ser pasajero. Se reintenta UNA vez tras una
# espera corta; cualquier otro 4xx y los tiempos agotados no se reintentan.
# S043-P1: 529 es la sobrecarga de Anthropic («overloaded_error»); también es pasajera.
CODIGOS_CON_REINTENTO = frozenset({429, 500, 503, 529})
ESPERA_REINTENTO_SEGUNDOS = 1.5

# El «type» del error del proveedor solo se registra si tiene forma de identificador corto (p. ej.
# authentication_error, RESOURCE_EXHAUSTED): nunca texto libre que pudiera traer código o datos.
_TIPO_VALIDO = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,59}")


def esperar_antes_de_reintentar() -> None:
    """La pausa antes del único reintento. Corre en el hilo del transporte, no en el event loop."""
    time.sleep(ESPERA_REINTENTO_SEGUNDOS)


def tipo_de_error_del_cuerpo(cuerpo: bytes | str | None) -> str | None:
    """El identificador del error que manda el proveedor en su JSON, o None.

    Claude: {"type": "error", "error": {"type": "authentication_error", "message": ...}}.
    Gemini: {"error": {"code": 400, "message": ..., "status": "INVALID_ARGUMENT"}}.
    El mensaje del proveedor NO se devuelve: solo el identificador, si tiene forma de identificador.
    """
    if not cuerpo:
        return None
    try:
        texto = cuerpo.decode("utf-8", errors="replace") if isinstance(cuerpo, bytes) else cuerpo
        datos = json.loads(texto)
    except (ValueError, TypeError):
        return None
    if not isinstance(datos, Mapping):
        return None
    error = datos.get("error")
    if not isinstance(error, Mapping):
        return None
    for clave in ("type", "status"):
        valor = error.get(clave)
        if isinstance(valor, str) and _TIPO_VALIDO.fullmatch(valor):
            return valor
    return None


MAX_CARACTERES_MENSAJE_LOG = 200


def mensaje_de_error_del_cuerpo(
    cuerpo: bytes | str | None, llave: str | None = None
) -> str | None:
    """S043-P6: el `message` del error del proveedor, para el LOG del servidor y nada más.

    Una sola línea (espacios colapsados), recortado a 200 caracteres y con la llave del proveedor
    tachada si el mensaje la repitiera. Nunca va al cliente, a una excepción ni al prompt.
    """
    if not cuerpo:
        return None
    try:
        texto = cuerpo.decode("utf-8", errors="replace") if isinstance(cuerpo, bytes) else cuerpo
        error = json.loads(texto).get("error")
    except (ValueError, TypeError, AttributeError):
        return None
    mensaje = error.get("message") if isinstance(error, Mapping) else None
    if not isinstance(mensaje, str) or not mensaje.strip():
        return None
    mensaje = " ".join(mensaje.split())
    if llave and llave.strip():
        mensaje = mensaje.replace(llave.strip(), "[REDACTED]")
    return mensaje[:MAX_CARACTERES_MENSAJE_LOG]


def registrar_fallo(
    proveedor: str,
    modelo: str | None,
    *,
    http_status: int | None,
    tipo: str | None,
    duracion_s: float,
    intentos: int,
    mensaje: str | None = None,
) -> None:
    """UNA línea de log por fallo del proveedor (S043-P1): sin prompt y sin llave.

    S043-P6: con `mensaje` (el del proveedor, ya recortado a 200) el próximo 400 dice su causa.
    """
    registro_log.warning(
        "Fallo del proveedor de IA: proveedor=%s modelo=%s http_status=%s tipo=%s "
        "duracion_ms=%d intentos=%d mensaje=%s",
        proveedor,
        modelo or "desconocido",
        http_status if http_status is not None else "sin_respuesta",
        tipo or "desconocido",
        round(duracion_s * 1000),
        intentos,
        mensaje or "sin_mensaje",
    )


class ProviderUnavailableError(RuntimeError):
    """El proveedor no respondió, no tiene llave o devolvió un error externo."""

    def __init__(
        self, message: str, *, http_status: int | None = None, tipo: str | None = None
    ) -> None:
        super().__init__(message)
        self.http_status = http_status
        # S043-P1: el identificador del error del proveedor (authentication_error,
        # overloaded_error, TimeoutError…), para el log y para GET /health/ia. Nunca su mensaje.
        self.tipo = tipo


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
