"""Tabla de rutas de la API con lo que debe pasar con cada cuenta (SP10-A19.1 · RN-05).

Lee /openapi.json de la API (por omisión la local, http://localhost:8000/openapi.json) o de un
archivo guardado, y escribe en Markdown una fila por ruta: método, ruta, clase y lo que debe pasar
con la cuenta dueña, con otra cuenta y sin sesión.

Las rutas salen del OpenAPI, no de una lista a mano. La clase de cada ruta y sus esperados salen de
api/tests/test_autorizacion_barrido.py, la misma fuente que usan las pruebas: si el OpenAPI trae una
ruta que ahí no está clasificada, la fila dice «SIN CLASIFICAR» y el comando termina con código 1.

Uso (desde la raíz del repositorio, con el entorno de api/ activo):
    python herramientas/sp10/tabla_autorizacion.py
    python herramientas/sp10/tabla_autorizacion.py --origen ruta/a/openapi.json --salida tabla.md
"""

import argparse
import json
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
API_DIR = RAIZ / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from tests.test_autorizacion_barrido import CLASES, ESPERADO_POR_CLASE  # noqa: E402

NOMBRE_CLASE = {
    "proyecto": "de proyecto",
    "administracion": "de administración",
    "cuenta": "de la cuenta",
    "publica": "pública",
}
ORDEN_CLASE = list(NOMBRE_CLASE)


def leer_openapi(origen: str) -> dict:
    if origen.startswith(("http://", "https://")):
        with urllib.request.urlopen(origen, timeout=30) as respuesta:  # noqa: S310 (URL del usuario)
            return json.load(respuesta)
    return json.loads(Path(origen).read_text(encoding="utf-8"))


def sha_actual() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "desconocido"


def clase_de(ruta: tuple[str, str]) -> str | None:
    return next((nombre for nombre, rutas in CLASES.items() if ruta in rutas), None)


def tabla(esquema: dict) -> tuple[list[str], int]:
    rutas = sorted(
        (metodo.upper(), ruta) for ruta, ops in esquema["paths"].items() for metodo in ops
    )
    sin_clasificar = 0
    filas = [
        "| # | Método | Ruta | Clase | Cuenta dueña | Otra cuenta | Sin sesión |",
        "|---|---|---|---|---|---|---|",
    ]

    def orden(r):
        clase = clase_de(r)
        return (ORDEN_CLASE.index(clase) if clase else -1, r[1], r[0])

    for n, ruta in enumerate(sorted(rutas, key=orden), start=1):
        clase = clase_de(ruta)
        if clase is None:
            sin_clasificar += 1
            filas.append(f"| {n} | {ruta[0]} | `{ruta[1]}` | SIN CLASIFICAR | ? | ? | ? |")
            continue
        duena, otra, sin_sesion = ESPERADO_POR_CLASE[clase]
        filas.append(
            f"| {n} | {ruta[0]} | `{ruta[1]}` | {NOMBRE_CLASE[clase]} | {duena} | {otra} | {sin_sesion} |"
        )

    conteo = {c: sum(1 for r in rutas if clase_de(r) == c) for c in ORDEN_CLASE}
    resumen = (
        f"Total: {len(rutas)} rutas · "
        + " · ".join(f"{NOMBRE_CLASE[c]}: {conteo[c]}" for c in ORDEN_CLASE)
        + f" · sin clasificar: {sin_clasificar}"
    )
    return [resumen, "", *filas], sin_clasificar


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--origen", default="http://localhost:8000/openapi.json",
                        help="URL o archivo del OpenAPI (por omisión, la API local)")
    parser.add_argument("--salida", help="archivo .md donde escribir la tabla (por omisión, pantalla)")
    args = parser.parse_args()

    esquema = leer_openapi(args.origen)
    lineas, sin_clasificar = tabla(esquema)
    encabezado = [
        f"Generada por `python herramientas/sp10/tabla_autorizacion.py --origen {args.origen}`",
        f"el {datetime.now().astimezone().isoformat(timespec='minutes')} sobre el commit {sha_actual()}"
        f" (API {esquema.get('info', {}).get('title', '?')} {esquema.get('info', {}).get('version', '?')}).",
        "",
    ]
    texto = "\n".join(encabezado + lineas) + "\n"
    if args.salida:
        Path(args.salida).write_text(texto, encoding="utf-8")
    sys.stdout.buffer.write(texto.encode("utf-8"))
    return 1 if sin_clasificar else 0


if __name__ == "__main__":
    raise SystemExit(main())
