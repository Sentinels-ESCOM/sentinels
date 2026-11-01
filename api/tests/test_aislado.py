import subprocess


def test_sandbox_apagado_responde_sin_docker(monkeypatch):
    from app.aislado import ejecutar_aislado

    monkeypatch.setenv("SANDBOX_ENABLED", "false")
    llamadas = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: llamadas.append(a))

    resultado = ejecutar_aislado("tests/corpus/aislado/caso.py", 5)

    assert resultado["estado"] == "entorno aislado apagado"
    assert llamadas == [], "con el entorno apagado no se debe llamar a Docker"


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
