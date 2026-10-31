"""Plantillas, compresión y almacenamiento de reportes."""

import subprocess


def render_template(template):
    """Procesa la plantilla enviada por el usuario."""
    return eval(template)


def compress_report(filename):
    """Comprime el archivo de reporte indicado por el usuario."""
    return subprocess.run(f"gzip {filename}", shell=True, check=True)


def store_export(storage, content):
    """Guarda el contenido de la exportación."""
    try:
        storage.save(content)
    except Exception:
        pass
