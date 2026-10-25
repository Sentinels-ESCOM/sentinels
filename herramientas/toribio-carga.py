"""Pruebas de estrés y de carga contra el servicio desplegado (SP5-A12, RNF-02 y RNF-11).

Autora: Alma Jessica Toribio Segura. Se mide, no se optimiza.

El token NUNCA se escribe en este archivo ni en el reporte: se lee de la variable de entorno
SENTINELS_TOKEN (el access_token de la sesión de Supabase de una cuenta de prueba).

Comandos (desde la raíz del repo):

    python herramientas/toribio-carga.py generar            # arma los zips en herramientas/carga-tmp/
    python herramientas/toribio-carga.py crear referencia   # crea un proyecto y sube el zip de referencia
    python herramientas/toribio-carga.py crear limite       # crea un proyecto y sube el zip en el límite
    python herramientas/toribio-carga.py crear excedido     # 201 archivos: debe rechazarse con mensaje
    python herramientas/toribio-carga.py simultaneos <id>   # A12.1: 5 análisis al mismo tiempo
    python herramientas/toribio-carga.py uno <id>           # A12.2 / A12.3: un análisis cronometrado

Variables de entorno:
    SENTINELS_TOKEN  (obligatoria para todo menos "generar")
    SENTINELS_API    (opcional; por omisión https://sentinels-gaa7.onrender.com)

El código generado solo se escribe como texto dentro de un zip: aquí no se ejecuta nada, y la API
tampoco lo ejecuta (lo lee con ast y ruff).
"""

from __future__ import annotations

import asyncio
import io
import os
import random
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path

import httpx

API = os.getenv("SENTINELS_API", "https://sentinels-gaa7.onrender.com").rstrip("/")
CARPETA = Path(__file__).resolve().parent / "carga-tmp"
LIMITE_SEGUNDOS = 90  # A12.1: se marca si algún análisis pasa de 90 s
ESPERA_MAXIMA = 900  # tope del cliente: el proyecto en el límite puede tardar varios minutos

# Límites del ADR-0006 (los mismos valores por omisión que app/ingesta/validacion.py)
MAX_ZIP = 5 * 1024 * 1024
MAX_ARCHIVOS = 200
MAX_DESCOMPRIMIDO = 20 * 1024 * 1024
OBJETIVO_ZIP = int(MAX_ZIP * 0.95)  # ~4.75 MB: en el límite, sin pasarse


# ---------------------------------------------------------------- generación de proyectos
def _modulo_referencia(i: int, lineas_objetivo: int) -> str:
    """Un módulo con código realista y algunos detalles que el motor debe señalar."""
    partes = [
        f'"""Módulo {i} del proyecto de referencia de carga."""',
        "",
        "import os",
        "import json",
        "from datetime import datetime",
        "",
        "",
    ]
    f = 0
    while len("\n".join(partes).splitlines()) < lineas_objetivo:
        partes += [
            f"def procesar_{i}_{f}(datos, opciones=[]):",
            f'    """Procesa el lote {f} del módulo {i}."""',
            "    resultado = []",
            "    for indice, valor in enumerate(datos):",
            "        if valor is None:",
            "            continue",
            "        try:",
            "            resultado.append(json.dumps({'i': indice, 'v': valor}))",
            "        except:",
            "            pass",
            "    if len(resultado) == 0:",
            "        return None",
            "    return {'total': len(resultado), 'hora': str(datetime.now())}",
            "",
            "",
            f"class Servicio{i}_{f}:",
            "    def __init__(self, nombre):",
            "        self.nombre = nombre",
            "        self.ruta = os.path.join('datos', nombre)",
            "",
            "    def describir(self):",
            "        return 'Servicio ' + self.nombre + ' en ' + self.ruta",
            "",
            "",
        ]
        f += 1
    return "\n".join(partes) + "\n"


