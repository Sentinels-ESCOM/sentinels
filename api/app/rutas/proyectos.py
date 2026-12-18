"""POST/GET /proyectos (SP3-A01.1), GET y DELETE /proyectos/{id} (SP6-A21, SP3-A01.4) y los
elementos revisados del contexto (SP3-A09, guardados en Supabase desde SP6-A21)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.deps import proyecto_propio
from app.modelos import (
    ElementosGuardados,
    ListaElementos,
    ListaProyectos,
    Proyecto,
    ProyectoDeLista,
    ProyectoNuevo,
)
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


@router.get("", response_model=ListaProyectos, response_model_exclude_unset=True)
def listar_proyectos(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ListaProyectos:
    try:
        # S043-P5: una sola consulta trae los proyectos y el último análisis de cada uno.
        filas = supabase.listar_proyectos_con_ultimo(sesion.token)
    except ErrorSupabase as error:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from error
    return ListaProyectos(proyectos=[ProyectoDeLista.desde_fila(f) for f in filas])


@router.get("/{id}", response_model=Proyecto)
def leer_proyecto(
    id: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Proyecto:
    """El proyecto de la sesión; si no existe o es de otra cuenta, 404 (RN-05)."""
    fila = supabase.leer_proyecto(sesion.token, id)
    if fila is None:
        raise HTTPException(404, "Proyecto no encontrado.")
    return Proyecto.desde_fila(fila)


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


@router.get("/{id}/contexto/elementos", response_model=ElementosGuardados)
def leer_elementos(
    id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ElementosGuardados:
    """Las reglas que el usuario revisó y guardó, en su orden (SP6-A21). Sin guardar: lista vacía."""
    filas = supabase.leer_elementos(sesion.token, id)
    return ElementosGuardados(
        elementos=[
            {
                "id": f["clave"],
                "tipo": f["tipo"],
                "texto": f["texto"],
                "frase_origen": f["frase_origen"],
            }
            for f in filas
        ],
        actualizado_en=max((str(f["creado_en"]) for f in filas), default=None),
    )


@router.put("/{id}/contexto/elementos", response_model=ListaElementos)
def guardar_elementos(
    id: Annotated[str, Depends(proyecto_propio)],
    payload: ListaElementos,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ListaElementos:
    """Reemplaza la lista de elementos validados del proyecto (SP3-A09; en Supabase desde SP6-A21)."""
    supabase.reemplazar_elementos(
        sesion.token,
        id,
        [
            {
                "clave": e.id,
                "tipo": e.tipo.value,
                "texto": e.texto,
                "frase_origen": e.frase_origen,
            }
            for e in payload.elementos
        ],
    )
    return payload
