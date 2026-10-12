import io, zipfile
import httpx
import pytest
from app.ingesta.github import descargar_zip_github, RepoInvalido, GitHubNoDisponible


def _zip_limpio() -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("o-r-abc/main.py", "print('hola')\n")
    return b.getvalue()


def _cliente(handler):
    return httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=True)


def test_repo_publico_ok():
    def h(req):
        if req.url.path == "/repos/o/r":
            return httpx.Response(200, json={"private": False, "default_branch": "main"})
        return httpx.Response(200, content=_zip_limpio())
    assert descargar_zip_github("https://github.com/o/r", _cliente(h)).startswith(b"PK")


@pytest.mark.parametrize("url", [
    "http://github.com/o/r", "https://gitlab.com/o/r", "https://github.com/o",
    "https://github.com/o/r/tree/main", "https://github.com/../r", "x",
])
def test_url_invalida(url):
    with pytest.raises(RepoInvalido):
        descargar_zip_github(url, _cliente(lambda r: httpx.Response(200)))


def test_repo_inexistente_o_privado():
    with pytest.raises(RepoInvalido):
        descargar_zip_github("https://github.com/o/r", _cliente(lambda r: httpx.Response(404)))


def test_github_no_responde():
    def h(req):
        raise httpx.ReadTimeout("timeout")
    with pytest.raises(GitHubNoDisponible):
        descargar_zip_github("https://github.com/o/r", _cliente(h))


def test_limite_de_tamano(monkeypatch):
    monkeypatch.setenv("SENTINELS_MAX_ZIP_SIZE_BYTES", "10")
    def h(req):
        if req.url.path == "/repos/o/r":
            return httpx.Response(200, json={"private": False, "default_branch": "main"})
        return httpx.Response(200, content=_zip_limpio())
    with pytest.raises(RepoInvalido):
        descargar_zip_github("https://github.com/o/r", _cliente(h))