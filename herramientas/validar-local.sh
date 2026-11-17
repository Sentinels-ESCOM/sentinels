#!/usr/bin/env bash
# SP8-A09.1 · Validación local de alternativas con Docker.
# Corre, para cada función del corpus de Mariana (api/tests/corpus/validacion):
#   - la corrección correcta (debe CONSERVAR el comportamiento: pasan las pruebas)
#   - la corrección saboteada (debe ROMPER: al menos una prueba falla)
# No modifica el corpus: aplica cada parche sobre una copia temporal.
# Uso:  SANDBOX_ENABLED=true ./herramientas/validar-local.sh
set -euo pipefail

if [[ "${SANDBOX_ENABLED:-}" != "true" ]]; then
  echo "Falta SANDBOX_ENABLED=true. Ejemplo: SANDBOX_ENABLED=true ./herramientas/validar-local.sh" >&2
  exit 1
fi
if ! docker info >/dev/null 2>&1; then
  echo "Docker no responde. Abre Docker Desktop y vuelve a intentar." >&2
  exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/api"

python3 - "$ROOT" << 'PYEOF'
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "api"))
from app.aislado import ejecutar_pruebas

CORPUS = ROOT / "api/tests/corpus/validacion"
for carpeta in sorted(CORPUS.glob("f*")):
    prueba = carpeta / "test_original.py"
    if not prueba.exists():
        print(f"{carpeta.name}: sin pruebas (A06 las genera); se omite")
        continue
    for variante in ("correcta", "saboteada"):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copy(carpeta / "original.py", tmp / "original.py")
            aplicado = subprocess.run(
                ["patch", "-p1", "-i", str(carpeta / f"{variante}.diff")],
                cwd=tmp, capture_output=True, text=True)
            if aplicado.returncode != 0:
                print(f"{carpeta.name} {variante}: el parche no se pudo aplicar")
                continue
            res = ejecutar_pruebas([str(tmp / "original.py")], str(prueba), 30)
        estado = res.get("estado")
        if variante == "correcta":
            veredicto = "conserva" if estado == "pasan" else f"no conserva ({estado})"
        else:
            veredicto = (f"rompe {res.get('fallan', 0)}" if estado == "fallan"
                         else f"no se pudo validar ({estado})")
        print(f"{carpeta.name} {variante}: {veredicto}  nombres_fallidos={res.get('nombres_fallidos', [])}")
PYEOF
