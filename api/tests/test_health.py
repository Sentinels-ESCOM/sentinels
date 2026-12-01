from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_responde_200():
    assert client.get("/health").status_code == 200


def test_health_cuerpo(monkeypatch):
    """S033-P3: además de status y versión, el estado del servicio para el inicio y el pie."""
    for variable in ("LLM_PROVEEDOR", "LLM_PROVIDER", "LLM_MODELO", "LLM_MODEL", "SANDBOX_ENABLED"):
        monkeypatch.delenv(variable, raising=False)

    assert client.get("/health").json() == {
        "status": "ok",
        "version": "0.2.0",
        "motor": "0.1.0",
        "ia": {"proveedor": "simulado", "modelo": "determinista-v1"},
        "entorno_aislado": False,
    }


def test_health_con_gemini_y_entorno_aislado_encendido(monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    monkeypatch.setenv("LLM_MODELO", "gemini-3.5-flash-lite")
    monkeypatch.setenv("SANDBOX_ENABLED", "true")

    datos = client.get("/health").json()

    assert datos["ia"] == {"proveedor": "gemini", "modelo": "gemini-3.5-flash-lite"}
    assert datos["entorno_aislado"] is True


def test_health_con_claude_y_un_modelo_de_gemini_usa_el_de_claude(monkeypatch):
    # Misma regla que factory.provider_from_environment: un LLM_MODELO que no es de Claude se ignora.
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("LLM_MODELO", "gemini-3.5-flash-lite")

    assert client.get("/health").json()["ia"] == {"proveedor": "claude", "modelo": "claude-haiku-5-5"}


def test_health_no_trae_secretos_ni_toca_supabase(monkeypatch):
    llave = "AQ.llave-sembrada-que-no-debe-salir"
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    monkeypatch.setenv("LLM_API_KEY", llave)
    monkeypatch.setenv("SANDBOX_ENABLED", "yes")  # cualquier cosa distinta de "true" = apagado

    def prohibido(*args, **kwargs):
        raise AssertionError("/health no debe tocar Supabase")

    monkeypatch.setattr("app.supabase.ClienteSupabase._peticion", prohibido)
    r = client.get("/health")

    assert r.status_code == 200
    assert llave not in r.text
    assert r.json()["entorno_aislado"] is False
