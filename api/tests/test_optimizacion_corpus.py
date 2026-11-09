import json
from pathlib import Path

import pytest

from app.motor.analizar import analizar

CORPUS = Path(__file__).parent / "corpus" / "optimizacion"
ESPERADOS = json.loads((CORPUS / "esperados.json").read_text(encoding="utf-8"))


def _optimizacion(nombre):
    contenido = (CORPUS / nombre).read_text(encoding="utf-8")
    hs = analizar([{"ruta": nombre, "contenido": contenido}])
    return sorted(h["linea"] for h in hs if h.get("eje") == "optimizacion")


PENDIENTES = set()  # SP7-A01.3: range_len e in_lista_en_bucle ya se detectan
@pytest.mark.parametrize("nombre, lineas", [
    pytest.param(n, l, marks=pytest.mark.xfail(
        reason="regla pendiente con Mariana y Luis Fernando", strict=True))
    if n in PENDIENTES else (n, l)
    for n, l in sorted(ESPERADOS.items())
])
def test_corpus_optimizacion_lineas_esperadas(nombre, lineas):
    assert _optimizacion(nombre) == sorted(e["linea"] for e in lineas)
