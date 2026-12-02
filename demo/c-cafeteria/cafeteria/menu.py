"""El menú y sus precios en pesos."""

MENU = {
    "cafe": 18.0,
    "te": 12.0,
    "galleta": 6.5,
    "chilaquiles": 45.0,
    "agua": 9.0,
}


def precio(producto):
    """Precio de un producto del menú; error si no existe."""
    if producto not in MENU:
        raise KeyError(f"El producto {producto} no está en el menú")
    return MENU[producto]
