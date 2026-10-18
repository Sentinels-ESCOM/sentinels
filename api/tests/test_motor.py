from pathlib import Path

from app.motor import analizar

CORPUS = Path(__file__).parent / "corpus" / "buenas_practicas"


def _leer(nombre):
    p = CORPUS / nombre
    return {"ruta": nombre, "contenido": p.read_text(encoding="utf-8")}


def test_rf07_detecta_nombres_incorrectos():
    hallazgos = analizar([_leer("rf07_nombres.py")])
    assert any(h["rf"] == "RF-07" for h in hallazgos)


def test_limpio_sin_falsos_positivos():
    assert analizar([_leer("limpio.py")]) == []


def test_rf08_detecta_docstrings_faltantes():
    hallazgos = analizar([_leer("rf08_docstrings.py")])
    assert any(h["rf"] == "RF-08" for h in hallazgos)


def test_rf09_detecta_formato():
    hallazgos = analizar([_leer("rf09_formato.py")])
    assert any(h["rf"] == "RF-09" for h in hallazgos)


def test_hallazgo_dice_su_regla_de_origen():
    hallazgos = analizar([_leer("rf07_nombres.py")])
    assert hallazgos
    assert all(h["regla"] and h["instrumento"]["nombre"] for h in hallazgos)


def test_rf10_detecta_complejidad():
    hallazgos = analizar([_leer("rf10_complejidad.py")])
    assert any(h["rf"] == "RF-10" for h in hallazgos)


def test_rf11_detecta_codigo_muerto_o_duplicado():
    hallazgos = analizar([_leer("rf11_codigo_muerto.py")])
    assert any(h["rf"] == "RF-11" for h in hallazgos)


def test_rf12_detecta_manejo_de_errores():
    hallazgos = analizar([_leer("rf12_errores.py")])
    assert any(h["rf"] == "RF-12" for h in hallazgos)
