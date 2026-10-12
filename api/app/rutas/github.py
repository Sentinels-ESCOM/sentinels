"""POST /proyectos/{id}/github (SP3-A02)."""

import io
import zipfile
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.ingesta.github import GitHubNoDisponible, RepoInvalido, descargar_zip_github
from app.ingesta.validacion import validar_zip
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["carga"])


class GithubEntrada(BaseModel):
    url: str


def _con_contenido(datos: bytes, archivos: list[dict]) -> list[dict]:
    """Agrega el texto de cada archivo, leído en memoria (nada se extrae ni se ejecuta)."""
    with zipfile.ZipFile(io.BytesIO(datos)) as zf:
        return [
            {**a, "contenido": zf.read(a["ruta"]).decode("utf-8", errors="replace")}
            for a in archivos
        ]


@router.post("/{proyecto_id}/github")
def cargar_github(
    proyecto_id: str,
    cuerpo: GithubEntrada,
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

    try:
        supabase.guardar_archivos(sesion.token, proyecto_id, _con_contenido(datos, res.archivos))
    except ErrorSupabase as e:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from e
    return {"archivos": res.archivos}