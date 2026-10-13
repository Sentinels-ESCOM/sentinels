"""POST/GET /proyectos (SP3-A01.1) y DELETE /proyectos/{id} (SP3-A01.4)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.deps import proyecto_propio
from app.modelos import ListaElementos, ListaProyectos, Proyecto, ProyectoNuevo
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["proyectos"])


@router.post("", status_code=201, response_model=Proyecto)
def crear_proyecto(
    datos: ProyectoNuevo,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Proyecto:
    try:
        fila = supabase.crear_proyecto(
            sesion.token, sesion.usuario_id, datos.nombre, datos.descripcion
        )
    except ErrorSupabase as error:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from error
    return Proyecto.desde_fila(fila)


@router.get("", response_model=ListaProyectos)
def listar_proyectos(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ListaProyectos:
    try:
        filas = supabase.listar_proyectos(sesion.token)
    except ErrorSupabase as error:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from error
    return ListaProyectos(proyectos=[Proyecto.desde_fila(f) for f in filas])


@router.delete("/{id}", status_code=204)
def borrar_proyecto(
    id: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Response:
    """Borra el proyecto con sus archivos y su contexto (en cascada, RN-07)."""
    if not supabase.borrar_proyecto(sesion.token, id):
        raise HTTPException(404, "Proyecto no encontrado.")
    return Response(status_code=204)


# Almacén provisional en memoria para SP3-A09
almacen_elementos: dict[str, ListaElementos] = {}


@router.put("/{id}/contexto/elementos", response_model=ListaElementos)
def guardar_elementos(
    id: Annotated[str, Depends(proyecto_propio)],
    payload: ListaElementos,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
) -> ListaElementos:
    """Guarda la lista de elementos validados (SP3-A09)."""
    almacen_elementos[id] = payload
    return payload
