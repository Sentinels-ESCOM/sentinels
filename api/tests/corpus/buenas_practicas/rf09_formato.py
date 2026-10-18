"""Tres defectos de formato y uso de símbolos."""

import os


def describir(nombre):
    """Devuelve un texto y contiene una variable local sin uso."""
    temporal = 7
    return f"Cliente: {nombre}"


def mensaje_extenso():
    """Devuelve una cadena en una línea deliberadamente demasiado larga."""
    return "Este mensaje contiene suficientes caracteres para superar el límite de noventa y nueve caracteres establecido para el corpus de buenas prácticas."


# Frontera: la siguiente línea mide exactamente 99 caracteres.
# 1234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567
print(describir("Ana"), mensaje_extenso())
