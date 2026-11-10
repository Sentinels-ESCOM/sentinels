"""Transformación con append repetido."""


def cuadrados(enteros):
    """Calcula cuadrados de los números no negativos."""
    resultado = []
    for entero in enteros:
        if entero >= 0:
            resultado.append(entero * entero)
    return resultado
