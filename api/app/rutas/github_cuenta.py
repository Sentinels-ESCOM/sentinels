"""GitHub con la cuenta del usuario (SP5-A10.2 a A10.4, ADR-0010).

GET /github/instalar · POST /github/conexion · DELETE /github/conexion · GET /github/repos. La carga
de un repositorio con {repo} está en app/rutas/github.py y usa conexion_del_usuario.

Las respuestas llevan solo {url}, {conectado, cuenta} o [{nombre, privado, actualizado}]: ningún
token de GitHub llega a la web ni a la base. La fila de github_conexiones (installation_id, login y
la firma de la API) se lee y se escribe con el token del usuario de la sesión, nunca con
service_role, así que la RLS por dueño decide qué fila ve cada quien.

Sin las seis variables de la app, estas rutas responden 503 y la carga por URL pública sigue igual.
"""

import logging
import time
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field, field_validator

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.ingesta.github import GitHubNoDisponible
from app.ingesta.github_app import (
    ClienteGithubApp,
    CodigoRechazado,
    EstadoInvalido,
    GithubNoConfigurado,
    InstalacionAjena,
    InstalacionRevocada,
    RepoNoAutorizado,
    comprobar_estado,
    conexion_firmada,
    config_desde_entorno,
    firmar_conexion,
    firmar_estado,
    motivo_sin_config,
    url_instalacion,
)
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

registro = logging.getLogger(__name__)

router = APIRouter(prefix="/github", tags=["github"])

MENSAJE_NO_CONFIGURADO = "La conexión con GitHub no está configurada en el servidor."
MENSAJE_SIN_CONEXION = "Conecta tu cuenta de GitHub para continuar."
MENSAJE_RECONECTAR = "Conecta GitHub de nuevo."
MENSAJE_ESTADO = (
    "La conexión con GitHub caducó o no es válida. Vuelve a intentarlo desde tu proyecto."
)
MENSAJE_CODIGO = "GitHub no aceptó la autorización. Vuelve a conectar GitHub desde tu proyecto."
MENSAJE_AJENA = "Esa instalación de GitHub no está disponible para tu cuenta."
MENSAJE_REPO_NO_AUTORIZADO = (
    "El repositorio no existe o no lo autorizaste para Sentinels en GitHub."
)


# --- Dependencias (las pruebas cambian el transporte y el reloj) ---------------------------------


def transporte_github() -> httpx.BaseTransport | None:
    """Transporte HTTP hacia GitHub; None es la red real. Las pruebas ponen httpx.MockTransport."""
    return None


def reloj_github() -> float:
    """Segundos de época para el `state` y el JWT; las pruebas lo fijan."""
    return time.time()


def cliente_github_opcional(
    transporte: Annotated[httpx.BaseTransport | None, Depends(transporte_github)],
    ahora: Annotated[float, Depends(reloj_github)],
) -> ClienteGithubApp | None:
    """El cliente de la app, o None si el servidor no tiene sus variables (la URL pública sigue)."""
    config = config_desde_entorno()
    if config is None:
        return None
    return ClienteGithubApp(config, transporte=transporte, reloj=lambda: ahora)


def cliente_github(
    cliente: Annotated[ClienteGithubApp | None, Depends(cliente_github_opcional)],
) -> ClienteGithubApp:
    if cliente is None:
        registro.warning("GitHub con cuenta sin configurar: %s", motivo_sin_config())
        raise HTTPException(503, MENSAJE_NO_CONFIGURADO)
    return cliente


# --- La conexión guardada del usuario ------------------------------------------------------------


def olvidar_conexion(sesion: Sesion, supabase: ClienteSupabase) -> None:
    """Borra la fila del usuario. Si Supabase falla, la siguiente petición lo vuelve a intentar."""
    try:
        supabase.borrar_conexion_github(sesion.token, sesion.usuario_id)
    except ErrorSupabase:
        registro.warning("No se pudo borrar la conexión de GitHub del usuario")


def conexion_del_usuario(
    sesion: Sesion, supabase: ClienteSupabase, cliente: ClienteGithubApp
) -> int:
    """installation_id de la conexión del usuario; 401 si no tiene o si la fila no es de la API."""
    try:
        fila = supabase.leer_conexion_github(sesion.token, sesion.usuario_id)
    except ErrorSupabase as error:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from error
    if fila is None:
        raise HTTPException(401, MENSAJE_SIN_CONEXION)
    installation_id = conexion_firmada(cliente.config.secreto_estado, sesion.usuario_id, fila)
    if installation_id is None:
        # Una fila escrita fuera de la API (o firmada con otro secreto): no se usa y se borra.
        registro.warning("Conexión de GitHub con firma inválida; se borra")
        olvidar_conexion(sesion, supabase)
        raise HTTPException(401, MENSAJE_RECONECTAR)
    return installation_id


