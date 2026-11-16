"""Manejador común de errores con código cerrado del contrato v0.8 (SP8-A14).

Convierte excepciones HTTP, errores de validación, fallos de proveedores de IA,
fallos de Supabase, errores del entorno aislado (Docker) y excepciones inesperadas
en respuestas uniformes `{codigo, mensaje}` según `api/app/ia/error.schema.json`,
preservando los estados HTTP existentes y evitando fugar texto crudo externo.
"""

import ast
import logging
import subprocess
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.esquemas_s8 import CODIGOS_ERROR_API, validar_error
from app.ia.candado import (
    MENSAJE_INTENTOS_AGOTADOS,
    MOTIVO_CUOTA_AGOTADA,
    MOTIVO_INTENTOS_AGOTADOS,
    MOTIVO_SIN_ACEPTACION,
    IntentosFallidosAgotados,
    VerificacionConsulta,
    mensaje_de_negacion,
)
from app.ia.provider import ProviderUnavailableError
from app.motor import MotorNoDisponible
from app.supabase import ErrorSupabase

registro_log = logging.getLogger(__name__)

MENSAJE_SIN_SESION_DEFECTO = "Inicia sesión para continuar."
MENSAJE_SIN_PERMISO_DEFECTO = "No tienes permiso para ver esto."
MENSAJE_NO_ENCONTRADO_DEFECTO = "No encontramos el recurso solicitado."
MENSAJE_ENTRADA_INVALIDA_DEFECTO = "Los datos enviados no son válidos."
MENSAJE_SERVICIO_EXTERNO_DEFECTO = "El servicio externo no respondió; lo demás sigue funcionando."
MENSAJE_IA_NO_RESPONDE = "El proveedor del modelo no contestó; intenta en unos minutos."
MENSAJE_ENTORNO_NO_DISPONIBLE = (
    "Las pruebas no se ejecutaron: el entorno aislado no está disponible."
)
MENSAJE_TIEMPO_AGOTADO = (
    "Tardó más de lo permitido y se detuvo. Prueba con un archivo más pequeño o inténtalo de nuevo."
)
MENSAJE_ERROR_INTERNO = "Algo falló de nuestro lado; intenta de nuevo más tarde."
MENSAJE_MOTOR_NO_DISPONIBLE = "El motor de análisis no está disponible."

_CODIGOS_POR_HTTP: dict[int, str] = {
    400: "entrada_invalida",
    401: "sin_sesion",
    403: "sin_permiso",
    404: "no_encontrado",
    405: "entrada_invalida",
    409: "entrada_invalida",
    422: "entrada_invalida",
    429: "sin_cuota",
    500: "error_interno",
    502: "error_interno",
    503: "error_interno",
    504: "tiempo_agotado",
}

_MENSAJES_POR_CODIGO: dict[str, str] = {
    "sin_sesion": MENSAJE_SIN_SESION_DEFECTO,
    "sin_permiso": MENSAJE_SIN_PERMISO_DEFECTO,
    "no_encontrado": MENSAJE_NO_ENCONTRADO_DEFECTO,
    "entrada_invalida": MENSAJE_ENTRADA_INVALIDA_DEFECTO,
    "sin_aceptacion": "Para usar la IA primero acepta el envío al proveedor.",
    "sin_cuota": "Llegaste al límite de hoy; intenta mañana.",
    "ia_intentos_agotados": MENSAJE_INTENTOS_AGOTADOS,
    "ia_no_responde": MENSAJE_IA_NO_RESPONDE,
    "entorno_no_disponible": MENSAJE_ENTORNO_NO_DISPONIBLE,
    "tiempo_agotado": MENSAJE_TIEMPO_AGOTADO,
    "error_interno": MENSAJE_ERROR_INTERNO,
}

MODULOS_RUTAS_ANALISIS_E_IA: tuple[str, ...] = (
    "analisis.py",
    "aceptacion_ia.py",
    "contexto_ia.py",
    "explicacion.py",
    "correccion.py",
    "alternativas.py",
    "resumen.py",
    "reglas.py",
    "cuota.py",
)


class EntornoNoDisponibleError(RuntimeError):
    """El entorno aislado (Docker) falló o no está disponible para ejecutar pruebas."""


class TiempoAgotadoError(TimeoutError):
    """Una operación superó el límite de tiempo permitido."""


class RutaSinCodigoError(RuntimeError):
    """La auditoría detectó una ruta de análisis o IA sin código cerrado o sin manejador común."""


