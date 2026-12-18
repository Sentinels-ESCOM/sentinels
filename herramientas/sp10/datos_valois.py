"""Arma los zips de datos de prueba de Juan José para el Sprint 10 (SP10-A31 y SP10-A18.3).

Solo copia texto y arma zips: no importa ni ejecuta nada de los proyectos (convenciones §6).

- hotel.zip, hotel-copia.zip: el proyecto HOTEL de SP9-A16 (Francisco). La copia lleva el defecto
  que él sembró: `import os` sin uso en la línea 3 de `hotel/cancelaciones.py` (plan SP9-A32, T06.6).
- peligros.zip: `leer()` con `eval(input())`, `fijo()` con `eval` de un texto fijo y `CLAVE_ADMIN`
  con un valor inventado (T06.7, T06.8 y T06.9).
- dependencia.zip: `requirements.txt` con `PyYAML==5.3` y un módulo mínimo (T06.10).
- limpio.zip: un módulo sin defectos (T06.3).
- gimnasio-copia.zip: el «Gimnasio» de SP9-A13 con el defecto de su prueba 3: la contraseña
  `contrasena_recepcion = "gym1234"` en la línea 47 de `gimnasio/accesos.py` (SP10-A18.3).
- biblioteca.zip: la Biblioteca de SP9 (Luis Fernando, nivel A) para la demostración (SP10-A05.2).

Ningún zip lleva ESPERADO.md, PRUEBA.md ni capturas. Los zips se arman con fecha fija, así que el
mismo comando da los mismos bytes.

Uso, desde la raíz del repositorio:
    python herramientas/sp10/datos_valois.py
"""

import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PROYECTOS = RAIZ / "docs" / "insumos" / "sprint-09" / "proyectos"
SALIDA = RAIZ / "docs" / "insumos" / "sprint-10" / "pruebas" / "datos-valois"
FECHA_FIJA = (2026, 11, 28, 12, 0, 0)
FUERA_DEL_ZIP = {"ESPERADO.md", "PRUEBA.md"}

PELIGROS = '''"""Utilidades de la consola de administración (datos de prueba T06.7 a T06.9)."""

# Valor inventado para la prueba T06.9: no es una llave real de ningún servicio.
CLAVE_ADMIN = "Zq7xP2mW9tK4vB8nR3cY6hJ1dF5gL0sA"


def leer():
    """Evalúa lo que escribe la persona en la terminal."""
    return eval(input("Expresión: "))


def fijo():
    """Evalúa una expresión escrita en el propio código."""
    return eval("2 + 3")


if __name__ == "__main__":
    print(fijo())
    print(leer())
'''

LIMPIO = '''"""Operaciones de una calculadora de propinas (datos de prueba T06.3)."""

PORCENTAJE_SUGERIDO = 15


def propina(total: float, porcentaje: float = PORCENTAJE_SUGERIDO) -> float:
    """Devuelve la propina redondeada a dos decimales."""
    return round(total * porcentaje / 100, 2)


if __name__ == "__main__":
    print(propina(250.0))
'''

DEPENDENCIA_REQUIREMENTS = "PyYAML==5.3\n"
DEPENDENCIA_PY = '''"""Lee la configuración del inventario (datos de prueba T06.10)."""

ARCHIVO_CONFIGURACION = "inventario.yaml"


def nombre_configuracion() -> str:
    """Devuelve el nombre del archivo de configuración."""
    return ARCHIVO_CONFIGURACION


if __name__ == "__main__":
    print(nombre_configuracion())
'''


def archivos_del_proyecto(carpeta: Path) -> dict[str, str]:
    """Los .py, .md y .txt del proyecto, sin seguimiento de la prueba ni archivos sueltos."""
    archivos = {}
    for ruta in sorted(carpeta.rglob("*")):
        relativa = ruta.relative_to(carpeta).as_posix()
        if (
            ruta.is_file()
            and ruta.suffix in {".py", ".md", ".txt"}
            and ruta.name not in FUERA_DEL_ZIP
            and not relativa.startswith("capturas/")
            and "__pycache__" not in relativa
        ):
            archivos[relativa] = ruta.read_text(encoding="utf-8")
    return archivos


def insertar_linea(texto: str, numero: int, linea: str) -> str:
    """Deja `linea` exactamente en la línea `numero` (contando desde 1)."""
    lineas = texto.splitlines(keepends=True)
    lineas.insert(numero - 1, linea + "\n")
    return "".join(lineas)


def escribir_zip(nombre: str, archivos: dict[str, str]) -> Path:
    """Zip plano (sin carpeta raíz): así las rutas salen como en el plan, p. ej. hotel/cancelaciones.py."""
    destino = SALIDA / nombre
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zf:
        for relativa, contenido in sorted(archivos.items()):
            info = zipfile.ZipInfo(relativa, date_time=FECHA_FIJA)
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, contenido.encode("utf-8"))
    return destino


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)

    hotel = archivos_del_proyecto(PROYECTOS / "santiago-illoldi-hotel")
    hotel_copia = dict(hotel)
    hotel_copia["hotel/cancelaciones.py"] = insertar_linea(
        hotel["hotel/cancelaciones.py"], 3, "import os"
    )

    gimnasio = archivos_del_proyecto(PROYECTOS / "valois-gimnasio")
    gimnasio["gimnasio/accesos.py"] = insertar_linea(
        gimnasio["gimnasio/accesos.py"], 47, '        contrasena_recepcion = "gym1234"'
    )

    zips = [
        escribir_zip("hotel.zip", hotel),
        escribir_zip("hotel-copia.zip", hotel_copia),
        escribir_zip("peligros.zip", {"consola.py": PELIGROS}),
        escribir_zip("limpio.zip", {"propinas.py": LIMPIO}),
        escribir_zip(
            "dependencia.zip",
            {"requirements.txt": DEPENDENCIA_REQUIREMENTS, "inventario.py": DEPENDENCIA_PY},
        ),
        escribir_zip("gimnasio-copia.zip", gimnasio),
        escribir_zip("biblioteca.zip", archivos_del_proyecto(PROYECTOS / "martinez-biblioteca")),
    ]
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            print(f"{z.relative_to(RAIZ).as_posix()}: {len(zf.namelist())} archivos")


if __name__ == "__main__":
    main()
