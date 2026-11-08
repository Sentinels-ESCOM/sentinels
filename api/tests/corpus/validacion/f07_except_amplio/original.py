"""Manejo de errores excesivamente amplio."""


def descuento(texto):
    """Convierte porcentaje y limita el valor aceptado."""
    try:
        valor = int(texto)
    except Exception:
        return 0
    return min(max(valor, 0), 100)
