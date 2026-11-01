"""Ejecución aislada de archivos del corpus (RNF-01, SP6-A09).

El archivo nunca se ejecuta fuera del contenedor. Con SANDBOX_ENABLED=false
responde sin llamar a Docker.
"""
import os
import subprocess
import tempfile
import uuid
from pathlib import Path

IMAGEN = "python:3.12-slim"


def ejecutar_aislado(archivo, tiempo_max):
    if os.environ.get("SANDBOX_ENABLED", "true").lower() == "false":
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