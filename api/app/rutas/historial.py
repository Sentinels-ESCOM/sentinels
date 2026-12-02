"""Historial y comparación de dos análisis (RF-27, SP9-A03)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.deps import Sesion, get_supabase, proyecto_propio, sesion_actual
from app.supabase import ClienteSupabase

router = APIRouter(prefix="/proyectos", tags=["historial"])


@router.get("/{id}/analisis")
def listar_analisis(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> list[dict]:
    """Los análisis del proyecto, del más nuevo al más viejo (SP9-A03.1)."""
    filas = supabase.analisis_del_proyecto(sesion.token, proyecto_id)
    return [{**f, "creado_en": f["created_at"]} for f in filas]


def comparar_hallazgos(a, b):
    """Compara dos listas de hallazgos por su clave (no por el texto del mensaje)."""
    claves_a = {h["clave"] for h in a}
    claves_b = {h["clave"] for h in b}
    return {
        "nuevos": [h for h in b if h["clave"] not in claves_a],
        "resueltos": [h for h in a if h["clave"] not in claves_b],
        "persistentes": [h for h in b if h["clave"] in claves_a],
    }


@router.get("/{id}/analisis/comparar")
def comparar_analisis(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    a: str,
    b: str,
) -> dict:
    """Nuevos, resueltos y persistentes entre los análisis a y b (RF-27, SP9-A03.2)."""
    hallazgos_a = supabase.hallazgos_de_analisis(sesion.token, proyecto_id, a)
    hallazgos_b = supabase.hallazgos_de_analisis(sesion.token, proyecto_id, b)
    if hallazgos_a is None or hallazgos_b is None:
        raise HTTPException(status_code=404, detail="no_encontrado")
    return comparar_hallazgos(hallazgos_a, hallazgos_b)
