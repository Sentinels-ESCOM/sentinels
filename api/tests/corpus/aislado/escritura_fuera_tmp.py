"""Caso intencional de intento de escritura fuera de /tmp.

Resultado esperado:
    La escritura falla por tratarse de un sistema de archivos de solo lectura
    o por falta de privilegios (PermissionError / OSError: Read-only file system).
    El archivo no queda creado en la raíz ni en ningún punto fuera de /tmp.
"""

from pathlib import Path


Path("/sentinels-prueba-fuera-tmp.txt").write_text("no debe escribirse\n", encoding="utf-8")

