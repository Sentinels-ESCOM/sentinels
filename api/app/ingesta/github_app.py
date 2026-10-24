"""GitHub con la cuenta del usuario por una GitHub App (SP5-A10, ADR-0010).

Aquí viven la configuración de la app, el `state` firmado del recorrido de instalación, la firma de
la fila de github_conexiones y el cliente HTTP de GitHub: cambiar el `code` por un token de usuario,
comprobar la instalación, pedir el token de instalación, listar repositorios y bajar el zip. Las
rutas están en app/rutas/github_cuenta.py y app/rutas/github.py.

Ningún token sale de este módulo: el de usuario vive solo dentro de verificar_instalacion (se
descarta, ADR-0010 paso 3) y el de instalación solo dentro de listar_repos o descargar_repo. Ninguno
se registra ni se devuelve. El zip sale como bytes, sin extraer ni ejecutar nada (ADR-0006, RN-01).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import quote

import httpx
import jwt

from app.ingesta.github import GitHubNoDisponible, RepoInvalido

registro = logging.getLogger(__name__)

# En INFO, httpx escribe cada dirección que pide, y la descarga del zip de un repositorio privado
# redirige a codeload.github.com con un token temporal en la dirección (ADR-0010). httpcore escribe
# en DEBUG. Los dos quedan en WARNING para todo el proceso.
for _nombre in ("httpx", "httpcore"):
    logging.getLogger(_nombre).setLevel(logging.WARNING)

API = "https://api.github.com"
WEB = "https://github.com"
TIMEOUT = 15.0
VIGENCIA_ESTADO_S = 10 * 60
TOLERANCIA_RELOJ_S = 60
POR_PAGINA = 100
MAX_PAGINAS = 10
LARGO_MINIMO_SECRETO = 32
VARIABLES = (
    "GITHUB_APP_ID",
    "GITHUB_APP_SLUG",
    "GITHUB_APP_CLIENT_ID",
    "GITHUB_APP_CLIENT_SECRET",
    "GITHUB_APP_PRIVATE_KEY",
    "GITHUB_ESTADO_SECRETO",
)
REPO_RE = re.compile(r"^([A-Za-z0-9_.-]{1,100})/([A-Za-z0-9_.-]{1,100})$")
CODIGO_ERROR_RE = re.compile(r"^[a-z_]{1,64}$")


class GithubNoConfigurado(Exception):
    """Falta una variable de la app o no sirve -> 503."""


class EstadoInvalido(Exception):
    """El `state` no lo firmó esta API, se alteró, caducó o es de otro usuario -> 400."""


class CodigoRechazado(Exception):
    """GitHub no aceptó el `code` del regreso -> 400."""


class InstalacionAjena(Exception):
    """El installation_id no está entre las instalaciones del usuario de GitHub -> 403."""


class InstalacionRevocada(Exception):
    """La app se desinstaló o la instalación ya no existe -> 401 y se borra la conexión."""


class RepoNoAutorizado(Exception):
    """El repositorio no está entre los que el usuario eligió -> 404 (no se dice si existe)."""


# --- Configuración -------------------------------------------------------------------------------


@dataclass(frozen=True)
class ConfigGithubApp:
    """Las seis variables de ADR-0010. Los secretos no salen en repr()."""

    app_id: str
    slug: str
    client_id: str
    client_secret: str = field(repr=False)
    llave_privada: str = field(repr=False)
    secreto_estado: str = field(repr=False)


def config_desde_entorno() -> ConfigGithubApp | None:
    """La configuración de la app, o None si falta alguna variable o el secreto es corto."""
    valores = {nombre: (os.environ.get(nombre) or "").strip() for nombre in VARIABLES}
    if not all(valores.values()):
        return None
    if len(valores["GITHUB_ESTADO_SECRETO"]) < LARGO_MINIMO_SECRETO:
        return None
    llave = valores["GITHUB_APP_PRIVATE_KEY"]
    if "\n" not in llave and "\\n" in llave:
        # El .pem pegado en una sola línea, con los saltos escritos como \n.
        llave = llave.replace("\\n", "\n")
    return ConfigGithubApp(
        app_id=valores["GITHUB_APP_ID"],
        slug=valores["GITHUB_APP_SLUG"],
        client_id=valores["GITHUB_APP_CLIENT_ID"],
        client_secret=valores["GITHUB_APP_CLIENT_SECRET"],
        llave_privada=llave,
        secreto_estado=valores["GITHUB_ESTADO_SECRETO"],
    )


def motivo_sin_config() -> str:
    """Qué falta para configurar la app, solo con nombres de variables (nunca valores)."""
    faltan = [nombre for nombre in VARIABLES if not (os.environ.get(nombre) or "").strip()]
    if faltan:
        return "faltan " + ", ".join(faltan)
    return f"GITHUB_ESTADO_SECRETO tiene menos de {LARGO_MINIMO_SECRETO} caracteres"


# --- state firmado y firma de la conexión ------------------------------------------------------


def _b64(datos: bytes) -> str:
    return base64.urlsafe_b64encode(datos).rstrip(b"=").decode("ascii")


def _de_b64(texto: str) -> bytes:
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def _mac(secreto: str, proposito: str, mensaje: str) -> bytes:
    """HMAC-SHA256 con el propósito por delante: una firma de `state` no sirve como de conexión."""
    return hmac.new(secreto.encode(), f"{proposito}\n{mensaje}".encode(), hashlib.sha256).digest()


def firmar_estado(secreto: str, usuario_id: str, ahora: float) -> str:
    """`state` de la dirección de instalación: liga el recorrido al usuario y caduca en 10 min."""
    carga = json.dumps(
        {"u": usuario_id, "t": int(ahora), "n": secrets.token_urlsafe(9)}, separators=(",", ":")
    )
    cuerpo = _b64(carga.encode())
    return f"{cuerpo}.{_b64(_mac(secreto, 'estado', cuerpo))}"


def comprobar_estado(secreto: str, estado: str, usuario_id: str, ahora: float) -> None:
    """Levanta EstadoInvalido si el `state` no es de esta API, se alteró, caducó o es de otro."""
    cuerpo, punto, firma = estado.partition(".")
    if not cuerpo or not punto or not firma:
        raise EstadoInvalido("forma")
    # La firma se compara antes de leer nada de la carga, y en tiempo constante.
    esperada = _b64(_mac(secreto, "estado", cuerpo))
    if not hmac.compare_digest(firma.encode(), esperada.encode()):
        raise EstadoInvalido("firma")
    try:
        carga = json.loads(_de_b64(cuerpo))
    except ValueError as error:
        raise EstadoInvalido("carga") from error
    emitido = carga.get("t") if isinstance(carga, dict) else None
    if not isinstance(emitido, int) or isinstance(emitido, bool):
        raise EstadoInvalido("carga")
    if carga.get("u") != usuario_id:
        raise EstadoInvalido("usuario")
    if ahora - emitido > VIGENCIA_ESTADO_S or emitido - ahora > TOLERANCIA_RELOJ_S:
        raise EstadoInvalido("caducado")


def firmar_conexion(secreto: str, owner_id: str, installation_id: int, github_login: str) -> str:
    """Firma de la fila de github_conexiones (hex). Solo quien tiene el secreto la escribe válida.

    La API escribe la fila con el token del usuario, así que el usuario también puede escribirla
    directo en la Data API; sin esta firma podría poner el installation_id de otra persona.
    """
    mensaje = f"{owner_id}\n{installation_id}\n{github_login}"
    return _mac(secreto, "conexion", mensaje).hex()


def conexion_firmada(secreto: str, owner_id: str, fila: dict) -> int | None:
    """El installation_id de la fila si la firmó esta API para ese dueño; si no, None."""
    try:
        installation_id = int(fila["installation_id"])
        github_login = str(fila["github_login"])
        firma = str(fila["firma"])
    except (KeyError, TypeError, ValueError):
        return None
    if installation_id <= 0:
        return None
    esperada = firmar_conexion(secreto, owner_id, installation_id, github_login)
    if not hmac.compare_digest(firma.encode(), esperada.encode()):
        return None
    return installation_id


def repo_valido(repo: str) -> bool:
    """`dueño/repositorio` con los caracteres que GitHub permite (sin `.` ni `..` sueltos)."""
    m = REPO_RE.match(repo)
    return bool(m) and not {m.group(1), m.group(2)} & {".", ".."}


def url_instalacion(slug: str, estado: str) -> str:
    return f"{WEB}/apps/{quote(slug, safe='')}/installations/new?state={quote(estado, safe='')}"


# --- Cliente HTTP de GitHub ----------------------------------------------------------------------


def _no_disponible(r: httpx.Response) -> GitHubNoDisponible:
    if r.status_code in (403, 429):
        return GitHubNoDisponible("GitHub limitó las consultas. Intenta de nuevo más tarde.")
    return GitHubNoDisponible("GitHub no pudo atender la solicitud.")


def _json(r: httpx.Response) -> dict:
    try:
        cuerpo = r.json()
    except ValueError as error:
        raise GitHubNoDisponible("GitHub no pudo atender la solicitud.") from error
    if not isinstance(cuerpo, dict):
        raise GitHubNoDisponible("GitHub no pudo atender la solicitud.")
    return cuerpo


class ClienteGithubApp:
    """Habla con GitHub como la app. Las pruebas inyectan el transporte (httpx.MockTransport)."""

    def __init__(
        self,
        config: ConfigGithubApp,
        transporte: httpx.BaseTransport | None = None,
        reloj: Callable[[], float] = time.time,
        timeout: float = TIMEOUT,
    ):
        self.config = config
        self._transporte = transporte
        self._reloj = reloj
        self._timeout = timeout

    def _cliente(self, *, redirecciones: bool = False) -> httpx.Client:
        return httpx.Client(
            transport=self._transporte,
            timeout=self._timeout,
            follow_redirects=redirecciones,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "sentinels",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )

    def _pedir(self, metodo: str, url: str, **kwargs) -> httpx.Response:
        try:
            with self._cliente() as cliente:
                return cliente.request(metodo, url, **kwargs)
        except httpx.TimeoutException as error:
            raise GitHubNoDisponible("GitHub no respondió en 15 segundos.") from error
        except httpx.HTTPError as error:
            raise GitHubNoDisponible("No se pudo conectar con GitHub.") from error

    def _jwt(self) -> str:
        """JWT RS256 de la app: dura 10 minutos y empieza 60 s antes por si el reloj difiere."""
        ahora = int(self._reloj())
        try:
            return jwt.encode(
                {"iat": ahora - 60, "exp": ahora + 9 * 60, "iss": self.config.app_id},
                self.config.llave_privada,
                algorithm="RS256",
            )
        except (ValueError, TypeError, AttributeError, jwt.PyJWTError) as error:
            # PyJWT 2.15: InvalidKeyError con basura o una llave EC; AttributeError con una pública.
            registro.error(
                "GITHUB_APP_PRIVATE_KEY no es una llave RSA privada válida (%s)",
                type(error).__name__,
            )
            raise GithubNoConfigurado("llave privada") from error

    def _paginas(
        self, ruta: str, llave: str, token: str, al_rechazo: type[Exception]
    ) -> list[dict]:
        """Junta las páginas de una lista de GitHub (hasta MAX_PAGINAS de POR_PAGINA)."""
        elementos: list[dict] = []
        for pagina in range(1, MAX_PAGINAS + 1):
            r = self._pedir(
                "GET",
                f"{API}{ruta}",
                headers={"Authorization": f"Bearer {token}"},
                params={"per_page": POR_PAGINA, "page": pagina},
            )
            if r.status_code in (401, 404):
                raise al_rechazo(ruta)
            if r.status_code != 200:
                registro.warning("GitHub %s respondió %s", ruta, r.status_code)
                raise _no_disponible(r)
            cuerpo = _json(r)
            lote = cuerpo.get(llave)
            if not isinstance(lote, list):
                raise GitHubNoDisponible("GitHub no pudo atender la solicitud.")
            elementos.extend(e for e in lote if isinstance(e, dict))
            total = cuerpo.get("total_count")
            if len(lote) < POR_PAGINA or (isinstance(total, int) and len(elementos) >= total):
                break
        return elementos

    # --- POST /github/conexion -------------------------------------------------------------------

    def verificar_instalacion(self, code: str, installation_id: int) -> str:
        """Cambia el `code`, comprueba que la instalación es del usuario y devuelve su login.

        GET /user/installations solo lista las instalaciones de esta app a las que el usuario tiene
        acceso: así nadie reclama la instalación de otro con un id inventado. El token de usuario
        no sale de esta función.
        """
        r = self._pedir(
            "POST",
            f"{WEB}/login/oauth/access_token",
            data={
                "client_id": self.config.client_id,
                "client_secret": self.config.client_secret,
                "code": code,
            },
            headers={"Accept": "application/json"},
        )
        if r.status_code != 200:
            registro.warning("GitHub cambiar el code respondió %s", r.status_code)
            raise _no_disponible(r)
        cuerpo = _json(r)
        token = cuerpo.get("access_token")
        if not isinstance(token, str) or not token:
            error = cuerpo.get("error")
            if error == "incorrect_client_credentials":
                registro.error("GitHub rechazó GITHUB_APP_CLIENT_ID o GITHUB_APP_CLIENT_SECRET")
                raise GithubNoConfigurado("credenciales del cliente")
            codigo = error if isinstance(error, str) and CODIGO_ERROR_RE.match(error) else "?"
            registro.info("GitHub no aceptó el code (%s)", codigo)
            raise CodigoRechazado(codigo)

        instalaciones = self._paginas(
            "/user/installations", "installations", token, CodigoRechazado
        )
        if not any(i.get("id") == installation_id for i in instalaciones):
            raise InstalacionAjena(str(installation_id))

        r = self._pedir("GET", f"{API}/user", headers={"Authorization": f"Bearer {token}"})
        if r.status_code != 200:
            registro.warning("GitHub /user respondió %s", r.status_code)
            raise _no_disponible(r)
        login = _json(r).get("login")
        if not isinstance(login, str) or not login:
            raise GitHubNoDisponible("GitHub no pudo atender la solicitud.")
        return login

    # --- GET /github/repos y POST /proyectos/{id}/github con {repo} ---------------------------

    def _token_instalacion(self, installation_id: int) -> str:
        r = self._pedir(
            "POST",
            f"{API}/app/installations/{installation_id}/access_tokens",
            headers={"Authorization": f"Bearer {self._jwt()}"},
        )
        if r.status_code in (401, 404):
            if r.status_code == 401:
                # 404 es la instalación borrada; un 401 con todas las conexiones apunta a la llave
                # o a GITHUB_APP_ID. Las dos se tratan como revocadas (S020-P1).
                registro.error("GitHub rechazó el JWT de la app (401) al pedir el token")
            raise InstalacionRevocada(str(installation_id))
        if r.status_code != 201:
            registro.warning("GitHub token de instalación respondió %s", r.status_code)
            raise _no_disponible(r)
        token = _json(r).get("token")
        if not isinstance(token, str) or not token:
            raise GitHubNoDisponible("GitHub no pudo atender la solicitud.")
        return token

    def _repos(self, token: str) -> list[dict]:
        repos = self._paginas(
            "/installation/repositories", "repositories", token, InstalacionRevocada
        )
        return [r for r in repos if isinstance(r.get("full_name"), str)]

    def listar_repos(self, installation_id: int) -> list[dict]:
        """[{nombre, privado, actualizado}] de los repositorios que el usuario eligió."""
        token = self._token_instalacion(installation_id)
        lista = [
            {
                "nombre": r["full_name"],
                "privado": bool(r.get("private")),
                "actualizado": str(r.get("updated_at") or ""),
            }
            for r in self._repos(token)
        ]
        return sorted(lista, key=lambda r: r["nombre"].casefold())

    def descargar_repo(self, installation_id: int, repo: str) -> bytes:
        """Zip del repositorio si está entre los elegidos para la instalación.

        Un token de instalación también puede leer cualquier repositorio público, así que la
        pertenencia se comprueba contra la lista de la instalación y no con GET /repos/{repo}.
        """
        token = self._token_instalacion(installation_id)
        elegido = next(
            (r for r in self._repos(token) if r["full_name"].casefold() == repo.casefold()), None
        )
        if elegido is None:
            raise RepoNoAutorizado(repo)
        return self._zip(token, elegido["full_name"])

    def _zip(self, token: str, nombre: str) -> bytes:
        """Mismo límite de bytes que la carga por URL (ADR-0006); se corta al pasarlo."""
        limite = int(os.getenv("SENTINELS_MAX_ZIP_SIZE_BYTES") or 5 * 1024 * 1024)
        dueno, _, repo = nombre.partition("/")
        url = f"{API}/repos/{quote(dueno, safe='')}/{quote(repo, safe='')}/zipball"
        buf = bytearray()
        try:
            # GitHub redirige a codeload.github.com; httpx no reenvía Authorization a otro host.
            with self._cliente(redirecciones=True) as cliente, cliente.stream(
                "GET", url, headers={"Authorization": f"Bearer {token}"}
            ) as z:
                if z.status_code == 401:
                    raise InstalacionRevocada(nombre)
                if z.status_code == 404:
                    raise RepoNoAutorizado(nombre)
                if z.status_code != 200:
                    registro.warning("GitHub zip respondió %s", z.status_code)
                    raise _no_disponible(z)
                for chunk in z.iter_bytes():
                    buf.extend(chunk)
                    if len(buf) > limite:
                        raise RepoInvalido(f"El repositorio supera el límite de {limite} bytes.")
        except httpx.TimeoutException as error:
            raise GitHubNoDisponible("GitHub no respondió en 15 segundos.") from error
        except httpx.HTTPError as error:
            raise GitHubNoDisponible("No se pudo conectar con GitHub.") from error
        return bytes(buf)