def error_de_github(error: Exception, sesion: Sesion, supabase: ClienteSupabase) -> HTTPException:
    """Respuesta para un error de app/ingesta/github_app.py; la instalación revocada se olvida."""
    if isinstance(error, InstalacionRevocada):
        olvidar_conexion(sesion, supabase)
        return HTTPException(401, MENSAJE_RECONECTAR)
    if isinstance(error, RepoNoAutorizado):
        return HTTPException(404, MENSAJE_REPO_NO_AUTORIZADO)
    if isinstance(error, GithubNoConfigurado):
        return HTTPException(503, MENSAJE_NO_CONFIGURADO)
    # GitHubNoDisponible: su mensaje es fijo y en español.
    return HTTPException(503, str(error))


# --- Modelos -------------------------------------------------------------------------------------


class InstalacionGithub(BaseModel):
    url: str


class ConexionEntrada(BaseModel):
    """Lo que GitHub agrega a /github/callback y la web manda tal cual (web/src/lib/github.ts)."""

    code: str = Field(min_length=1, max_length=256)
    installation_id: str = Field(pattern=r"^[1-9][0-9]{0,17}$")
    state: str = Field(min_length=1, max_length=1024)

    @field_validator("installation_id", mode="before")
    @classmethod
    def _numero_como_texto(cls, valor):
        # La web lo manda como texto de dígitos; un número entero también se acepta.
        if isinstance(valor, int) and not isinstance(valor, bool):
            return str(valor)
        return valor


class ConexionGithub(BaseModel):
    conectado: bool
    cuenta: str


class RepositorioGithub(BaseModel):
    nombre: str
    privado: bool
    actualizado: str


_SIN_SESION = {401: {"description": "Sin sesión, o GitHub sin conectar."}}
_NO_DISPONIBLE = {
    503: {"description": "GitHub o Supabase no respondieron, o la app no está configurada."}
}


# --- Rutas ---------------------------------------------------------------------------------------


@router.get(
    "/instalar", response_model=InstalacionGithub, responses={**_SIN_SESION, **_NO_DISPONIBLE}
)
def instalar(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    cliente: Annotated[ClienteGithubApp, Depends(cliente_github)],
    ahora: Annotated[float, Depends(reloj_github)],
) -> InstalacionGithub:
    """Dirección para instalar la app en GitHub, con un `state` ligado a este usuario (10 min)."""
    estado = firmar_estado(cliente.config.secreto_estado, sesion.usuario_id, ahora)
    return InstalacionGithub(url=url_instalacion(cliente.config.slug, estado))


@router.post(
    "/conexion",
    response_model=ConexionGithub,
    responses={
        400: {"description": "`state` caducado, alterado o de otro usuario, o `code` rechazado."},
        403: {"description": "La instalación no es del usuario de GitHub que autorizó."},
        **_SIN_SESION,
        **_NO_DISPONIBLE,
    },
)
def conectar(
    cuerpo: ConexionEntrada,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    cliente: Annotated[ClienteGithubApp, Depends(cliente_github)],
    ahora: Annotated[float, Depends(reloj_github)],
) -> ConexionGithub:
    """Valida el `state`, comprueba la instalación con GitHub y guarda la conexión, sin tokens."""
    secreto = cliente.config.secreto_estado
    try:
        comprobar_estado(secreto, cuerpo.state, sesion.usuario_id, ahora)
    except EstadoInvalido as error:
        registro.info("state de GitHub rechazado (%s)", error)
        raise HTTPException(400, MENSAJE_ESTADO) from error

    installation_id = int(cuerpo.installation_id)
    try:
        login = cliente.verificar_instalacion(cuerpo.code, installation_id)
    except CodigoRechazado as error:
        raise HTTPException(400, MENSAJE_CODIGO) from error
    except InstalacionAjena as error:
        raise HTTPException(403, MENSAJE_AJENA) from error
    except (GithubNoConfigurado, GitHubNoDisponible) as error:
        raise error_de_github(error, sesion, supabase) from error

    firma = firmar_conexion(secreto, sesion.usuario_id, installation_id, login)
    try:
        supabase.guardar_conexion_github(
            sesion.token, sesion.usuario_id, installation_id, login, firma
        )
    except ErrorSupabase as error:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from error
    return ConexionGithub(conectado=True, cuenta=login)


@router.delete(
    "/conexion",
    status_code=204,
    dependencies=[Depends(cliente_github)],
    responses={**_SIN_SESION, **_NO_DISPONIBLE},
)
def desconectar(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Response:
    """Borra la conexión del usuario (la app sigue instalada en GitHub hasta que él la quite)."""
    try:
        supabase.borrar_conexion_github(sesion.token, sesion.usuario_id)
    except ErrorSupabase as error:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from error
    return Response(status_code=204)


@router.get(
    "/repos",
    response_model=list[RepositorioGithub],
    responses={**_SIN_SESION, **_NO_DISPONIBLE},
)
def listar_repos(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    cliente: Annotated[ClienteGithubApp, Depends(cliente_github)],
) -> list[RepositorioGithub]:
    """Solo los repositorios que el usuario eligió para la app en GitHub (públicos y privados)."""
    installation_id = conexion_del_usuario(sesion, supabase, cliente)
    try:
        lista = cliente.listar_repos(installation_id)
    except (InstalacionRevocada, GithubNoConfigurado, GitHubNoDisponible) as error:
        raise error_de_github(error, sesion, supabase) from error
    return [RepositorioGithub(**r) for r in lista]
