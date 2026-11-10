"""Caso RF-18: append transformable a comprensión."""


def duplicar(numeros):
    resultado = []
    for numero in numeros:
        resultado.append(numero * 2)  # hallazgo: append en bucle
    return resultado
