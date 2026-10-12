"""CORS: la web de Vercel y localhost:3000 pueden llamar a la API (SP3-A01)."""

import pytest
from fastapi.testclient import TestClient

from app.main import app, origenes_permitidos

cliente = TestClient(app)


def preflight(origen):
    return cliente.options(
        "/proyectos",
        headers={
            "Origin": origen,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )


@pytest.mark.parametrize(
    "origen", ["http://localhost:3000", "https://sentinels-web-phi.vercel.app"]
)
def test_origenes_de_la_web_estan_permitidos(origen):
    r = preflight(origen)
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == origen


def test_otro_origen_no_esta_permitido():
    r = preflight("https://sitio-malicioso.example")
    assert "access-control-allow-origin" not in r.headers


def test_se_pueden_cambiar_los_origenes_con_la_variable(monkeypatch):
    monkeypatch.setenv("CORS_ORIGENES", "https://uno.example, https://dos.example")
    assert origenes_permitidos() == ["https://uno.example", "https://dos.example"]
