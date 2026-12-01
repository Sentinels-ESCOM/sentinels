"""Guarda de esquemas de IA (SP7-A15, PA-025.4).

Comprueba que toda ruta de la API que devuelva un resultado de la IA (explicación,
corrección, alternativas, resumen, regla) lo valida contra su esquema antes de responder.
Una prueba audita las rutas de FastAPI y falla si aparece una nueva ruta de IA sin esquema.
"""

import json
import logging
import re
from pathlib import Path
from typing import Any, Callable

from fastapi import FastAPI
from fastapi.routing import APIRoute
from jsonschema import Draft202012Validator
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.correccion import validar_correccion
from app.esquemas_s6 import validar_regla_ahora, validar_resumen
from app.esquemas_s7 import validar_alternativas
from app.ia.contracts import EXPLANATION_SCHEMA

DIR_IA = Path(__file__).resolve().parent / "ia"
registro_log = logging.getLogger(__name__)

MENSAJE_ERROR_FORMATO_IA = "La respuesta de la IA no cumplió el formato esperado."


class RutaSinEsquemaError(RuntimeError):
    """Se detectó una ruta de IA en la aplicación que no tiene un esquema registrado en la guarda."""


class RespuestaIAInvalidaError(ValueError):
    """Una ruta de IA intentó devolver una respuesta que no cumple con su esquema JSON."""


# Validador de respuesta de explicación para la ruta pública
ESQUEMA_RESPUESTA_EXPLICACION: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "ExplicacionRespuesta",
    "type": "object",
    "additionalProperties": False,
    "required": [
        "explicacion",
        "modelo",
        "version",
        "tokens",
        "contexto_usado",
        "estado",
        "advertencias",
    ],
    "properties": {
        "explicacion": {"type": ["string", "null"]},
        "modelo": {"type": "string", "minLength": 1},
        "version": {"type": "string", "minLength": 1},
        "tokens": {"type": ["object", "integer"]},
        "contexto_usado": {"type": "array", "items": {"type": "string"}},
        "estado": {"type": "string", "minLength": 1},
        "advertencias": {"type": "array", "items": {"type": "string"}},
    },
}

_VALIDADOR_RESPUESTA_EXPLICACION = Draft202012Validator(ESQUEMA_RESPUESTA_EXPLICACION)
_VALIDADOR_MODELO_EXPLICACION = Draft202012Validator(EXPLANATION_SCHEMA)
_VALIDADOR_CORRECCION_IA = Draft202012Validator(
    json.loads((DIR_IA / "correccion.schema.json").read_text(encoding="utf-8"))
)


def validar_explicacion(datos: Any) -> Any:
    """Valida la respuesta de explicación de hallazgo con IA contra su esquema."""
    if not isinstance(datos, dict):
        raise RespuestaIAInvalidaError("La explicación debe ser un objeto JSON.")
    errores = list(_VALIDADOR_RESPUESTA_EXPLICACION.iter_errors(datos))
    if errores:
        motivos = [f"{'.'.join(str(p) for p in e.absolute_path) or 'explicacion'}: {e.message}" for e in errores]
        raise RespuestaIAInvalidaError("; ".join(motivos))
    return datos


def validar_correccion_guarda(datos: Any) -> Any:
    """Valida la respuesta de corrección admitiendo veredicto como objeto estructurado o texto."""
    if not isinstance(datos, dict):
        raise RespuestaIAInvalidaError("La propuesta de corrección debe ser un objeto JSON.")

    veredicto = datos.get("veredicto")
    if isinstance(veredicto, dict):
        errores = list(_VALIDADOR_CORRECCION_IA.iter_errors(datos))
        if errores:
            motivos = [f"{'.'.join(str(p) for p in e.absolute_path) or 'correccion'}: {e.message}" for e in errores]
            raise RespuestaIAInvalidaError("; ".join(motivos))
        return datos

    try:
        return validar_correccion(datos)
    except Exception as exc:
        raise RespuestaIAInvalidaError(str(exc)) from exc


