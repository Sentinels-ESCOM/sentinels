"""Administración (SP9-A04, RF-28): cuota de consultas de IA, reglas activas y proveedor del modelo.

Quién es administrador lo decide la BASE (RLS, migración 20261121120000_sp9_a04_administracion.sql),
no solo esta ruta: cada lectura y escritura va con el token del usuario, nunca con service_role.
Esta ruta además responde 403 `sin_permiso` a quien no está en `administradores`, para que la web
pueda decirlo claro; aunque alguien se saltara esa revisión, la base no le daría ni una fila.

Nunca se ve ni se escribe una llave desde aquí: solo el NOMBRE del proveedor (gemini o claude).
"""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app import configuracion
from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_http
from app.ia.candado import cuota_diaria_desde_entorno
from app.ia.factory import environment_setting
from app.motor import REGLAS_EVALUADAS
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/admin", tags=["administracion"])

MENSAJE_SIN_PERMISO = "Solo una cuenta administradora puede ver y cambiar la configuración."
MENSAJE_REGLA_DESCONOCIDA = "Alguna de las reglas no existe en el motor."

ProveedorElegible = Literal["gemini", "claude"]


class EstadoAdministrador(BaseModel):
    """Lo que la web necesita para mostrar o no el enlace «Administración»."""

    administrador: bool


class ConfiguracionEntrada(BaseModel):
    """Lo que manda la página /admin al guardar."""

    consultas_ia_por_dia: int = Field(
        ge=configuracion.CONSULTAS_MINIMAS,
        le=configuracion.CONSULTAS_MAXIMAS,
        description="Consultas al modelo que tiene cada usuario al día (0 a 1000).",
    )
    reglas_apagadas: list[str] = Field(
        default_factory=list,
        max_length=len(REGLAS_EVALUADAS),
        description="Reglas del motor que el análisis deja de evaluar (de reglas_disponibles).",
    )
    proveedor: ProveedorElegible = Field(description="Con qué proveedor se consulta al modelo.")


class ConfiguracionSalida(BaseModel):
    """La configuración que aplica hoy, con las opciones para la pantalla."""

    consultas_ia_por_dia: int
    reglas_apagadas: list[str]
    proveedor: str
    origen: Literal["administrador", "entorno"] = Field(
        description="«entorno» si nadie la ha guardado todavía (se usan las variables del servidor)."
    )
    actualizado_en: str | None = None
    reglas_disponibles: list[str]
    proveedores_disponibles: list[str]


def administrador_actual(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Sesion:
    """La sesión, si es de un administrador; si no, 403 sin_permiso."""
    try:
        es_admin = supabase.es_administrador(sesion.token, sesion.usuario_id)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    if not es_admin:
        raise error_http(403, "sin_permiso", MENSAJE_SIN_PERMISO)
    return sesion


def _proveedor_del_entorno() -> str:
    """El del servidor si es elegible; si no (p. ej. «simulado»), gemini para la pantalla."""
    del_entorno = environment_setting("LLM_PROVEEDOR", "LLM_PROVIDER", "gemini").strip().lower()
    return del_entorno if del_entorno in configuracion.PROVEEDORES_ELEGIBLES else "gemini"


def _salida(fila: dict | None) -> ConfiguracionSalida:
    leida = configuracion.desde_fila(fila)
    return ConfiguracionSalida(
        consultas_ia_por_dia=(
            leida.consultas_ia_por_dia
            if leida.consultas_ia_por_dia is not None
            else cuota_diaria_desde_entorno()
        ),
        reglas_apagadas=list(leida.reglas_apagadas),
        proveedor=leida.proveedor or _proveedor_del_entorno(),
        origen="administrador" if fila else "entorno",
        actualizado_en=str(fila["actualizado_en"]) if fila and fila.get("actualizado_en") else None,
        reglas_disponibles=list(REGLAS_EVALUADAS),
        proveedores_disponibles=list(configuracion.PROVEEDORES_ELEGIBLES),
    )


@router.get(
    "/sesion",
    response_model=EstadoAdministrador,
    summary="Dice si la cuenta de la sesión es administradora",
    responses={
        401: {"description": "Sin sesión."},
        503: {"description": "Supabase no respondió."},
    },
)
def estado_administrador(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> EstadoAdministrador:
    try:
        return EstadoAdministrador(
            administrador=supabase.es_administrador(sesion.token, sesion.usuario_id)
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error


@router.get(
    "/configuracion",
    response_model=ConfiguracionSalida,
    summary="Lee la cuota de consultas de IA, las reglas apagadas y el proveedor del modelo",
    responses={
        401: {"description": "Sin sesión."},
        403: {"description": "La cuenta no es administradora (sin_permiso)."},
        503: {"description": "Supabase no respondió."},
    },
)
def leer_configuracion(
    sesion: Annotated[Sesion, Depends(administrador_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ConfiguracionSalida:
    try:
        fila = supabase.leer_configuracion(sesion.token)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    return _salida(fila)


@router.put(
    "/configuracion",
    response_model=ConfiguracionSalida,
    summary="Cambia la cuota de consultas de IA, las reglas apagadas y el proveedor del modelo",
    responses={
        401: {"description": "Sin sesión."},
        403: {"description": "La cuenta no es administradora (sin_permiso)."},
        422: {"description": "Cuota fuera de 0 a 1000, regla que no existe o proveedor no elegible."},
        503: {"description": "Supabase no respondió."},
    },
)
def guardar_configuracion(
    entrada: ConfiguracionEntrada,
    sesion: Annotated[Sesion, Depends(administrador_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ConfiguracionSalida:
    desconocidas = set(entrada.reglas_apagadas) - set(REGLAS_EVALUADAS)
    if desconocidas:
        raise error_http(422, "entrada_invalida", MENSAJE_REGLA_DESCONOCIDA)
    datos = {
        "consultas_ia_por_dia": entrada.consultas_ia_por_dia,
        "reglas_apagadas": sorted(set(entrada.reglas_apagadas)),
        "proveedor": entrada.proveedor,
    }
    try:
        fila = supabase.guardar_configuracion(sesion.token, datos)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    if fila is None:
        # La base no dejó escribir (RLS): la última palabra es suya.
        raise error_http(403, "sin_permiso", MENSAJE_SIN_PERMISO)
    # Aplica desde la siguiente petición en este proceso; en otros, al vencer su caché (30 s).
    configuracion.fijar(configuracion.desde_fila(fila))
    return _salida(fila)
