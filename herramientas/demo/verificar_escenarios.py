"""Verifica los escenarios de demostración de `demo/` contra el motor local (S043-P4).

Para cada carpeta `demo/<escenario>/` con un `ESPERADO.md`:

1. Lee el código que se sube (los `.py` y `requirements.txt`; lo mismo que va en `demo/<escenario>.zip`).
2. Corre el motor real (`api/app/motor/analizar.py`), sin red y sin ejecutar el código analizado.
3. Compara contra la tabla «## Hallazgos del motor» de `ESPERADO.md` (escrita a mano, R5): cada renglón
   (archivo, línea, regla, severidad) tiene que aparecer.
4. Si hay `correccion-en-vivo.json`, aplica el cambio en memoria y comprueba que el hallazgo indicado
   desaparece y que el total baja exactamente en 1.
5. Comprueba que `demo/<escenario>.zip` existe y trae exactamente los mismos archivos y bytes.

Termina en 0 solo si todo lo esperado aparece. Los hallazgos que el motor da de más se listan
como «adicionales»; con `--estricto` también hacen fallar.

Uso (desde la raíz del repo, con el Python de `api/.venv`, que trae ruff):
    api/.venv/Scripts/python herramientas/demo/verificar_escenarios.py
    api/.venv/Scripts/python herramientas/demo/verificar_escenarios.py --raiz <copia de demo/> --sin-zip
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

RAIZ_REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ_REPO / "api"))

from app.motor.analizar import MotorNoDisponible, analizar  # noqa: E402

ARCHIVO_ESPERADO = "ESPERADO.md"
ARCHIVO_CORRECCION = "correccion-en-vivo.json"
TITULO_TABLA = "## Hallazgos del motor"
_SEPARADOR = re.compile(r"^\|\s*-{3,}")


@dataclass(frozen=True)
class Esperado:
    archivo: str
    linea: int
    regla: str
    severidad: str


def archivos_del_escenario(carpeta: Path) -> list[Path]:
    """Lo que se sube a Sentinels: los .py y requirements.txt, en orden. Nada de documentación."""
    rutas = [
        ruta for ruta in carpeta.rglob("*")
        if ruta.is_file()
        and (ruta.suffix == ".py" or ruta.name == "requirements.txt")
        and "__pycache__" not in ruta.parts
    ]
    return sorted(rutas, key=lambda r: r.relative_to(carpeta).as_posix())


def leer_archivos(carpeta: Path) -> list[dict]:
    """Los archivos como los recibe el motor: ruta relativa con «/» y contenido de texto."""
    return [
        {"ruta": ruta.relative_to(carpeta).as_posix(), "contenido": ruta.read_text(encoding="utf-8")}
        for ruta in archivos_del_escenario(carpeta)
    ]


def leer_esperados(ruta_esperado: Path) -> list[Esperado]:
    """Los renglones de la tabla «## Hallazgos del motor» (archivo | línea | regla | severidad | …)."""
    lineas = ruta_esperado.read_text(encoding="utf-8").splitlines()
    try:
        inicio = next(i for i, linea in enumerate(lineas) if linea.strip() == TITULO_TABLA)
    except StopIteration:
        raise SystemExit(f"{ruta_esperado}: falta la sección «{TITULO_TABLA}»") from None
    esperados: list[Esperado] = []
    encabezado_visto = False
    for linea in lineas[inicio + 1:]:
        texto = linea.strip()
        if texto.startswith("## "):
            break
        if not texto.startswith("|"):
            if esperados:
                break
            continue
        if _SEPARADOR.match(texto):
            continue
        celdas = [c.strip().strip("`") for c in texto.strip("|").split("|")]
        if not encabezado_visto:
            encabezado_visto = True  # «archivo | línea | regla | severidad | …»
            continue
        esperados.append(Esperado(celdas[0], int(celdas[1]), celdas[2], celdas[3]))
    if not esperados:
        raise SystemExit(f"{ruta_esperado}: la tabla «{TITULO_TABLA}» no tiene renglones")
    return esperados


def clave(hallazgo: dict) -> Esperado:
    return Esperado(hallazgo["archivo"], int(hallazgo["linea"]), hallazgo["regla"], hallazgo["severidad"])