# Registro centralizado de las 5 rutas que devuelven resultados de IA
REGISTRO_ESQUEMAS_IA: dict[str, dict[str, Any]] = {
    "explicacion": {
        "nombre": "explicacion",
        "patron": "/proyectos/{id}/hallazgos/{hid}/explicacion",
        "metodo": "POST",
        "archivo_esquema": DIR_IA / "explanation.schema.json",
        "validador": validar_explicacion,
        "descripcion": "Explicación de hallazgo con IA (RF-21)",
    },
    "correccion": {
        "nombre": "correccion",
        "patron": "/proyectos/{id}/hallazgos/{hid}/correccion",
        "metodo": "POST",
        "archivo_esquema": DIR_IA / "correccion.schema.json",
        "validador": validar_correccion_guarda,
        "descripcion": "Propuesta de corrección como diff con IA (RF-33)",
    },
    "alternativas": {
        "nombre": "alternativas",
        "patron": "/proyectos/{id}/hallazgos/{hid}/alternativas",
        "metodo": "POST",
        "archivo_esquema": DIR_IA / "alternativas.schema.json",
        "validador": validar_alternativas,
        "descripcion": "Alternativas de corrección con IA (RF-35)",
    },
    "resumen": {
        "nombre": "resumen",
        "patron": "/proyectos/{id}/analisis/{aid}/resumen",
        "metodo": "POST",
        "archivo_esquema": DIR_IA / "resumen.schema.json",
        "validador": validar_resumen,
        "descripcion": "Resumen ejecutivo y priorización del diagnóstico (RF-34)",
    },
    "regla": {
        "nombre": "regla",
        "patron": "/proyectos/{id}/reglas/probar",
        "metodo": "POST",
        "archivo_esquema": DIR_IA / "regla-ahora.schema.json",
        "validador": validar_regla_ahora,
        "descripcion": "Evaluación ad-hoc de regla de negocio (RF-34 / SP6-A25)",
    },
}


def normalizar_patron_ruta(path: str) -> str:
    """Normaliza identificadores de parámetros en rutas para comparación estandarizada."""
    return path.replace("{proyecto_id}", "{id}")


def coincide_con_patron(patron: str, ruta_real: str) -> bool:
    """Comprueba si una ruta concreta coincide con un patrón parametrizado."""
    patron_norm = normalizar_patron_ruta(patron)
    ruta_norm = normalizar_patron_ruta(ruta_real)
    regex = "^" + re.sub(r"\{[^}]+\}", r"[^/]+", patron_norm) + "$"
    return bool(re.match(regex, ruta_norm))


def obtener_todas_las_rutas(app: FastAPI) -> list[APIRoute]:
    """Obtiene recursivamente todas las rutas APIRoute registradas en la aplicación FastAPI."""
    rutas: list[APIRoute] = []

    def _extraer(r: Any) -> None:
        if isinstance(r, APIRoute):
            rutas.append(r)
        elif hasattr(r, "original_router") and hasattr(r.original_router, "routes"):
            for sub in r.original_router.routes:
                _extraer(sub)
        elif hasattr(r, "routes"):
            for sub in r.routes:
                _extraer(sub)

    for route in app.routes:
        _extraer(route)
    return rutas


def es_ruta_resultado_ia(route: APIRoute) -> bool:
    """Determina si una ruta de FastAPI corresponde a una operación que devuelve resultados de IA."""
    patron = normalizar_patron_ruta(route.path)

    # Coincidencia directa por nombres de endpoints de resultados de IA
    palabras_clave = ["explicacion", "correccion", "alternativas", "resumen", "reglas/probar"]
    for kw in palabras_clave:
        if kw in patron:
            return True

    # Comprobación por tags de IA que devuelven resultados (excluyendo gestión de cuota o consentimiento)
    tags = [str(t).lower() for t in (route.tags or [])]
    if "ia" in tags or "correccion" in tags:
        if any(ex in patron for ex in ["/cuota", "/aceptacion-ia", "/contexto/procesar"]):
            return False
        return True

    return False


