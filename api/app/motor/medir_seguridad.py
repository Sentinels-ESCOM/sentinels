"""Mide la detección de RF-13 a RF-16 sobre el corpus de seguridad (SP5-A01.5).

El corpus se lee como texto; el motor nunca ejecuta los archivos.
"""
import json
from pathlib import Path

from app.motor.analizar import analizar

CORPUS = Path(__file__).resolve().parents[2] / "tests" / "corpus" / "seguridad"
RFS = ["RF-13", "RF-14", "RF-15", "RF-16"]


def _leer(nombre):
    texto = (CORPUS / nombre).read_text(encoding="utf-8")
    return {"ruta": nombre, "contenido": texto}


def _seguridad(archivo, apagado=None):
    return [
        h for h in analizar([archivo])
        if h.get("eje") == "seguridad" and h["rf"] != apagado
    ]


def medir(apagado=None):
    etiquetas = json.loads((CORPUS / "etiquetas.json").read_text(encoding="utf-8"))
    nombres = sorted({e["archivo"] for e in etiquetas} | {"limpio.py"})
    detectados = {n: _seguridad(_leer(n), apagado) for n in nombres}

    resultados = {}
    for rf in RFS:
        sembrados = [e for e in etiquetas if e["rf"] == rf]
        encontrados = 0
        for s in sembrados:
            if any(
                h["rf"] == rf and abs(h["linea"] - s["linea"]) <= 1
                for h in detectados[s["archivo"]]
            ):
                encontrados += 1
        total = len(sembrados)
        porcentaje = round(100 * encontrados / total, 1) if total else 0.0
        falsos = sum(1 for h in detectados["limpio.py"] if h["rf"] == rf)
        resultados[rf] = (total, encontrados, porcentaje, falsos)
    return resultados


def imprimir(resultados, titulo):
    print(titulo)
    print("| RF | Sembrados | Detectados | % | Falsos positivos (limpio) |")
    print("| --- | --- | --- | --- | --- |")
    for rf, (total, det, pct, falsos) in resultados.items():
        print(f"| {rf} | {total} | {det} | {pct}% | {falsos} |")
    print()


if __name__ == "__main__":
    imprimir(medir(), "Tabla de detección (todas las reglas activas)")
    imprimir(medir(apagado="RF-13"), "Mutación: se descartan los hallazgos de RF-13")
