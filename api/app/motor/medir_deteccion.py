"""
Mide la tasa de deteccion del motor sobre el corpus etiquetado de Mariana.
Uso: python -m app.motor.medir_deteccion
"""
import json
from pathlib import Path

from app.motor import analizar

RAIZ = Path(__file__).resolve().parents[3]
CORPUS = RAIZ / "api" / "tests" / "corpus" / "buenas_practicas"


def _leer_archivo(ruta: Path) -> dict:
    return {"ruta": ruta.name, "contenido": ruta.read_text(encoding="utf-8")}


def medir() -> dict:
    etiquetas = json.loads((CORPUS / "etiquetas.json").read_text(encoding="utf-8"))

    # Agrupa las etiquetas (sembrados) por RF
    sembrados_por_rf: dict[str, list[dict]] = {}
    for e in etiquetas:
        sembrados_por_rf.setdefault(e["rf"], []).append(e)

    # Corre el motor sobre cada archivo del corpus que tiene siembra
    archivos_con_siembra = sorted({e["archivo"] for e in etiquetas})
    hallazgos_totales = []
    for nombre in archivos_con_siembra:
        archivo = _leer_archivo(CORPUS / nombre)
        hallazgos_totales.extend(analizar([archivo]))

    # Corre el motor sobre el archivo limpio (para falsos positivos)
    archivo_limpio = _leer_archivo(CORPUS / "limpio.py")
    hallazgos_limpio = analizar([archivo_limpio])

    resultados = {}
    for rf, sembrados in sorted(sembrados_por_rf.items()):
        detectados = 0
        for s in sembrados:
            # Coincide si hay un hallazgo del mismo RF en el mismo archivo,
            # en la misma linea o en una linea cercana (+/- 1, por desfases
            # entre como ruff/ast cuentan la linea de inicio).
            encontrado = any(
                h["rf"] == rf and h["archivo"] == s["archivo"]
                and abs(h["linea"] - s["linea"]) <= 1
                for h in hallazgos_totales
            )
            if encontrado:
                detectados += 1

        total = len(sembrados)
        porcentaje = round(100 * detectados / total, 1) if total else 0.0
        falsos_positivos = sum(1 for h in hallazgos_limpio if h["rf"] == rf)

        resultados[rf] = {
            "sembrados": total,
            "detectados": detectados,
            "porcentaje": porcentaje,
            "falsos_positivos": falsos_positivos,
        }

    return resultados


def imprimir_tabla(resultados: dict) -> str:
    lineas = [
        "| RF | Sembrados | Detectados | % | Falsos positivos (limpio) |",
        "| --- | --- | --- | --- | --- |",
    ]
    for rf, r in resultados.items():
        lineas.append(
            f"| {rf} | {r['sembrados']} | {r['detectados']} | "
            f"{r['porcentaje']}% | {r['falsos_positivos']} |"
        )
    return "\n".join(lineas)


if __name__ == "__main__":
    resultados = medir()
    tabla = imprimir_tabla(resultados)
    print(tabla)