def auditar_rutas_ia(app: FastAPI) -> list[dict[str, Any]]:
    """Comprueba que cada ruta que devuelve un resultado de IA tenga su esquema registrado.

    Falla levantando RutaSinEsquemaError si se detecta cualquier ruta de IA nueva sin registrar.
    """
    todas = obtener_todas_las_rutas(app)
    rutas_ia_encontradas: list[dict[str, Any]] = []

    patrones_registrados = {
        normalizar_patron_ruta(info["patron"]): clave
        for clave, info in REGISTRO_ESQUEMAS_IA.items()
    }

    for route in todas:
        if "POST" in route.methods and es_ruta_resultado_ia(route):
            patron_norm = normalizar_patron_ruta(route.path)
            if patron_norm not in patrones_registrados:
                raise RutaSinEsquemaError(
                    f"Ruta de IA sin esquema registrado en la guarda: POST {route.path} "
                    f"(función: {route.name}). Toda ruta de IA debe registrar su esquema en REGISTRO_ESQUEMAS_IA."
                )
            clave = patrones_registrados[patron_norm]
            info = REGISTRO_ESQUEMAS_IA[clave]
            rutas_ia_encontradas.append({
                "clave": clave,
                "nombre": info["nombre"],
                "path": route.path,
                "patron": patron_norm,
                "funcion": route.name,
                "esquema": info["archivo_esquema"],
            })

    # Verificar que los esquemas registrados existan físicamente
    for clave, info in REGISTRO_ESQUEMAS_IA.items():
        esq_path = info["archivo_esquema"]
        if not esq_path.exists():
            raise FileNotFoundError(f"El esquema de IA {esq_path} no existe en el disco.")

    return rutas_ia_encontradas


def resolver_validador_por_ruta(path: str, metodo: str = "POST") -> Callable[[Any], Any] | None:
    """Encuentra el validador de esquema correspondiente a una ruta y método de la API."""
    for info in REGISTRO_ESQUEMAS_IA.values():
        metodo_esperado = info.get("metodo", "POST")
        if metodo.upper() == metodo_esperado.upper() and coincide_con_patron(info["patron"], path):
            return info["validador"]
    return None


def validar_salida_ia(tipo_o_ruta: str, datos: Any) -> Any:
    """Valida los datos contra el esquema de IA correspondiente al tipo o ruta indicada."""
    if tipo_o_ruta in REGISTRO_ESQUEMAS_IA:
        validador = REGISTRO_ESQUEMAS_IA[tipo_o_ruta]["validador"]
    else:
        validador = resolver_validador_por_ruta(tipo_o_ruta)

    if validador is None:
        raise RutaSinEsquemaError(f"No hay validador registrado para '{tipo_o_ruta}'.")

    try:
        return validador(datos)
    except Exception as exc:
        raise RespuestaIAInvalidaError(f"La respuesta de IA no cumple el esquema ({tipo_o_ruta}): {exc}") from exc


class GuardaEsquemasMiddleware(BaseHTTPMiddleware):
    """Middleware de seguridad que intercepta y valida contra su esquema toda respuesta 200 de rutas de IA."""

    async def dispatch(self, request: Request, call_next: Callable[[Request], Any]) -> Response:
        response = await call_next(request)

        # Valida respuestas exitosas (200 OK) en métodos registrados (POST o GET)
        if response.status_code == 200 and request.method in ("POST", "GET"):
            validador = resolver_validador_por_ruta(request.url.path, request.method)
            if validador is not None:
                body = [section async for section in response.body_iterator]
                cuerpo_bytes = b"".join(body)
                try:
                    datos = json.loads(cuerpo_bytes.decode("utf-8"))
                    validador(datos)
                    # Reinyectamos el cuerpo validado para que continúe la respuesta
                    return Response(
                        content=cuerpo_bytes,
                        status_code=response.status_code,
                        headers=dict(response.headers),
                        media_type=response.media_type,
                    )
                except Exception as error:
                    registro_log.error(
                        "Guarda de esquemas: la respuesta generada por la IA no cumple con el esquema formal en %s %s: %s",
                        request.method,
                        request.url.path,
                        error,
                    )
                    return JSONResponse(
                        status_code=500,
                        content={"codigo": "error_interno", "mensaje": MENSAJE_ERROR_FORMATO_IA},
                    )

        return response
