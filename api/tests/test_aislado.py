import shutil
import subprocess

import pytest


def _docker_disponible():
    if shutil.which("docker") is None:
        return False
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


requiere_docker = pytest.mark.skipif(
    not _docker_disponible(), reason="Docker no responde: prueba del entorno aislado saltada"
)


def test_sandbox_apagado_responde_sin_docker(monkeypatch):
    from app.aislado import ejecutar_aislado

    monkeypatch.setenv("SANDBOX_ENABLED", "false")
    llamadas = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: llamadas.append(a))

    resultado = ejecutar_aislado("tests/corpus/aislado/caso.py", 5)

    assert resultado["estado"] == "entorno aislado apagado"
    assert llamadas == [], "con el entorno apagado no se debe llamar a Docker"


@pytest.mark.parametrize("valor", [None, "", "1", "yes", "verdadero", "False"])
def test_sin_true_explicito_no_llama_a_docker(monkeypatch, valor):
    from app.aislado import ejecutar_aislado

    if valor is None:
        monkeypatch.delenv("SANDBOX_ENABLED", raising=False)
    else:
        monkeypatch.setenv("SANDBOX_ENABLED", valor)
    llamadas = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: llamadas.append(a))

    resultado = ejecutar_aislado("tests/corpus/aislado/caso.py", 5)

    assert resultado == {"estado": "entorno aislado apagado"}
    assert llamadas == [], "sin SANDBOX_ENABLED=true no se debe llamar a Docker"


@requiere_docker
def test_bucle_infinito_se_detiene_por_tiempo(tmp_path, monkeypatch):
    import subprocess as sp
    from app.aislado import ejecutar_aislado

    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    caso = tmp_path / "bucle.py"
    caso.write_text("while True:\n    pass\n", encoding="utf-8")

    resultado = ejecutar_aislado(str(caso), 5)

    assert resultado["estado"] == "tiempo agotado"
    contenedores = sp.run(
        ["docker", "ps", "-a", "-q", "--filter", "ancestor=python:3.12-slim"],
        capture_output=True, text=True,
    ).stdout.strip()
    assert contenedores == "", "el contenedor debe destruirse al terminar"


@requiere_docker
def test_bucle_infinito_corta_en_tiempo_max(tmp_path, monkeypatch):
    import time
    from app.aislado import ejecutar_aislado

    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    caso = tmp_path / "bucle.py"
    caso.write_text("while True:\n    pass\n", encoding="utf-8")

    inicio = time.time()
    resultado = ejecutar_aislado(str(caso), 5)
    duracion = time.time() - inicio

    assert resultado["estado"] == "tiempo agotado"
    assert duracion < 8, f"el bucle tardó {duracion:.1f} s con tiempo_max=5"
