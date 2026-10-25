"""GitHub simulado para las pruebas de SP5-A10 (httpx.MockTransport, sin red).

Imita lo que la API usa de GitHub (ADR-0010): cambiar el `code`, /user/installations, /user, el
token de instalación (verifica el JWT RS256 con la llave pública de la app), la lista
/installation/repositories y el zip, con su redirección a codeload.github.com. Como GitHub, entrega
a cualquier token de instalación el zip de un repositorio público aunque nadie lo haya elegido: así
se prueba que el filtro de «solo lo autorizado» es la API y no GitHub.

Cada token es un texto distinto y reconocible, para buscarlo después en respuestas, filas y logs.
"""

import io
import re
import zipfile
from urllib.parse import parse_qsl

import httpx
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

AHORA = 1_792_843_200.0  # 2026-10-24T12:00:00Z

APP_ID = "424242"
SLUG = "sentinels-escom-pruebas"
CLIENT_ID = "Iv23liClienteSimulado01"
CLIENT_SECRET = "SECRETO-DE-CLIENTE-SIMULADO-7f3a9c"
SECRETO_ESTADO = "SECRETO-DEL-STATE-SIMULADO-0123456789abcdef"

INST_ANA = 111
INST_BETO = 222
CODE_ANA = "code-de-ana"
CODE_BETO = "code-de-beto"
TOKEN_USUARIO_ANA = "ghu_TOKENDEUSUARIOANASIMULADO01"
TOKEN_USUARIO_BETO = "ghu_TOKENDEUSUARIOBETOSIMULADO2"
TOKEN_REFRESCO = "ghr_TOKENDEREFRESCOSIMULADO0003"
TOKEN_CODELOAD = "TOKENTEMPORALDECODELOADSIMULADO4"

PRIVADO_ANA = "equipo-sentinels/sentinels-privado-prueba"
PUBLICO_ANA = "equipo-sentinels/demo-publico"
PRIVADO_BETO = "beto-gh/tarea-privada"
PUBLICO_AJENO = "octocat/hello-world"  # público en GitHub; nadie lo eligió para la app

CODIGO_PRIVADO = "def saludar():\n    return 'hola'\n"

_LLAVE: rsa.RSAPrivateKey | None = None


def llave_rsa() -> rsa.RSAPrivateKey:
    """Llave de la app simulada (una por corrida; generarla tarda ~0.1 s)."""
    global _LLAVE
    if _LLAVE is None:
        _LLAVE = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return _LLAVE


def llave_pem() -> str:
    """Como el .pem que entrega GitHub: «BEGIN RSA PRIVATE KEY»."""
    return (
        llave_rsa()
        .private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption(),
        )
        .decode()
    )


def entorno() -> dict[str, str]:
    return {
        "GITHUB_APP_ID": APP_ID,
        "GITHUB_APP_SLUG": SLUG,
        "GITHUB_APP_CLIENT_ID": CLIENT_ID,
        "GITHUB_APP_CLIENT_SECRET": CLIENT_SECRET,
        "GITHUB_APP_PRIVATE_KEY": llave_pem(),
        "GITHUB_ESTADO_SECRETO": SECRETO_ESTADO,
    }


def token_instalacion(installation_id: int) -> str:
    return f"ghs_TOKENDEINSTALACION{installation_id}SIMULADO"


