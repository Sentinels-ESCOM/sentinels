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
