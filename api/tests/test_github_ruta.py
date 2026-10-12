import io
import zipfile

from app.ingesta.github import GitHubNoDisponible, RepoInvalido
from tests.conftest import con_token


def _zip(nombre="o-r-abc/main.py", texto="print('hola')\n") -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr(nombre, texto)
    return b.getvalue()


def _parchar(monkeypatch, valor=None, error=None):
    def falso(url):
        if error:
            raise error
        return valor
    monkeypatch.setattr("app.rutas.github.descargar_zip_github", falso)


URL = {"url": "https://github.com/o/r"}


def test_github_ok_guarda_archivos(cliente, falso, monkeypatch):
    _parchar(monkeypatch, valor=_zip())
    r = cliente.post("/proyectos/p1/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 200
    assert r.json()["archivos"][0]["analizable"] is True
    assert falso.archivos[0]["contenido"] == "print('hola')\n"


def test_url_invalida_422(cliente, monkeypatch):
    _parchar(monkeypatch, error=RepoInvalido("La URL debe tener la forma ..."))
    r = cliente.post("/proyectos/p1/github", json={"url": "x"}, headers=con_token("token-ana"))
    assert r.status_code == 422
    assert "motivo" in r.json()["detail"]


def test_github_caido_503(cliente, monkeypatch):
    _parchar(monkeypatch, error=GitHubNoDisponible("GitHub no respondió en 15 segundos."))
    r = cliente.post("/proyectos/p1/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 503


def test_zip_peligroso_422_y_no_guarda(cliente, falso, monkeypatch):
    _parchar(monkeypatch, valor=_zip(nombre="../evil.py"))
    r = cliente.post("/proyectos/p1/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 422
    assert falso.archivos == []


def test_sin_token_401(cliente):
    r = cliente.post("/proyectos/p1/github", json=URL)
    assert r.status_code == 401


def test_supabase_caido_503(cliente, falso, monkeypatch):
    _parchar(monkeypatch, valor=_zip())
    falso.usuarios["token-ana"]  # el usuario existe; cae al guardar
    original = falso.usuario_de_token
    falso.guardar_archivos = lambda *a, **k: (_ for _ in ()).throw(
        __import__("app.supabase", fromlist=["ErrorSupabase"]).ErrorSupabase("caído")
    )
    r = cliente.post("/proyectos/p1/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 503