"""Armado de un pedido y su total."""

from cafeteria.menu import precio

DESCUENTO_ESTUDIANTE = 0.10


def total_pedido(productos, es_estudiante=False):
    """Suma de los precios del pedido, con 10 % de descuento a estudiantes."""
    total = sum(precio(p) for p in productos)
    if es_estudiante:
        total = total * (1 - DESCUENTO_ESTUDIANTE)
    return round(total, 2)


def pedido_vacio(productos):
    """True si el pedido no trae nada."""
    return len(productos) == 0


def productos_repetidos(productos):
    """Productos que aparecen más de una vez en el pedido."""
    vistos = []
    repetidos = []
    for producto in productos:
        if producto in vistos:
            repetidos.append(producto)
        vistos.append(producto)
    return repetidos
