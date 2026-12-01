"""SP8-A07.4 · Mide el corpus de tiempos de Mariana (SP8-A22) con app.tiempos.medir_tiempos.

Corre la original y la optimizada de cada función de api/tests/corpus/tiempos/ dentro del
entorno aislado (Docker sin red, 0.5 CPU, 256 MB), con la entrada fija de su archivo, y
escribe una tabla Markdown. La entrada se construye dentro del contenedor (no viaja por argv).

Uso (desde la raíz del repo, con Docker y la imagen python:3.12-slim):
    SANDBOX_ENABLED=true python herramientas/sp08/medir_tiempos_corpus.py [--tiempo-max 180]
"""
import argparse
import platform
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "api"))
from app.tiempos import medir_tiempos  # noqa: E402

CORPUS = RAIZ / "api" / "tests" / "corpus" / "tiempos"
FUNCIONES = [
    ("f01_concatenacion_bucle", "construir_csv_lento", "construir_csv_rapido", False),
    ("f02_range_len", "etiquetar_posiciones_lento", "etiquetar_posiciones_rapido", False),
    ("f03_in_lista_bucle", "filtrar_permitidos_lento", "filtrar_permitidos_rapido", True),
    ("f04_append_bucle", "cuadrados_positivos_lento", "cuadrados_positivos_rapido", False),
    ("f05_bucles_anidados", "valores_comunes_lento", "valores_comunes_rapido", True),
]


def envolver(codigo, funcion, tupla):
    llamada = f"{funcion}(*_E)" if tupla else f"{funcion}(_E)"
    return f"{codigo}\n\n_E = entrada()\n\ndef f():\n    return {llamada}\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tiempo-max", type=int, default=180)
    a = ap.parse_args()
    filas = []
    for archivo, lento, rapido, tupla in FUNCIONES:
        codigo = (CORPUS / f"{archivo}.py").read_text(encoding="utf-8")
        r = medir_tiempos(envolver(codigo, lento, tupla), envolver(codigo, rapido, tupla),
                          entrada=[], tiempo_max=a.tiempo_max)
        filas.append((archivo, r))
        print(archivo, r, flush=True)
    print()
    print(f"Medido {datetime.now().isoformat(timespec='minutes')} · {platform.system()} {platform.release()} "
          f"{platform.machine()} · Python {platform.python_version()} (host) · contenedor python:3.12-slim, "
          "--network none --cpus 0.5 --memory 256m --read-only")
    print()
    print("| Función | Original (ms) | Optimizada (ms) | Mejora | Corridas | Estado |")
    print("|---|---|---|---|---|---|")
    for archivo, r in filas:
        if r["estado"] == "medido":
            print(f"| `{archivo}` | {r['original_ms']:.3f} | {r['optimizada_ms']:.3f} | {r['mejora_pct']} % "
                  f"(×{r['original_ms'] / r['optimizada_ms']:.1f}) | {r['corridas']} | medido |")
        else:
            print(f"| `{archivo}` | — | — | — | — | no medido: {r.get('motivo')} |")


if __name__ == "__main__":
    main()