def _modulo_relleno(i: int, rng: random.Random, lineas: int) -> str:
    """Código válido con cadenas aleatorias, para que el zip pese de verdad (no se comprime tanto)."""
    filas = [f'"""Módulo {i} del proyecto en el límite del ADR-0006."""', ""]
    for n in range(lineas):
        if n % 25 == 0:
            filas += ["", "", f"def bloque_{i}_{n}():", f'    """Bloque {n}."""', "    valores = ["]
        filas.append(f'        "{rng.getrandbits(256):064x}",')
        if n % 25 == 24 or n == lineas - 1:
            filas += ["    ]", "    return valores"]
    return "\n".join(filas) + "\n"


def _zip(archivos: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for ruta, contenido in archivos.items():
            zf.writestr(ruta, contenido)
    return buffer.getvalue()


def proyecto_referencia() -> dict[str, str]:
    """RNF-02: hasta 50 archivos o 5,000 líneas. Se arma con 50 archivos de ~100 líneas."""
    archivos = {f"referencia/modulo_{i:02d}.py": _modulo_referencia(i, 100) for i in range(49)}
    archivos["referencia/__init__.py"] = '"""Proyecto de referencia para SP5-A12."""\n'
    return archivos


def proyecto_limite(cantidad: int = MAX_ARCHIVOS) -> tuple[dict[str, str], bytes]:
    """200 archivos .py y un zip de ~4.75 MB, sin pasar 20 MB descomprimidos ni la razón 100:1."""
    bajo, alto, mejor = 10, 4000, None
    while bajo <= alto:  # búsqueda binaria de las líneas por archivo
        medio = (bajo + alto) // 2
        rng = random.Random(2026)
        archivos = {
            f"limite/paquete_{i // 20:02d}/modulo_{i:03d}.py": _modulo_relleno(i, rng, medio)
            for i in range(cantidad)
        }
        datos = _zip(archivos)
        descomprimido = sum(len(c.encode()) for c in archivos.values())
        if len(datos) <= OBJETIVO_ZIP and descomprimido <= MAX_DESCOMPRIMIDO:
            mejor = (archivos, datos)
            bajo = medio + 1
        else:
            alto = medio - 1
    assert mejor is not None
    return mejor


def generar() -> None:
    CARPETA.mkdir(exist_ok=True)
    (CARPETA / ".gitignore").write_text("*\n")  # los zips de prueba no se suben al repo
    print("Generando proyectos (tarda ~30 s, no lo interrumpas)...", flush=True)
    ref = proyecto_referencia()
    limite, datos_limite = proyecto_limite()
    # El excedido es el mismo del límite con un archivo de más (201): debe rechazarse.
    excedido = {**limite, "limite/extra.py": '"""Archivo 201."""\n'}
    datos_excedido = _zip(excedido)
    print("Listo.\n", flush=True)
    salidas = {
        "referencia": (ref, _zip(ref)),
        "limite": (limite, datos_limite),
        "excedido": (excedido, datos_excedido),
    }
    print("| Proyecto | Archivos | Líneas | Zip | Descomprimido | Razón |")
    print("|---|---|---|---|---|---|")
    for nombre, (archivos, datos) in salidas.items():
        (CARPETA / f"{nombre}.zip").write_bytes(datos)
        lineas = sum(c.count("\n") for c in archivos.values())
        desc = sum(len(c.encode()) for c in archivos.values())
        print(
            f"| {nombre} | {len(archivos)} | {lineas:,} | {len(datos) / 1048576:.2f} MB "
            f"| {desc / 1048576:.2f} MB | {desc / len(datos):.1f}:1 |"
        )
    print(f"\nZips en {CARPETA}")


# ---------------------------------------------------------------- llamadas a la API
def _encabezados() -> dict[str, str]:
    token = os.getenv("SENTINELS_TOKEN")
    if not token:
        sys.exit("Falta la variable de entorno SENTINELS_TOKEN (no la pegues en el script).")
    return {"Authorization": f"Bearer {token}"}


def _hora() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _motivo(r: httpx.Response) -> str:
    try:
        detalle = r.json().get("detail", "")
    except ValueError:
        detalle = r.text[:120]
    return str(detalle)[:120]


def crear(tipo: str) -> None:
    ruta = CARPETA / f"{tipo}.zip"
    if not ruta.exists():
        sys.exit(f"No existe {ruta}. Corre primero: python herramientas/toribio-carga.py generar")
    with httpx.Client(base_url=API, headers=_encabezados(), timeout=ESPERA_MAXIMA) as cliente:
        r = cliente.post("/proyectos", json={"nombre": f"carga-{tipo}-{datetime.now():%H%M}"})
        if r.status_code == 401:
            sys.exit("401: el token venció (dura ~1 h). Saca uno nuevo y vuelve a cargarlo.")
        r.raise_for_status()
        pid = r.json()["id"]
        print(f"[{_hora()}] Proyecto creado: {pid}")
        t0 = time.perf_counter()
        r = cliente.post(
            f"/proyectos/{pid}/zip",
            files={"archivo": (f"{tipo}.zip", ruta.read_bytes(), "application/zip")},
        )
        dt = time.perf_counter() - t0
        if r.status_code == 200:
            print(f"[{_hora()}] Zip aceptado en {dt:.1f} s: {len(r.json()['archivos'])} archivos")
        else:
            print(f"[{_hora()}] Zip rechazado ({r.status_code}) en {dt:.1f} s: {_motivo(r)}")
        salud = cliente.get("/health")
        print(f"[{_hora()}] /health después de subir: {salud.status_code}")


async def _un_analisis(cliente: httpx.AsyncClient, pid: str, n: int) -> dict:
    inicio = _hora()
    t0 = time.perf_counter()
    try:
        r = await cliente.post(f"/proyectos/{pid}/analisis")
        estado = r.status_code
        detalle = (
            f"{r.json().get('total', '?')} hallazgos" if estado == 201 else _motivo(r)
        )
    except httpx.HTTPError as error:
        estado, detalle = "error", type(error).__name__
    return {"n": n, "inicio": inicio, "seg": time.perf_counter() - t0, "estado": estado,
            "detalle": detalle}


async def _varios(pid: str, cuantos: int) -> list[dict]:
    async with httpx.AsyncClient(
        base_url=API, headers=_encabezados(), timeout=ESPERA_MAXIMA
    ) as cliente:
        return await asyncio.gather(*(_un_analisis(cliente, pid, n + 1) for n in range(cuantos)))


def _tabla(resultados: list[dict]) -> None:
    print("| # | Inicio | Tiempo (s) | Estado | > 90 s | Detalle |")
    print("|---|---|---|---|---|---|")
    for r in resultados:
        pasa = "sí" if r["seg"] > LIMITE_SEGUNDOS else "no"
        print(f"| {r['n']} | {r['inicio']} | {r['seg']:.1f} | {r['estado']} | {pasa} "
              f"| {r['detalle']} |")


def simultaneos(pid: str, cuantos: int = 5) -> None:
    print(f"[{_hora()}] Lanzando {cuantos} análisis simultáneos contra {API}\n")
    t0 = time.perf_counter()
    resultados = asyncio.run(_varios(pid, cuantos))
    _tabla(resultados)
    tiempos = [r["seg"] for r in resultados]
    print(f"\nTotal de pared: {time.perf_counter() - t0:.1f} s · mínimo {min(tiempos):.1f} s · "
          f"máximo {max(tiempos):.1f} s · promedio {sum(tiempos) / len(tiempos):.1f} s")


def uno(pid: str) -> None:
    print(f"[{_hora()}] Un análisis contra {API}\n")
    _tabla(asyncio.run(_varios(pid, 1)))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["generar"]:
        generar()
    elif len(args) == 2 and args[0] == "crear" and args[1] in ("referencia", "limite", "excedido"):
        crear(args[1])
    elif len(args) == 2 and args[0] == "simultaneos":
        simultaneos(args[1])
    elif len(args) == 2 and args[0] == "uno":
        uno(args[1])
    else:
        print(__doc__)
        sys.exit(1)
