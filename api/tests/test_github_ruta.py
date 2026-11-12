import io
import zipfile

from app.ingesta.github import GitHubNoDisponible, RepoInvalido
from tests.conftest import con_token, crear_proyecto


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
    pid = crear_proyecto(cliente)
    r = cliente.post(f"/proyectos/{pid}/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 200
    assert r.json()["archivos"][0]["analizable"] is True
    assert falso.archivos[pid][0]["contenido"] == "print('hola')\n"
    assert falso.archivos[pid][0]["owner_id"] == "ana-id"


def test_url_invalida_422(cliente, monkeypatch):
    _parchar(monkeypatch, error=RepoInvalido("La URL debe tener la forma ..."))
    pid = crear_proyecto(cliente)
    r = cliente.post(f"/proyectos/{pid}/github", json={"url": "x"}, headers=con_token("token-ana"))
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert "La URL debe tener la forma" in r.json()["mensaje"]


def test_github_caido_503(cliente, monkeypatch):
    _parchar(monkeypatch, error=GitHubNoDisponible("GitHub no respondió en 15 segundos."))
    pid = crear_proyecto(cliente)
    r = cliente.post(f"/proyectos/{pid}/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 503


def test_zip_peligroso_422_y_no_guarda(cliente, falso, monkeypatch):
    _parchar(monkeypatch, valor=_zip(nombre="../evil.py"))
    pid = crear_proyecto(cliente)
    r = cliente.post(f"/proyectos/{pid}/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 422
    assert pid not in falso.archivos


def test_sin_token_401(cliente):
    r = cliente.post("/proyectos/p1/github", json=URL)
    assert r.status_code == 401


def test_supabase_caido_503(cliente, falso, monkeypatch):
    _parchar(monkeypatch, valor=_zip())
    falso.usuarios["token-ana"]  # el usuario existe; cae al guardar
    pid = crear_proyecto(cliente)
    falso.reemplazar_archivos = lambda *a, **k: (_ for _ in ()).throw(
        __import__("app.supabase", fromlist=["ErrorSupabase"]).ErrorSupabase("caído")
    )
    r = cliente.post(f"/proyectos/{pid}/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 503

def test_otra_cuenta_no_carga_en_proyecto_ajeno_404(cliente, falso, monkeypatch):
    # Ana crea su proyecto y carga main.py
    _parchar(monkeypatch, valor=_zip())
    pid = crear_proyecto(cliente, token="token-ana")
    r = cliente.post(f"/proyectos/{pid}/github", json=URL, headers=con_token("token-ana"))
    assert r.status_code == 200
    antes = [dict(f) for f in falso.archivos[pid]]

    # Beto intenta cargar otro repo en el proyecto de Ana
    _parchar(monkeypatch, valor=_zip(nombre="o-r-abc/otro.py", texto="print('beto')\n"))
    r = cliente.post(f"/proyectos/{pid}/github", json=URL, headers=con_token("token-beto"))

    assert r.status_code == 404
    assert falso.archivos[pid] == antes  # 0 archivos nuevos, nada reemplazado
