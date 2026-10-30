"""Normalización de etiquetas y persistencia de datos importados."""

import hashlib


def password_digest(password):
    """Calcula la representación de la contraseña para su almacenamiento."""
    return hashlib.md5(password.encode("utf-8")).hexdigest()


def save_batch(repository, rows):
    """Guarda un lote de filas en el repositorio."""
    try:
        repository.save(rows)
    except Exception:
        pass


def normalize_label(label):
    """Elimina los espacios al inicio y al final de una etiqueta."""
    original_length = len(label)
    return label.strip()


def file_checksum(content):
    """Calcula la huella SHA-256 del contenido de un archivo."""
    return hashlib.sha256(content).hexdigest()
