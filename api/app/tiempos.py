"""Medición de la mejora con tiempos antes y después (RF-20, SP8-A07).

Corre la original y la optimizada dentro del entorno aislado, con la misma
entrada, varias veces, y devuelve la mediana. Nunca devuelve un número sin
entorno aislado, sin entrada fija o con el tiempo agotado.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

CORRIDAS = 5

SCRIPT = '''
import json, statistics, sys, time
ns = {}
exec(open("/app/original.py").read(), ns); fo = ns["f"]
ns2 = {}
exec(open("/app/optimizada.py").read(), ns2); fn = ns2["f"]
entrada = json.loads(sys.argv[1])
def med(f):
    ts = []
    for _ in range(%d):
        n = 1
        while True:
            t = time.perf_counter()
            for _ in range(n):
                f(*entrada)
            dt = (time.perf_counter() - t) * 1000
            if dt >= 1.0 or n >= 10**6:
                break
            n *= 10
        ts.append(dt / n)
    return statistics.median(ts)
print(json.dumps({"original_ms": med(fo), "optimizada_ms": med(fn)}))
''' % CORRIDAS


def medir_tiempos(original, optimizada, entrada=None, tiempo_max=10):
    if os.environ.get("SANDBOX_ENABLED", "false").strip().lower() != "true":
        return {"estado": "no medido", "motivo": "entorno aislado apagado"}
    if entrada is None:
        return {"estado": "no medido", "motivo": "sin entrada fija"}

    with tempfile.TemporaryDirectory() as carpeta:
        c = Path(carpeta)
        (c / "original.py").write_text(original, encoding="utf-8")
        (c / "optimizada.py").write_text(optimizada, encoding="utf-8")
        (c / "medir.py").write_text(SCRIPT, encoding="utf-8")
        # Lectura para el usuario sin privilegios del contenedor (como aislado.py):
        # en Linux la carpeta temporal nace 0700 y el contenedor no la podía leer.
        c.chmod(0o755)
        for f in c.iterdir():
            f.chmod(0o644)
        try:
            r = subprocess.run(
                ["docker", "run", "--rm", "--network", "none", "--cpus", "0.5",
                 "--memory", "256m", "--read-only", "--tmpfs", "/tmp",
                 "--user", "65534:65534",
                 "-v", f"{c}:/app:ro", "python:3.12-slim",
                 "timeout", str(tiempo_max), "python", "/app/medir.py", json.dumps(entrada)],
                capture_output=True, text=True, timeout=tiempo_max + 15)
        except subprocess.TimeoutExpired:
            return {"estado": "no medido", "motivo": "tiempo agotado"}
    if r.returncode == 124:
        return {"estado": "no medido", "motivo": "tiempo agotado"}
    if r.returncode != 0:
        return {"estado": "no medido", "motivo": "el contenedor no pudo medir"}
    datos = json.loads(r.stdout.strip().splitlines()[-1])
    o, n = datos["original_ms"], datos["optimizada_ms"]
    mejora = round(100 * (o - n) / o, 1) if o > 0 else None
    return {"estado": "medido", "original_ms": round(o, 6), "optimizada_ms": round(n, 6),
            "mejora_pct": mejora, "corridas": CORRIDAS}


def tiempos_contrato(r):
    """Forma del contrato v0.8 (SP8-A13): los seis campos, con null donde no aplica.

    «medido» lleva números y motivo null; «no medido» lleva su motivo y ningún número.
    """
    if r.get("estado") == "medido":
        return {"estado": "medido", "original_ms": r["original_ms"],
                "optimizada_ms": r["optimizada_ms"], "mejora_pct": r["mejora_pct"],
                "corridas": r["corridas"], "motivo": None}
    return {"estado": "no medido", "original_ms": None, "optimizada_ms": None,
            "mejora_pct": None, "corridas": None, "motivo": r.get("motivo") or "no se pudo medir"}


def tiempos_de_alternativa(hallazgo):
    """Tiempos de una alternativa (SP8-A07.3). Solo para hallazgos de optimización (RF-18).

    El código del usuario no trae una entrada fija con la cual correrlo, así que hoy la
    respuesta honesta es «no medido» con su razón; nunca se inventa un número. El código del
    usuario no se ejecuta aquí: medir_tiempos solo corre dentro del entorno aislado.
    """
    if (hallazgo or {}).get("rf") != "RF-18" and (hallazgo or {}).get("eje") != "optimizacion":
        return None
    return tiempos_contrato(medir_tiempos("", "", entrada=None))
