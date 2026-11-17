import shutil
import subprocess

import pytest
from app.tiempos import medir_tiempos


def _docker_disponible():
    if shutil.which("docker") is None:
        return False
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


requiere_docker = pytest.mark.skipif(
    not _docker_disponible(), reason="Docker no responde: medición real de tiempos saltada"
)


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


@requiere_docker
def test_tiempo_agotado_es_no_medido(monkeypatch):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    r = medir_tiempos("while True:\n    pass\n", "def g(x):\n    return x\n", entrada=[1], tiempo_max=2)
    assert r["estado"] == "no medido"
    assert "agot" in r.get("motivo", "")


@requiere_docker
def test_medicion_real_devuelve_medianas_y_corridas(monkeypatch):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    original = "def f(x):\n    total = 0\n    for i in range(x):\n        total += i\n    return total\n"
    optimizada = "def f(x):\n    return x * (x - 1) // 2\n"
    r = medir_tiempos(original, optimizada, entrada=[2000], tiempo_max=30)
    assert r["estado"] == "medido"
    assert r["corridas"] >= 5
    assert r["original_ms"] > 0 and r["optimizada_ms"] > 0
    assert "mejora_pct" in r
