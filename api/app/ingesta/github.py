from __future__ import annotations
import os
import re
from urllib.parse import quote
import httpx

API = "https://api.github.com"
TIMEOUT = 15.0
URL_RE = re.compile(r"^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$")


class RepoInvalido(Exception):
    """URL inválida, repo privado/inexistente o demasiado grande -> 422."""


class GitHubNoDisponible(Exception):
    """GitHub no responde o limita las consultas -> 503."""


def parsear_url(url: str) -> tuple[str, str]:
    m = URL_RE.match((url or "").strip())
    if not m or m.group(1) in {".", ".."} or m.group(2) in {".", ".."}:
        raise RepoInvalido("La URL debe tener la forma https://github.com/<dueño>/<repo>.")
    return m.group(1), m.group(2)


def descargar_zip_github(url: str, client: httpx.Client | None = None) -> bytes:
    dueno, repo = parsear_url(url)
    limite = int(os.getenv("SENTINELS_MAX_ZIP_SIZE_BYTES", 5 * 1024 * 1024))
    propio = client is None
    if propio:
        client = httpx.Client(
            timeout=TIMEOUT,
            follow_redirects=True,
            headers={"Accept": "application/vnd.github+json", "User-Agent": "sentinels"},
        )
    try:
        r = client.get(f"{API}/repos/{dueno}/{repo}")
        if r.status_code == 404:
            raise RepoInvalido("El repositorio no existe o no es público.")
        if r.status_code in (403, 429):
            raise GitHubNoDisponible("GitHub limitó las consultas. Intenta de nuevo más tarde.")
        if r.status_code != 200:
            raise GitHubNoDisponible("GitHub no pudo atender la solicitud.")
        info = r.json()
        if info.get("private"):
            raise RepoInvalido("El repositorio no existe o no es público.")
        rama = info["default_branch"]

        buf = bytearray()
        with client.stream("GET", f"{API}/repos/{dueno}/{repo}/zipball/{quote(rama, safe='/')}") as z:
            if z.status_code == 404:
                raise RepoInvalido("El repositorio no existe o no es público.")
            if z.status_code != 200:
                raise GitHubNoDisponible("GitHub no pudo entregar el código del repositorio.")
            for chunk in z.iter_bytes():
                buf.extend(chunk)
                if len(buf) > limite:
                    raise RepoInvalido(f"El repositorio supera el límite de {limite} bytes.")
        return bytes(buf)
    except httpx.TimeoutException:
        raise GitHubNoDisponible("GitHub no respondió en 15 segundos.")
    except httpx.HTTPError:
        raise GitHubNoDisponible("No se pudo conectar con GitHub.")
    finally:
        if propio:
            client.close()