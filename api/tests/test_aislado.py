import subprocess


def test_sandbox_apagado_responde_sin_docker(monkeypatch):
    from app.aislado import ejecutar_aislado

    monkeypatch.setenv("SANDBOX_ENABLED", "false")
    llamadas = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: llamadas.append(a))

    resultado = ejecutar_aislado("tests/corpus/aislado/caso.py", 5)

    assert resultado["estado"] == "entorno aislado apagado"
    assert llamadas == [], "con el entorno apagado no se debe llamar a Docker"