def verificar_correccion(carpeta: Path, archivos: list[dict], total_antes: int) -> list[str]:
    """Aplica `correccion-en-vivo.json` en memoria; devuelve los problemas encontrados."""
    ruta = carpeta / ARCHIVO_CORRECCION
    if not ruta.exists():
        return []
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    corregidos = [dict(a) for a in archivos]
    objetivo = next((a for a in corregidos if a["ruta"] == datos["archivo"]), None)
    if objetivo is None or objetivo["contenido"].count(datos["buscar"]) != 1:
        return [f"corrección en vivo: «{datos['buscar'].strip()}» no aparece una sola vez en {datos['archivo']}"]
    objetivo["contenido"] = objetivo["contenido"].replace(datos["buscar"], datos["reemplazar"])
    despues = analizar(corregidos)
    problemas = []
    sigue = [
        h for h in despues
        if h["archivo"] == datos["archivo"] and h["regla"] == datos["desaparece"]["regla"]
        and int(h["linea"]) == int(datos["desaparece"]["linea"])
    ]
    if sigue:
        problemas.append(f"corrección en vivo: {datos['desaparece']} sigue apareciendo")
    if len(despues) != total_antes - 1:
        problemas.append(
            f"corrección en vivo: el total pasó de {total_antes} a {len(despues)}; se esperaba {total_antes - 1}"
        )
    print(f"  corrección en vivo: total {total_antes} → {len(despues)}"
          + ("" if problemas else "  ✓"))
    return problemas


def verificar_zip(carpeta: Path) -> list[str]:
    """El .zip de al lado tiene que traer exactamente los mismos archivos y bytes que la carpeta."""
    ruta_zip = carpeta.with_suffix(".zip")
    if not ruta_zip.exists():
        return [f"falta {ruta_zip.name} (corre herramientas/demo/empaquetar_escenarios.py)"]
    esperado = {r.relative_to(carpeta).as_posix(): r.read_bytes() for r in archivos_del_escenario(carpeta)}
    with zipfile.ZipFile(ruta_zip) as z:
        en_zip = {n: z.read(n) for n in z.namelist()}
    if en_zip != esperado:
        return [f"{ruta_zip.name} no coincide con la carpeta (vuelve a empaquetar)"]
    return []


def verificar_escenario(carpeta: Path, *, estricto: bool, con_zip: bool) -> bool:
    print(f"\n== {carpeta.name}")
    esperados = leer_esperados(carpeta / ARCHIVO_ESPERADO)
    archivos = leer_archivos(carpeta)
    hallazgos = analizar(archivos)
    obtenidos = {clave(h) for h in hallazgos}

    problemas: list[str] = []
    for e in esperados:
        ok = e in obtenidos
        print(f"  {'✓' if ok else '✗'} {e.archivo}:{e.linea} {e.regla} ({e.severidad})")
        if not ok:
            problemas.append(f"no apareció {e.archivo}:{e.linea} {e.regla} ({e.severidad})")
    adicionales = sorted(obtenidos - set(esperados), key=lambda e: (e.archivo, e.linea, e.regla))
    for a in adicionales:
        print(f"  + adicional (no esperado): {a.archivo}:{a.linea} {a.regla} ({a.severidad})")
    if estricto and adicionales:
        problemas.append(f"{len(adicionales)} hallazgo(s) adicional(es) con --estricto")
    print(f"  archivos: {len(archivos)} · hallazgos del motor: {len(hallazgos)} · esperados: {len(esperados)}")

    problemas += verificar_correccion(carpeta, archivos, len(hallazgos))
    if con_zip:
        problemas += verificar_zip(carpeta)
    for p in problemas:
        print(f"  ✗ {p}")
    return not problemas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raiz", type=Path, default=RAIZ_REPO / "demo", help="carpeta con los escenarios")
    parser.add_argument("--escenario", action="append", help="solo este escenario (se puede repetir)")
    parser.add_argument("--estricto", action="store_true", help="los hallazgos adicionales también fallan")
    parser.add_argument("--sin-zip", action="store_true", help="no revisar los .zip")
    args = parser.parse_args(argv)

    carpetas = sorted(c for c in args.raiz.iterdir() if (c / ARCHIVO_ESPERADO).exists())
    if args.escenario:
        carpetas = [c for c in carpetas if c.name in args.escenario]
    if not carpetas:
        print(f"No hay escenarios con {ARCHIVO_ESPERADO} en {args.raiz}")
        return 1
    try:
        resultados = {c.name: verificar_escenario(c, estricto=args.estricto, con_zip=not args.sin_zip)
                      for c in carpetas}
    except MotorNoDisponible as error:
        print(f"El motor no está disponible ({error}). Usa el Python de api/.venv, que trae ruff.")
        return 2
    print("\n" + " · ".join(f"{n}: {'OK' if ok else 'FALLA'}" for n, ok in resultados.items()))
    return 0 if all(resultados.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
