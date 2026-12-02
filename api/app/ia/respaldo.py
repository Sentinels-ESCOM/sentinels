"""Proveedor de respaldo (S043-P1, ADR-0014) sin saltarse la aceptación del usuario (RN-09).

Si el proveedor principal falla (400/401/403/404/429/5xx/529 tras su único reintento, tiempo
agotado o red), la MISMA consulta se intenta una vez con el proveedor de respaldo. Solo pasa si la
aceptación vigente del proyecto incluye al respaldo: una aceptación «claude» vale solo para Claude;
«claude+gemini» habilita el respaldo. Lo mismo para la cabecera X-Modelo-Preferido: solo elige un
proveedor que esté en la aceptación; si no, se usa el principal.

Quién aceptó qué lo sabe el candado, no la ruta: `CandadoConsultas.ejecutar_con_candado` pone los
proveedores aceptados en `PROVEEDORES_ACEPTADOS` mientras corre la llamada, y este envoltorio los
lee en cada llamada. Fuera del candado no hay aceptación conocida: solo se usa el principal.
Todo ocurre dentro de la reserva del candado: una petición = una consulta de la cuota.
"""

import logging
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from .provider import LlmProvider, ProviderUnavailableError

registro_log = logging.getLogger("app.ia.respaldo")

SEPARADOR_ACEPTACION = "+"

# Fallos del principal que justifican intentar el respaldo. http_status None = tiempo agotado o
# fallo de red (urlopen no llegó a responder). Una respuesta inválida del modelo NO pasa al
# respaldo: el proveedor sí contestó (ResponseValidationError, no ProviderUnavailableError).
CODIGOS_QUE_PASAN_AL_RESPALDO = frozenset({400, 401, 403, 404, 429, 529})

PROVEEDORES_ACEPTADOS: ContextVar[frozenset[str] | None] = ContextVar(
    "proveedores_aceptados", default=None
)


def proveedores_de_aceptacion(valor: str | None) -> frozenset[str]:
    """«claude+gemini» → {claude, gemini}; «claude» → {claude}; vacío → conjunto vacío."""
    if not valor:
        return frozenset()
    return frozenset(
        parte.strip().lower() for parte in valor.split(SEPARADOR_ACEPTACION) if parte.strip()
    )


def clave_de_aceptacion(principal: str, respaldo: str | None) -> str:
    """El texto que se guarda en aceptaciones_ia.proveedor: «claude» o «claude+gemini»."""
    return f"{principal}{SEPARADOR_ACEPTACION}{respaldo}" if respaldo else principal


@contextmanager
def con_proveedores_aceptados(aceptados: frozenset[str]) -> Iterator[None]:
    """Mientras dura el bloque, el envoltorio sabe qué proveedores aceptó el usuario."""
    marca = PROVEEDORES_ACEPTADOS.set(aceptados)
    try:
        yield
    finally:
        PROVEEDORES_ACEPTADOS.reset(marca)


def pasa_al_respaldo(error: ProviderUnavailableError) -> bool:
    estado = error.http_status
    return estado is None or estado in CODIGOS_QUE_PASAN_AL_RESPALDO or estado >= 500


class ProveedorConRespaldo:
    """Cumple `LlmProvider`; elige en cada llamada según la aceptación vigente.

    - `principal`: el configurado (LLM_PROVEEDOR o el del administrador). Siempre aceptado si el
      candado dejó pasar la consulta.
    - `preferido`: el de X-Modelo-Preferido, si la lista blanca lo permite. Se usa solo si está en
      la aceptación; si no, se ignora.
    - `respaldo`: LLM_PROVEEDOR_RESPALDO. Se intenta UNA vez, solo si está en la aceptación.

    `name`, `model`, `last_usage` y `last_model_version` son los del proveedor que contestó la
    última llamada (o, antes de llamar, los del principal): así el `modelo` de la respuesta es el
    real y la web lo muestra donde ya lo muestra. Si el respaldo contestó, las llamadas siguientes
    de la misma petición (los pasos del agente) van directo a él.
    """

    def __init__(
        self,
        principal: LlmProvider,
        *,
        respaldo: LlmProvider | None = None,
        preferido: LlmProvider | None = None,
    ) -> None:
        self.principal = principal
        self.respaldo = respaldo
        self.preferido = preferido
        self._activo: Any = principal
        self._fijo: Any = None

    # --- Lo que leen los servicios y las rutas -------------------------------------------------
    @property
    def name(self) -> str:
        return self._activo.name

    @property
    def model(self) -> str:
        return self._activo.model

    @property
    def last_usage(self) -> Any:
        return getattr(self._activo, "last_usage", None)

    @property
    def last_model_version(self) -> Any:
        return getattr(self._activo, "last_model_version", None)

    # --- Elección --------------------------------------------------------------------------------
    def _orden(self) -> list[Any]:
        """Primero y segundo intento según la aceptación vigente; el segundo puede faltar."""
        aceptados = PROVEEDORES_ACEPTADOS.get()
        if aceptados is None:
            # Fuera del candado no se sabe qué aceptó el usuario: solo el principal.
            return [self.principal]
        if self._fijo is not None:
            return [self._fijo]
        primero = self.principal
        if self.preferido is not None and self.preferido.name in aceptados:
            primero = self.preferido
        orden = [primero]
        for candidato in (self.principal, self.respaldo):
            if (
                candidato is not None
                and candidato is not primero
                and candidato.name != primero.name
                and candidato.name in aceptados
            ):
                orden.append(candidato)
                break
        return orden

    async def _llamar(self, metodo: str, *args: Any) -> Mapping[str, Any]:
        orden = self._orden()
        primero = orden[0]
        self._activo = primero
        try:
            return await getattr(primero, metodo)(*args)
        except ProviderUnavailableError as error:
            if len(orden) < 2 or not pasa_al_respaldo(error):
                raise
            segundo = orden[1]
            registro_log.warning(
                "Respaldo de IA: %s/%s falló (http_status=%s, tipo=%s); se intenta %s/%s",
                primero.name, primero.model,
                error.http_status if error.http_status is not None else "sin_respuesta",
                error.tipo or "desconocido", segundo.name, segundo.model,
            )
        self._activo = segundo
        resultado = await getattr(segundo, metodo)(*args)
        self._fijo = segundo
        registro_log.info("Respaldo de IA: contestó %s/%s", segundo.name, segundo.model)
        return resultado

    # --- LlmProvider -----------------------------------------------------------------------------
    async def generate_explanation(self, request, max_output_tokens):
        return await self._llamar("generate_explanation", request, max_output_tokens)

    async def generate_context_elements(self, context_text, max_output_tokens):
        return await self._llamar("generate_context_elements", context_text, max_output_tokens)

    async def generate_correction(self, request, max_output_tokens):
        return await self._llamar("generate_correction", request, max_output_tokens)

    async def generate_alternatives(self, request, max_output_tokens):
        return await self._llamar("generate_alternatives", request, max_output_tokens)

    async def generate_agent_step(self, request, max_output_tokens):
        return await self._llamar("generate_agent_step", request, max_output_tokens)

    async def generate_rule_matches(self, request, max_output_tokens):
        return await self._llamar("generate_rule_matches", request, max_output_tokens)

    async def generate_tests(self, request, max_output_tokens):
        return await self._llamar("generate_tests", request, max_output_tokens)
