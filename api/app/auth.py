"""Identifica al usuario con el token de Supabase (SP3-A01.2)."""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app import configuracion
from app.errores import error_http
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

esquema_bearer = HTTPBearer(auto_error=False, description="Token de sesión de Supabase")

MENSAJE_SIN_SESION = "Inicia sesión para continuar."
MENSAJE_SERVICIO_EXTERNO = "El servicio externo no respondió; lo demás sigue funcionando."


@dataclass(frozen=True)
class Sesion:
    usuario_id: str
    token: str


def sesion_actual(
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(esquema_bearer)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Sesion:
    if credenciales is None or not credenciales.credentials:
        raise error_http(
            401, "sin_sesion", MENSAJE_SIN_SESION, headers={"WWW-Authenticate": "Bearer"}
        )
    try:
        usuario = supabase.usuario_de_token(credenciales.credentials)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    if not usuario or not usuario.get("id"):
        raise error_http(
            401, "sin_sesion", MENSAJE_SIN_SESION, headers={"WWW-Authenticate": "Bearer"}
        )
    # SP9-A04: la configuración del administrador (cuota, reglas apagadas, proveedor) queda al día
    # antes de que corra la ruta. Si no se puede leer, se sigue con la de antes o con el entorno.
    configuracion.refrescar_si_vencio(supabase, credenciales.credentials)
    return Sesion(usuario_id=str(usuario["id"]), token=credenciales.credentials)
