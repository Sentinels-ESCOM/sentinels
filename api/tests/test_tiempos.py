import pytest
from app.tiempos import medir_tiempos


def test_sin_entorno_aislado_es_no_medido(monkeypatch):
    monkeypatch.setenv("SANDBOX_ENABLED", "false")
    r = medir_tiempos("def f(x):\n    return x\n", "def g(x):\n    return x\n", entrada=[1])
    assert r["estado"] == "no medido"
    assert "original_ms" not in r and "optimizada_ms" not in r


def test_sin_entrada_fija_es_no_medido(monkeypatch):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    r = medir_tiempos("def f(x):\n    return x\n", "def g(x):\n    return x\n", entrada=None)
    assert r["estado"] == "no medido"
    assert r.get("motivo")


@pytest.mark.xfail(strict=True, reason="A07.1 pendiente: la medición real aún no existe")
def test_tiempo_agotado_es_no_medido(monkeypatch):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    r = medir_tiempos("while True:\n    pass\n", "def g(x):\n    return x\n", entrada=[1], tiempo_max=2)
    assert r["estado"] == "no medido"
    assert "agot" in r.get("motivo", "")
