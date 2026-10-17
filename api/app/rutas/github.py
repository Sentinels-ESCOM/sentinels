"""POST /proyectos/{id}/github (SP3-A02)."""

import zipfile
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.archivos import guardar_archivos, leer_contenidos
from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.deps import proyecto_propio
from app.ingesta.github import GitHubNoDisponible, RepoInvalido, descargar_zip_github
from app.ingesta.validacion import validar_zip
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["carga"])


class GithubEntrada(BaseModel):
    url: str


@router.post("/{id}/github")
def cargar_github(
    cuerpo: GithubEntrada,
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> dict:
    try:
        datos = descargar_zip_github(cuerpo.url)
    except RepoInvalido as e:
        raise HTTPException(422, detail={"motivo": str(e)}) from e
    except GitHubNoDisponible as e:
        raise HTTPException(503, detail={"motivo": str(e)}) from e

    res = validar_zip(datos)
    if not res.aceptado:
        raise HTTPException(422, detail={"motivo": res.motivo})

    # Mismo guardado que la carga por zip (app/archivos.py): reemplaza el código del proyecto,
    # con owner_id, leyendo el zip en memoria (nada se extrae ni se ejecuta).
    try:
        contenidos = leer_contenidos(datos, [a["ruta"] for a in res.archivos])
    except (ValueError, zipfile.BadZipFile) as e:
        raise HTTPException(422, detail={"motivo": "No se pudo leer el contenido del zip."}) from e
    try:
        guardados = guardar_archivos(supabase, sesion, proyecto_id, res.archivos, contenidos)
    except ErrorSupabase as e:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from e
    return {"archivos": guardados}
