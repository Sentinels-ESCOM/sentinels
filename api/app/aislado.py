"""Ejecución aislada de archivos del corpus (RNF-01, SP6-A09).

El archivo nunca se ejecuta fuera del contenedor. Solo se llama a Docker cuando
SANDBOX_ENABLED vale exactamente "true"; si falta o tiene cualquier otro valor,
responde sin llamar a Docker (instrucciones §5.1.2, ADR-0003).
"""
import os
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


def ejecutar_pruebas(archivos, archivo_pruebas, tiempo_max=10):
    """Ejecuta pruebas en contenedor aislado (SP7-A03.1, SP7-A06.2).

    Retorna diccionario con:
      - 'estado': 'ok', 'error', 'tiempo agotado' o 'entorno aislado apagado'
      - 'pasan': lista con nombres de pruebas que pasaron
      - 'fallan': lista con nombres de pruebas que fallaron
      - 'codigo_salida': exit code de pytest (0=ok, 1=fallos, etc.)
    """
    if os.environ.get("SANDBOX_ENABLED", "false").strip().lower() != "true":
        return {"estado": "entorno aislado apagado"}

    nombre = f"sentinels-pytest-{uuid.uuid4().hex[:12]}"
    with tempfile.TemporaryDirectory() as carpeta:
        directorio = Path(carpeta)

        # Copiar archivos del proyecto
        if isinstance(archivos, dict):
            for rel_path, contenido in archivos.items():
                dest = directorio / rel_path
                dest.parent.mkdir(parents=True, exist_ok=True)
                if isinstance(contenido, str):
                    dest.write_text(contenido, encoding="utf-8")
                else:
                    dest.write_bytes(contenido)
        elif isinstance(archivos, (str, Path)) and Path(archivos).is_dir():
            for p in Path(archivos).rglob("*"):
                if p.is_file():
                    dest = directorio / p.relative_to(archivos)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(p.read_bytes())

        # Escribir archivo de pruebas
        test_file = directorio / "test_generado.py"
        if isinstance(archivo_pruebas, (str, Path)) and Path(archivo_pruebas).is_file():
            test_file.write_bytes(Path(archivo_pruebas).read_bytes())
        else:
            test_file.write_text(str(archivo_pruebas), encoding="utf-8")

        try:
            r = subprocess.run(
                ["docker", "run", "--rm", "--name", nombre,
                 "--network", "none", "--cpus", "0.5", "--memory", "128m",
                 "--pids-limit", "64", "--read-only", "--tmpfs", "/tmp",
                 "--user", "65534:65534",
                 "-v", f"{directorio}:/app:ro",
                 "-w", "/app",
                 IMAGEN, "timeout", str(tiempo_max), "python", "-m", "pytest", "-v", "--tb=short", "test_generado.py"],
                capture_output=True, text=True, timeout=tiempo_max + 10,
            )

            if r.returncode == 124:
                return {
                    "estado": "tiempo agotado",
                    "pasan": [],
                    "fallan": [],
                    "codigo_salida": 124,
                }

            salida_combinada = f"{r.stdout}\n{r.stderr}"
            pasan: list[str] = []
            fallan: list[str] = []

            for linea in salida_combinada.splitlines():
                linea_clean = linea.strip()
                if " PASSED" in linea_clean:
                    partes = linea_clean.split("::")
                    if len(partes) >= 2:
                        test_nombre = partes[-1].replace(" PASSED", "").strip().split()[0]
                        pasan.append(test_nombre)
                elif " FAILED" in linea_clean or " ERROR" in linea_clean:
                    partes = linea_clean.split("::")
                    if len(partes) >= 2:
                        test_nombre = partes[-1].replace(" FAILED", "").replace(" ERROR", "").strip().split()[0]
                        fallan.append(test_nombre)

            estado = "ok" if r.returncode == 0 else "error"
            return {
                "estado": estado,
                "pasan": pasan,
                "fallan": fallan,
                "codigo_salida": r.returncode,
                "salida": r.stdout[-2000:],
                "error": r.stderr[-2000:],
            }
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)
            return {
                "estado": "tiempo agotado",
                "pasan": [],
                "fallan": [],
                "codigo_salida": 124,
            }
        except Exception as exc:
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)
            return {
                "estado": "error",
                "pasan": [],
                "fallan": [],
                "codigo_salida": -1,
                "error": str(exc),
            }
        finally:
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)
