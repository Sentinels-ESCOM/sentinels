"""Contexto en lenguaje natural del proyecto (SP3-A03.2). Es opcional (RN-08)."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.auth import Sesion, sesion_actual
from app.deps import proyecto_propio
from app.modelos import Contexto, ContextoNuevo
from app.supabase import ClienteSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["contexto"])

LIMITE_CONTEXTO = 20000


@router.get("/{id}/contexto", response_model=Contexto)
def leer_contexto(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Contexto:
    """Sin contexto guardado devuelve texto vacío: el proyecto funciona igual (RN-08)."""
    fila = supabase.leer_contexto(sesion.token, proyecto_id)
    if fila is None:
        return Contexto(texto="", actualizado_en=None)
    return Contexto(texto=fila["texto"], actualizado_en=fila.get("updated_at"))


@router.put("/{id}/contexto", response_model=Contexto)
def guardar_contexto(
    datos: ContextoNuevo,
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Contexto:
    if len(datos.texto) > LIMITE_CONTEXTO:
        raise HTTPException(422, "El contexto supera los 20 000 caracteres.")
    if "\x00" in datos.texto:
        raise HTTPException(422, "El contexto contiene caracteres no permitidos.")
    ahora = datetime.now(UTC).isoformat()
    fila = supabase.guardar_contexto(
        sesion.token, sesion.usuario_id, proyecto_id, datos.texto, ahora
    )
    return Contexto(texto=fila["texto"], actualizado_en=fila.get("updated_at"))
