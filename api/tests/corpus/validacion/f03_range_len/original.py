"""Recorrido indexado evitable."""


def con_indices(productos):
    """Etiqueta cada producto con su posición visible."""
    salida = []
    for indice in range(len(productos)):
        salida.append(f"{indice + 1}: {productos[indice]}")
    return salida