class ErrorApiHttp(HTTPException):
    """Excepción HTTP con código cerrado del contrato v0.8 y mensaje seguro en español."""

    def __init__(
        self,
        status_code: int,
        codigo: str,
        mensaje: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> None:
        if codigo not in CODIGOS_ERROR_API:
            raise ValueError(f"Código de error no permitido: {codigo!r}")
        texto = mensaje.strip() if isinstance(mensaje, str) else ""
        if not texto:
            texto = _MENSAJES_POR_CODIGO[codigo]
        super().__init__(status_code=status_code, detail=texto, headers=headers)
        self.codigo = codigo
        self.mensaje = texto


def error_http(
    status_code: int,
    codigo: str,
    mensaje: str,
    *,
    headers: dict[str, str] | None = None,
) -> ErrorApiHttp:
    """Construye una ErrorApiHttp con código cerrado validado."""
    return ErrorApiHttp(status_code, codigo, mensaje, headers=headers)


def codigo_por_http(status_code: int) -> str:
    """Asigna el código de la lista cerrada correspondiente a un estado HTTP."""
    if status_code in _CODIGOS_POR_HTTP:
        return _CODIGOS_POR_HTTP[status_code]
    return "error_interno" if status_code >= 500 else "entrada_invalida"


def error_del_candado(
    verificacion: VerificacionConsulta,
    mensajes_por_codigo: dict[int, str],
) -> ErrorApiHttp:
    """Convierte la negación de `CandadoConsultas` en `ErrorApiHttp` con su código exacto."""
    if verificacion.motivo == MOTIVO_INTENTOS_AGOTADOS:
        codigo = "ia_intentos_agotados"
    elif verificacion.codigo_http == 403 or verificacion.motivo == MOTIVO_SIN_ACEPTACION:
        codigo = "sin_aceptacion"
    elif verificacion.codigo_http == 429 or verificacion.motivo == MOTIVO_CUOTA_AGOTADA:
        codigo = "sin_cuota"
    else:
        codigo = codigo_por_http(verificacion.codigo_http)
    mensaje = mensaje_de_negacion(verificacion, mensajes_por_codigo)
    return ErrorApiHttp(verificacion.codigo_http, codigo, mensaje)


def respuesta_error(
    status_code: int,
    codigo: str,
    mensaje: str,
    *,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Genera la respuesta JSON `{codigo, mensaje}` validada contra `error.schema.json`."""
    cuerpo = validar_error({"codigo": codigo, "mensaje": mensaje})
    return JSONResponse(status_code=status_code, content=cuerpo, headers=headers)


def _extraer_texto_seguro(detalle: Any, codigo: str) -> str:
    if isinstance(detalle, dict):
        if isinstance(detalle.get("mensaje"), str) and detalle["mensaje"].strip():
            return detalle["mensaje"].strip()
        if isinstance(detalle.get("motivo"), str) and detalle["motivo"].strip():
            return detalle["motivo"].strip()
    if isinstance(detalle, str) and detalle.strip():
        return detalle.strip()
    return _MENSAJES_POR_CODIGO[codigo]


def _extraer_codigo_y_mensaje_http(exc: StarletteHTTPException) -> tuple[str, str]:
    if isinstance(exc, ErrorApiHttp):
        return exc.codigo, exc.mensaje
    detalle = exc.detail
    if isinstance(detalle, dict):
        cod_crudo = detalle.get("codigo")
        if isinstance(cod_crudo, str) and cod_crudo in CODIGOS_ERROR_API:
            return cod_crudo, _extraer_texto_seguro(detalle, cod_crudo)
    codigo = codigo_por_http(exc.status_code)
    mensaje = _extraer_texto_seguro(detalle, codigo)
    return codigo, mensaje


def registrar_manejadores_error(app: FastAPI) -> None:
    """Registra los manejadores comunes de error v0.8 (`{codigo, mensaje}`) en la aplicación FastAPI."""

    @app.exception_handler(ErrorApiHttp)
    async def manejar_error_api_http(request: Request, exc: ErrorApiHttp) -> JSONResponse:
        return respuesta_error(exc.status_code, exc.codigo, exc.mensaje, headers=exc.headers)

    @app.exception_handler(StarletteHTTPException)
    async def manejar_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        codigo, mensaje = _extraer_codigo_y_mensaje_http(exc)
        return respuesta_error(exc.status_code, codigo, mensaje, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def manejar_datos_no_validos(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        campos = []
        for error in exc.errors():
            nombres = [parte for parte in error.get("loc", ())[1:] if isinstance(parte, str)]
            campos.append(nombres[0] if nombres else "cuerpo")
        unicos = ", ".join(dict.fromkeys(campos))
        return respuesta_error(422, "entrada_invalida", f"Datos no válidos: {unicos}.")

    @app.exception_handler(ErrorSupabase)
    async def manejar_supabase_no_disponible(request: Request, exc: ErrorSupabase) -> JSONResponse:
        registro_log.warning("Error de Supabase en %s %s: %s", request.method, request.url.path, type(exc).__name__)
        return respuesta_error(503, "error_interno", MENSAJE_SERVICIO_EXTERNO_DEFECTO)

    @app.exception_handler(IntentosFallidosAgotados)
    async def manejar_intentos_agotados(
        request: Request, exc: IntentosFallidosAgotados
    ) -> JSONResponse:
        return respuesta_error(429, "ia_intentos_agotados", MENSAJE_INTENTOS_AGOTADOS)

    @app.exception_handler(ProviderUnavailableError)
    async def manejar_proveedor_no_disponible(
        request: Request, exc: ProviderUnavailableError
    ) -> JSONResponse:
        registro_log.warning(
            "Proveedor de IA no disponible en %s %s (%s): %s",
            request.method,
            request.url.path,
            type(exc).__name__,
            exc,
        )
        return respuesta_error(503, "ia_no_responde", MENSAJE_IA_NO_RESPONDE)

    @app.exception_handler(MotorNoDisponible)
    async def manejar_motor_no_disponible(
        request: Request, exc: MotorNoDisponible
    ) -> JSONResponse:
        registro_log.warning("Motor no disponible en %s %s: %s", request.method, request.url.path, exc)
        return respuesta_error(503, "error_interno", MENSAJE_MOTOR_NO_DISPONIBLE)

    @app.exception_handler(EntornoNoDisponibleError)
    async def manejar_entorno_no_disponible(
        request: Request, exc: EntornoNoDisponibleError
    ) -> JSONResponse:
        registro_log.warning(
            "Entorno aislado no disponible en %s %s: %s",
            request.method,
            request.url.path,
            exc,
        )
        return respuesta_error(503, "entorno_no_disponible", MENSAJE_ENTORNO_NO_DISPONIBLE)

    @app.exception_handler(subprocess.CalledProcessError)
    async def manejar_error_docker(
        request: Request, exc: subprocess.CalledProcessError
    ) -> JSONResponse:
        registro_log.warning(
            "Falla de ejecución en entorno aislado (%s %s): código %s",
            request.method,
            request.url.path,
            exc.returncode,
        )
        return respuesta_error(503, "entorno_no_disponible", MENSAJE_ENTORNO_NO_DISPONIBLE)

    @app.exception_handler(subprocess.TimeoutExpired)
    async def manejar_timeout_subproceso(
        request: Request, exc: subprocess.TimeoutExpired
    ) -> JSONResponse:
        registro_log.warning(
            "Tiempo agotado en entorno aislado en %s %s (timeout=%ss)",
            request.method,
            request.url.path,
            exc.timeout,
        )
        return respuesta_error(504, "tiempo_agotado", MENSAJE_TIEMPO_AGOTADO)

    @app.exception_handler(TimeoutError)
    async def manejar_tiempo_agotado(request: Request, exc: TimeoutError) -> JSONResponse:
        registro_log.warning("Tiempo agotado en %s %s: %s", request.method, request.url.path, exc)
        return respuesta_error(504, "tiempo_agotado", MENSAJE_TIEMPO_AGOTADO)

    @app.exception_handler(Exception)
    async def manejar_error_inesperado(request: Request, exc: Exception) -> JSONResponse:
        registro_log.error(
            "Error interno no controlado en %s %s (%s): %s",
            request.method,
            request.url.path,
            type(exc).__name__,
            exc,
        )
        return respuesta_error(500, "error_interno", MENSAJE_ERROR_INTERNO)


MANEJADORES_REQUERIDOS = (
    ErrorApiHttp,
    StarletteHTTPException,
    RequestValidationError,
    ErrorSupabase,
    IntentosFallidosAgotados,
    ProviderUnavailableError,
    MotorNoDisponible,
    EntornoNoDisponibleError,
    subprocess.CalledProcessError,
    subprocess.TimeoutExpired,
    TimeoutError,
    Exception,
)


def auditar_errores_rutas(app: FastAPI) -> dict[str, Any]:
    """Verifica manejadores comunes y que las rutas de análisis/IA asignen códigos cerrados (SP8-A14.1/A14.3)."""
    faltantes = [
        exc_tipo.__name__
        for exc_tipo in MANEJADORES_REQUERIDOS
        if exc_tipo not in app.exception_handlers
    ]
    if faltantes:
        raise RutaSinCodigoError(
            f"Faltan manejadores comunes de error en FastAPI: {', '.join(faltantes)}."
        )

    dir_rutas = Path(__file__).resolve().parent / "rutas"
    sin_codigo: list[str] = []
    modulos_revisados: list[str] = []

    for nombre in MODULOS_RUTAS_ANALISIS_E_IA:
        ruta_archivo = dir_rutas / nombre
        if not ruta_archivo.exists():
            raise RutaSinCodigoError(f"No se encontró el módulo de rutas requerido: {nombre}")
        modulos_revisados.append(nombre)
        arbol = ast.parse(ruta_archivo.read_text(encoding="utf-8"), filename=str(ruta_archivo))
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Call):
                func = nodo.func
                es_http_sin_codigo = (
                    isinstance(func, ast.Name) and func.id == "HTTPException"
                ) or (
                    isinstance(func, ast.Attribute) and func.attr == "HTTPException"
                )
                if es_http_sin_codigo:
                    sin_codigo.append(f"{nombre}:{nodo.lineno}")

    if sin_codigo:
        raise RutaSinCodigoError(
            "Se detectaron excepciones HTTPException sin código cerrado del contrato v0.8 en "
            f"rutas de análisis/IA: {', '.join(sin_codigo)}. Usa `error_http(status, codigo, mensaje)`."
        )

    return {
        "manejadores": [e.__name__ for e in MANEJADORES_REQUERIDOS],
        "modulos_auditados": modulos_revisados,
    }
