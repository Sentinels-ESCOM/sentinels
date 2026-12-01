"""POST /proyectos/{id}/github: por URL pública (SP3-A02) o, con la cuenta conectada, por {repo}
(SP5-A10.3, ADR-0010). Las dos pasan por los mismos límites de ADR-0006 y el mismo guardado."""

import zipfile
from typing import Annotated
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.archivos import guardar_archivos, leer_contenidos
from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.deps import proyecto_propio
from app.ingesta.github import GitHubNoDisponible, RepoInvalido, descargar_zip_github
from app.ingesta.github_app import (
    ClienteGithubApp,
    GithubNoConfigurado,
    InstalacionRevocada,
    RepoNoAutorizado,
    repo_valido,
)
from app.ingesta.validacion import validar_zip
from app.rutas.github_cuenta import (
    MENSAJE_NO_CONFIGURADO,
    cliente_github_opcional,
    conexion_del_usuario,
    error_de_github,
)
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["carga"])

MENSAJE_UNO_DE_LOS_DOS = (
    "Manda «repo» (un repositorio que autorizaste) o «url» (uno público), no los dos."
)
MENSAJE_FORMA_REPO = "El repositorio debe tener la forma dueño/repositorio."


class GithubEntrada(BaseModel):
    url: str | None = None
    repo: str | None = None


def _descargar_autorizado(
    repo: str,
    sesion: Sesion,
    supabase: ClienteSupabase,
    cliente: ClienteGithubApp | None,
) -> bytes:
    """Zip de un repositorio que el usuario eligió en la instalación de la app (ADR-0010 paso 4)."""
    if cliente is None:
        raise HTTPException(503, MENSAJE_NO_CONFIGURADO)
    repo = repo.strip()
    if not repo_valido(repo):
        raise HTTPException(422, MENSAJE_FORMA_REPO)
    installation_id = conexion_del_usuario(sesion, supabase, cliente)
    try:
        return cliente.descargar_repo(installation_id, repo)
    except RepoInvalido as e:
        raise HTTPException(422, detail={"motivo": str(e)}) from e
    except GitHubNoDisponible as e:
        raise HTTPException(503, detail={"motivo": str(e)}) from e
    except (InstalacionRevocada, RepoNoAutorizado, GithubNoConfigurado) as e:
        raise error_de_github(e, sesion, supabase) from e


def origen_github(repo: str | None, url: str | None) -> str | None:
    """«owner/repo» para proyectos.origen (S033-P4): del repo autorizado o de la URL pública."""
    if repo:
        return repo.strip() or None
    if not url:
        return None
    partes = [p for p in urlparse(url.strip()).path.split("/") if p]
    if len(partes) < 2:
        return None
    nombre = partes[1][:-4] if partes[1].endswith(".git") else partes[1]
    return f"{partes[0]}/{nombre}"


@router.post("/{id}/github")
def cargar_github(
    cuerpo: GithubEntrada,
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    cliente_github: Annotated[ClienteGithubApp | None, Depends(cliente_github_opcional)],
) -> dict:
    if (cuerpo.url is None) == (cuerpo.repo is None):
        raise HTTPException(422, MENSAJE_UNO_DE_LOS_DOS)
    if cuerpo.repo is not None:
        datos = _descargar_autorizado(cuerpo.repo, sesion, supabase, cliente_github)
    else:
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
        guardados = guardar_archivos(
            supabase, sesion, proyecto_id, res.archivos, contenidos,
            origen=origen_github(cuerpo.repo, cuerpo.url),
        )
    except ErrorSupabase as e:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from e
    return {"archivos": guardados}
