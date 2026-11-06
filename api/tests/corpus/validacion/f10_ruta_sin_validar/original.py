"""Construcción de ruta sin contener el directorio base."""


def ruta_de_adjunto(base, nombre):
    """Devuelve la ruta solicitada dentro de adjuntos."""
    return base / "adjuntos" / nombre
