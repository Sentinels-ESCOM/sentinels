"""Arma `demo/<escenario>.zip` con el código de cada escenario, listo para subir (S043-P4).

Lleva solo lo que se analiza (los `.py` y `requirements.txt`, con rutas relativas a la carpeta del
escenario); `ESPERADO.md`, `documentacion.md` y `correccion-en-vivo.json` se quedan fuera: la
documentación se sube aparte como contexto, y los esperados no deben llegar a la IA.

El zip es reproducible: mismo orden, misma fecha fija y mismos permisos, así que volver a empaquetar
sin cambios da los mismos bytes. `verificar_escenarios.py` revisa que el zip coincida con la carpeta.

Uso (desde la raíz del repo):
    python herramientas/demo/empaquetar_escenarios.py
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

RAIZ_REPO = Path(__file__).resolve().parents[2]
FECHA_FIJA = (2026, 12, 8, 0, 0, 0)


def archivos_del_escenario(carpeta: Path) -> list[Path]:
    """La misma selección que usa el verificador."""
    rutas = [
        ruta for ruta in carpeta.rglob("*")
        if ruta.is_file()
        and (ruta.suffix == ".py" or ruta.name == "requirements.txt")
        and "__pycache__" not in ruta.parts
    ]
    return sorted(rutas, key=lambda r: r.relative_to(carpeta).as_posix())


def empaquetar(carpeta: Path) -> Path:
    destino = carpeta.with_suffix(".zip")
    with zipfile.ZipFile(destino, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for ruta in archivos_del_escenario(carpeta):
            info = zipfile.ZipInfo(ruta.relative_to(carpeta).as_posix(), date_time=FECHA_FIJA)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, ruta.read_bytes())
    return destino


def main() -> int:
    raiz = RAIZ_REPO / "demo"
    carpetas = sorted(c for c in raiz.iterdir() if (c / "ESPERADO.md").exists())
    for carpeta in carpetas:
        destino = empaquetar(carpeta)
        print(f"{destino.relative_to(RAIZ_REPO).as_posix()}: "
              f"{len(archivos_del_escenario(carpeta))} archivos, {destino.stat().st_size} bytes")
    return 0 if carpetas else 1


if __name__ == "__main__":
    sys.exit(main())
