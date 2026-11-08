"""Caso RF-18: recorrido indexado."""


def enumerar(valores):
    total = 0
    for indice in range(len(valores)):  # hallazgo: range(len(...))
        total += indice
    return total