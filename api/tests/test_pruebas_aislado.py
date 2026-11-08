import subprocess
import types

import pytest

from app.aislado import ejecutar_pruebas


def _fake(rc, salida=""):
    return types.SimpleNamespace(returncode=rc, stdout=salida, stderr="")


def _archivos(tmp_path):
    codigo = tmp_path / "suma.py"
    codigo.write_text("def suma(a, b):\n    return a + b\n", encoding="utf-8")
    prueba = tmp_path / "test_suma.py"
    prueba.write_text("from suma import suma\n\ndef test_ok():\n    assert suma(1, 2) == 3\n", encoding="utf-8")
    return str(codigo), str(prueba)


def test_apagado_no_llama_a_docker(monkeypatch, tmp_path):
    monkeypatch.setenv("SANDBOX_ENABLED", "false")
    llamadas = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: llamadas.append(a))
    codigo, prueba = _archivos(tmp_path)
    assert ejecutar_pruebas([codigo], prueba, 5)["estado"] == "entorno aislado apagado"
    assert llamadas == []


def test_contenedor_que_no_arranca_nunca_es_pasan(monkeypatch, tmp_path):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: _fake(125))
    codigo, prueba = _archivos(tmp_path)
    r = ejecutar_pruebas([codigo], prueba, 5)
    assert r["estado"] == "no se pudo validar: el contenedor no arrancó"
    assert r["estado"] != "pasan"


def test_tiempo_agotado_se_reporta_como_tal(monkeypatch, tmp_path):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: _fake(124))
    codigo, prueba = _archivos(tmp_path)
    assert ejecutar_pruebas([codigo], prueba, 5)["estado"] == "tiempo agotado"


def test_todas_pasan(monkeypatch, tmp_path):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: _fake(0, "1 passed in 0.01s\n"))
    codigo, prueba = _archivos(tmp_path)
    r = ejecutar_pruebas([codigo], prueba, 5)
    assert r["estado"] == "pasan" and r["pasan"] == 1 and r["fallan"] == 0


def test_alguna_falla_con_nombre(monkeypatch, tmp_path):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    salida = "1 failed, 1 passed in 0.02s\nFAILED test_suma.py::test_mal - assert 3 == 4\n"
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: _fake(1, salida))
    codigo, prueba = _archivos(tmp_path)
    r = ejecutar_pruebas([codigo], prueba, 5)
    assert r["estado"] == "fallan" and r["fallan"] == 1 and r["pasan"] == 1
    assert any(n.endswith("test_mal") for n in r["nombres_fallidos"])


def _imagen_existe():
    try:
        return subprocess.run(["docker", "image", "inspect", "sentinels-pytest"],
                              capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


@pytest.mark.skipif(not _imagen_existe(), reason="falta la imagen sentinels-pytest")
def test_pruebas_reales_en_contenedor(monkeypatch, tmp_path):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    codigo, _ = _archivos(tmp_path)
    prueba = tmp_path / "test_real.py"
    prueba.write_text("from suma import suma\n\ndef test_ok():\n    assert suma(1, 2) == 3\n\n"
                      "def test_mal():\n    assert suma(1, 2) == 4\n", encoding="utf-8")
    r = ejecutar_pruebas([codigo], str(prueba), 20)
    assert r["estado"] == "fallan"
    assert r["pasan"] == 1 and r["fallan"] == 1
    assert any(n.endswith("test_mal") for n in r["nombres_fallidos"])