def zip_de(archivos: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for ruta, contenido in archivos.items():
            zf.writestr(ruta, contenido)
    return buffer.getvalue()


def repo(nombre: str, privado: bool, actualizado: str) -> dict:
    return {
        "full_name": nombre,
        "name": nombre.split("/")[1],
        "owner": {"login": nombre.split("/")[0]},
        "private": privado,
        "updated_at": actualizado,
        "default_branch": "main",
    }


class GithubFalso:
    def __init__(self):
        self.ahora = AHORA
        self.llave_publica = llave_rsa().public_key()
        self.codes = {CODE_ANA: TOKEN_USUARIO_ANA, CODE_BETO: TOKEN_USUARIO_BETO}
        self.usuarios = {
            TOKEN_USUARIO_ANA: {"login": "ana-gh", "instalaciones": [INST_ANA]},
            TOKEN_USUARIO_BETO: {"login": "beto-gh", "instalaciones": [INST_BETO]},
        }
        self.repos = {
            INST_ANA: [
                repo(PRIVADO_ANA, True, "2026-10-23T18:00:00Z"),
                repo(PUBLICO_ANA, False, "2026-10-20T10:00:00Z"),
            ],
            INST_BETO: [repo(PRIVADO_BETO, True, "2026-10-22T09:00:00Z")],
        }
        self.publicos = {PUBLICO_ANA, PUBLICO_AJENO}
        self.zips = {
            PRIVADO_ANA: zip_de({"equipo-sentinels-sentinels-privado-prueba-1a2b3c4/main.py":
                                 CODIGO_PRIVADO}),
            PUBLICO_ANA: zip_de({"equipo-sentinels-demo-publico-5d6e7f8/demo.py": "x = 1\n"}),
            PRIVADO_BETO: zip_de({"beto-gh-tarea-privada-9a8b7c6/tarea.py": "y = 2\n"}),
            PUBLICO_AJENO: zip_de({"octocat-hello-world-0f0f0f0/hola.py": "print('hola')\n"}),
        }
        self.revocadas: set[int] = set()
        self.caido = False
        self.limitado = False
        self.peticiones: list[httpx.Request] = []
        self.jwts: list[str] = []

    # --- Consultas para las pruebas ------------------------------------------------------------

    def pedidas(self, host: str, ruta: str = "") -> list[httpx.Request]:
        return [p for p in self.peticiones if p.url.host == host and p.url.path.startswith(ruta)]

    # --- El transporte -------------------------------------------------------------------------

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.peticiones.append(request)
        if self.caido:
            raise httpx.ConnectError("GitHub no responde (simulado)", request=request)
        host, ruta, metodo = request.url.host, request.url.path, request.method
        if host == "github.com" and metodo == "POST" and ruta == "/login/oauth/access_token":
            return self._cambiar_code(request)
        if host == "codeload.github.com" and metodo == "GET":
            return self._codeload(request)
        if host != "api.github.com":
            return httpx.Response(404, json={"message": "Not Found"})
        if self.limitado:
            return httpx.Response(403, json={"message": "API rate limit exceeded"})
        token = request.headers.get("Authorization", "").removeprefix("Bearer ")
        if metodo == "GET" and ruta == "/user/installations":
            return self._instalaciones(request, token)
        if metodo == "GET" and ruta == "/user":
            usuario = self.usuarios.get(token)
            if usuario is None:
                return httpx.Response(401, json={"message": "Bad credentials"})
            return httpx.Response(200, json={"login": usuario["login"], "id": 1})
        m = re.fullmatch(r"/app/installations/(\d+)/access_tokens", ruta)
        if metodo == "POST" and m:
            return self._token_instalacion(int(m.group(1)), token)
        if metodo == "GET" and ruta == "/installation/repositories":
            return self._repos_instalacion(request, token)
        m = re.fullmatch(r"/repos/([^/]+)/([^/]+)/zipball", ruta)
        if metodo == "GET" and m:
            return self._zipball(f"{m.group(1)}/{m.group(2)}", token)
        return httpx.Response(404, json={"message": "Not Found"})

    @staticmethod
    def _pagina(request: httpx.Request, elementos: list) -> list:
        por_pagina = int(request.url.params.get("per_page", 30))
        pagina = int(request.url.params.get("page", 1))
        return elementos[(pagina - 1) * por_pagina : pagina * por_pagina]

    def _cambiar_code(self, request: httpx.Request) -> httpx.Response:
        form = dict(parse_qsl(request.content.decode()))
        if form.get("client_id") != CLIENT_ID or form.get("client_secret") != CLIENT_SECRET:
            return httpx.Response(200, json={"error": "incorrect_client_credentials"})
        token = self.codes.get(form.get("code", ""))
        if token is None:
            return httpx.Response(200, json={
                "error": "bad_verification_code",
                "error_description": "The code passed is incorrect or expired.",
            })
        return httpx.Response(200, json={
            "access_token": token, "expires_in": 28800, "refresh_token": TOKEN_REFRESCO,
            "refresh_token_expires_in": 15724800, "token_type": "bearer", "scope": "",
        })

    def _instalaciones(self, request: httpx.Request, token: str) -> httpx.Response:
        usuario = self.usuarios.get(token)
        if usuario is None:
            return httpx.Response(401, json={"message": "Bad credentials"})
        ids = usuario["instalaciones"]
        return httpx.Response(200, json={
            "total_count": len(ids),
            "installations": [
                {"id": i, "app_id": int(APP_ID), "account": {"login": usuario["login"]}}
                for i in self._pagina(request, ids)
            ],
        })

    def _token_instalacion(self, installation_id: int, token: str) -> httpx.Response:
        try:
            datos = jwt.decode(
                token,
                self.llave_publica,
                algorithms=["RS256"],
                options={"verify_exp": False, "verify_iat": False,
                         "require": ["iat", "exp", "iss"]},
            )
        except jwt.PyJWTError:
            return httpx.Response(401, json={"message": "A JSON web token could not be decoded"})
        vigente = datos["iat"] <= self.ahora < datos["exp"] and datos["exp"] - datos["iat"] <= 600
        if datos["iss"] != APP_ID or not vigente:
            return httpx.Response(401, json={"message": "'Issuer' or 'Expiration time' invalid"})
        self.jwts.append(token)
        if installation_id in self.revocadas or installation_id not in self.repos:
            return httpx.Response(404, json={"message": "Not Found"})
        return httpx.Response(201, json={
            "token": token_instalacion(installation_id),
            "expires_at": "2026-10-24T13:00:00Z",
            "permissions": {"contents": "read", "metadata": "read"},
            "repository_selection": "selected",
        })

    def _instalacion_de(self, token: str) -> int | None:
        for installation_id in self.repos:
            if token == token_instalacion(installation_id):
                return None if installation_id in self.revocadas else installation_id
        return None

    def _repos_instalacion(self, request: httpx.Request, token: str) -> httpx.Response:
        installation_id = self._instalacion_de(token)
        if installation_id is None:
            return httpx.Response(401, json={"message": "Bad credentials"})
        repos = self.repos[installation_id]
        return httpx.Response(200, json={
            "total_count": len(repos),
            "repository_selection": "selected",
            "repositories": self._pagina(request, repos),
        })

    def _zipball(self, nombre: str, token: str) -> httpx.Response:
        installation_id = self._instalacion_de(token)
        if installation_id is None:
            return httpx.Response(401, json={"message": "Bad credentials"})
        elegidos = {r["full_name"] for r in self.repos[installation_id]}
        if nombre not in elegidos and nombre not in self.publicos:
            return httpx.Response(404, json={"message": "Not Found"})
        destino = (
            f"https://codeload.github.com/{nombre}/legacy.zip/refs/heads/main"
            f"?token={TOKEN_CODELOAD}"
        )
        return httpx.Response(302, headers={"Location": destino})

    def _codeload(self, request: httpx.Request) -> httpx.Response:
        partes = request.url.path.strip("/").split("/")
        nombre = "/".join(partes[:2])
        if request.url.params.get("token") != TOKEN_CODELOAD or nombre not in self.zips:
            return httpx.Response(404)
        return httpx.Response(200, content=self.zips[nombre])


def secretos(gh: GithubFalso) -> dict[str, str]:
    """Cada valor que jamás debe salir de la API: tokens, secretos, JWT y la llave privada."""
    valores = {
        "token de usuario de Ana": TOKEN_USUARIO_ANA,
        "token de usuario de Beto": TOKEN_USUARIO_BETO,
        "token de refresco": TOKEN_REFRESCO,
        "client secret": CLIENT_SECRET,
        "secreto del state": SECRETO_ESTADO,
        "token de codeload": TOKEN_CODELOAD,
        "token de instalación de Ana": token_instalacion(INST_ANA),
        "token de instalación de Beto": token_instalacion(INST_BETO),
    }
    for i, valor in enumerate(gh.jwts):
        valores[f"JWT {i}"] = valor
        valores[f"firma del JWT {i}"] = valor.rsplit(".", 1)[1]
    # Las líneas completas del .pem (64 caracteres); la última, corta, podría aparecer por azar.
    cuerpo_pem = [linea for linea in llave_pem().splitlines()
                  if not linea.startswith("-----") and len(linea) >= 32]
    for i, linea in enumerate(cuerpo_pem):
        valores[f"llave privada, línea {i}"] = linea
    return valores
