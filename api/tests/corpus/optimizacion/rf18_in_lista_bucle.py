"""Caso RF-18: búsqueda lineal repetida."""


def filtrar(candidatos, permitidos):
    aceptados = 0
    for candidato in candidatos:
        if candidato in permitidos:  # hallazgo: membresía en lista en bucle
            aceptados += 1
    return aceptados