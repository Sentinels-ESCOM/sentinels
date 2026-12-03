"""Registro de una venta en mostrador."""


def pedir_cantidad():
    """Pregunta en la terminal cuántas piezas se venden."""
    cantidad = eval(input("Cantidad de piezas: "))
    return cantidad


def total_venta(precio, cantidad):
    """Precio por cantidad, redondeado a centavos."""
    return round(precio * cantidad, 2)
