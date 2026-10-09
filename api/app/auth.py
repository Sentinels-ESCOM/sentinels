"""Identifica al usuario con el token de Supabase (SP3-A01.2)."""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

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
        raise HTTPException(401, MENSAJE_SIN_SESION, headers={"WWW-Authenticate": "Bearer"})
    try:
        usuario = supabase.usuario_de_token(credenciales.credentials)
    except ErrorSupabase as error:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from error
    if not usuario or not usuario.get("id"):
        raise HTTPException(401, MENSAJE_SIN_SESION, headers={"WWW-Authenticate": "Bearer"})
    return Sesion(usuario_id=str(usuario["id"]), token=credenciales.credentials)
