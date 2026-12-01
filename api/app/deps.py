"""Dependencias comunes de las rutas /proyectos/{id}/..."""

from typing import Annotated

from fastapi import Depends

from app.auth import Sesion, sesion_actual
from app.errores import error_http
from app.supabase import ClienteSupabase, get_supabase


def proyecto_propio(
    id: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> str:
    """Devuelve el id si el proyecto es del usuario; si no existe o es ajeno, 404 (RN-05)."""
    if supabase.obtener_proyecto(sesion.token, id) is None:
        raise error_http(404, "no_encontrado", "Proyecto no encontrado.")
    return id
