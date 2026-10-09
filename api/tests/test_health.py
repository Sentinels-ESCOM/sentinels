from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_responde_200():
    assert client.get("/health").status_code == 200


def test_health_cuerpo():
    assert client.get("/health").json() == {"status": "ok", "version": "0.2.0"}
