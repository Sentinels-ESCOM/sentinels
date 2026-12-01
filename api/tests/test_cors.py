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


# --- S042-P2 (H2): un 500 también lleva CORS; si no, la web lo muestra como «sin conexión» ---

ORIGEN_WEB = "https://sentinels-web-phi.vercel.app"


def test_un_500_no_previsto_lleva_cors_y_el_json_de_error():
    """Una excepción que nadie esperaba responde 500 con la cabecera de CORS y {codigo, mensaje}."""
    from app.auth import sesion_actual

    def sesion_que_truena():
        raise KeyError("campo_que_no_existe")

    app.dependency_overrides[sesion_actual] = sesion_que_truena
    try:
        r = TestClient(app, raise_server_exceptions=False).get(
            "/proyectos", headers={"Origin": ORIGEN_WEB}
        )
    finally:
        app.dependency_overrides.pop(sesion_actual, None)
    assert r.status_code == 500
    assert r.headers.get("access-control-allow-origin") == ORIGEN_WEB
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "Algo falló de nuestro lado; intenta de nuevo más tarde.",
    }


def test_el_500_de_la_guarda_de_esquemas_lleva_cors(monkeypatch):
    """El rechazo de la guarda de esquemas (respuesta 200 que no cumple su esquema) también."""
    import app.guarda_esquemas as guarda

    def validador_que_rechaza(datos):
        raise ValueError("no cumple el esquema")

    monkeypatch.setattr(
        guarda,
        "resolver_validador_por_ruta",
        lambda path, metodo="POST": validador_que_rechaza if path == "/health" else None,
    )
    r = TestClient(app, raise_server_exceptions=False).get(
        "/health", headers={"Origin": ORIGEN_WEB}
    )
    assert r.status_code == 500
    assert r.headers.get("access-control-allow-origin") == ORIGEN_WEB
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "La respuesta de la IA no cumplió el formato esperado.",
    }


def test_el_401_sigue_llevando_cors():
    from app.auth import sesion_actual
    from app.errores import error_http

    def sin_sesion():
        raise error_http(401, "sin_sesion", "Inicia sesión para continuar.")

    app.dependency_overrides[sesion_actual] = sin_sesion
    try:
        r = cliente.get("/proyectos", headers={"Origin": ORIGEN_WEB})
    finally:
        app.dependency_overrides.pop(sesion_actual, None)
    assert r.status_code == 401
    assert r.headers.get("access-control-allow-origin") == ORIGEN_WEB
    assert r.json() == {"codigo": "sin_sesion", "mensaje": "Inicia sesión para continuar."}


def test_un_500_a_otro_origen_no_lleva_cors():
    """CORS por fuera no abre la API: un origen que no está en la lista sigue sin cabecera."""
    from app.auth import sesion_actual

    def sesion_que_truena():
        raise KeyError("campo_que_no_existe")

    app.dependency_overrides[sesion_actual] = sesion_que_truena
    try:
        r = TestClient(app, raise_server_exceptions=False).get(
            "/proyectos", headers={"Origin": "https://sitio-malicioso.example"}
        )
    finally:
        app.dependency_overrides.pop(sesion_actual, None)
    assert r.status_code == 500
    assert "access-control-allow-origin" not in r.headers
