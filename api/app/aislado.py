"""Ejecución aislada de archivos del corpus (RNF-01, SP6-A09).

El archivo nunca se ejecuta fuera del contenedor. Solo se llama a Docker cuando
SANDBOX_ENABLED vale exactamente "true"; si falta o tiene cualquier otro valor,
responde sin llamar a Docker (instrucciones §5.1.2, ADR-0003).
"""
import os
import re
import subprocess
import tempfile
import uuid
from pathlib import Path

IMAGEN = "python:3.12-slim"


def ejecutar_aislado(archivo, tiempo_max):
    if os.environ.get("SANDBOX_ENABLED", "false").strip().lower() != "true":
        return {"estado": "entorno aislado apagado"}

    origen = Path(archivo).resolve()
    nombre = f"sentinels-aislado-{uuid.uuid4().hex[:12]}"
    with tempfile.TemporaryDirectory() as carpeta:
        destino = Path(carpeta) / "caso.py"
        destino.write_bytes(origen.read_bytes())
        try:
            r = subprocess.run(
                ["docker", "run", "--rm", "--name", nombre,
                 "--network", "none", "--cpus", "0.5", "--memory", "128m",
                 "--pids-limit", "64", "--read-only", "--tmpfs", "/tmp",
                 "--user", "65534:65534",
                 "-v", f"{destino}:/app/caso.py:ro",
                 IMAGEN, "timeout", str(tiempo_max), "python", "/app/caso.py"],
                capture_output=True, text=True, timeout=tiempo_max + 10,
            )
            if r.returncode == 124:
                return {"estado": "tiempo agotado"}
            return {"estado": "ok" if r.returncode == 0 else "error",
                    "salida": r.stdout[-2000:], "error": r.stderr[-2000:]}
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)
            return {"estado": "tiempo agotado"}
        finally:
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)

IMAGEN_PRUEBAS = "sentinels-pytest"


def _contar(salida, palabra):
    m = re.search(rf"(\d+) {palabra}", salida)
    return int(m.group(1)) if m else 0


def ejecutar_pruebas(archivos, archivo_pruebas, tiempo_max):
    """Corre pytest sobre el código en un contenedor sin red (SP7-A03.1).

    archivos: rutas de los archivos del proyecto a probar.
    archivo_pruebas: ruta del archivo de pytest que los prueba.
    Nunca reporta «pasan» si el contenedor no arrancó.
    """
    if os.environ.get("SANDBOX_ENABLED", "false").strip().lower() != "true":
        return {"estado": "entorno aislado apagado"}

    nombre = f"sentinels-pruebas-{uuid.uuid4().hex[:12]}"
    with tempfile.TemporaryDirectory() as carpeta:
        proyecto = Path(carpeta) / "proyecto"
        proyecto.mkdir()
        for ruta in archivos:
            origen = Path(ruta).resolve()
            (proyecto / origen.name).write_bytes(origen.read_bytes())
        prueba = Path(archivo_pruebas).resolve()
        (proyecto / prueba.name).write_bytes(prueba.read_bytes())
        proyecto.chmod(0o755)
        for f in proyecto.iterdir():
            f.chmod(0o644)

        cmd = [
            "docker", "run", "--rm", "--name", nombre,
            "--network", "none", "--cpus", "0.5", "--memory", "256m",
            "--pids-limit", "64", "--read-only", "--tmpfs", "/tmp",
            "--user", "65534:65534",
            "-e", "PYTHONDONTWRITEBYTECODE=1",
            "-v", f"{proyecto}:/app:ro",
            IMAGEN_PRUEBAS, "timeout", str(tiempo_max),
            "python", "-m", "pytest", "-q", "-rfE", "-p", "no:cacheprovider",
            f"/app/{prueba.name}",
        ]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=tiempo_max + 15)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)
            return {"estado": "tiempo agotado", "pasan": 0, "fallan": 0,
                    "nombres_fallidos": [], "codigo": None}
        finally:
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)

    salida = (r.stdout or "") + (r.stderr or "")
    pasan = _contar(salida, "passed")
    fallan = _contar(salida, "failed")
    nombres = re.findall(r"^FAILED (\S+)", salida, re.M)

    if r.returncode == 124:
        estado = "tiempo agotado"
    elif r.returncode in (125, 126, 127):
        estado = "no se pudo validar: el contenedor no arrancó"
    elif r.returncode == 0 and pasan > 0 and fallan == 0:
        estado = "pasan"
    elif r.returncode == 1 and fallan > 0:
        estado = "fallan"
    elif r.returncode == 5:
        estado = "sin pruebas"
    else:
        estado = "error"
    return {"estado": estado, "pasan": pasan, "fallan": fallan,
            "nombres_fallidos": nombres, "codigo": r.returncode}
