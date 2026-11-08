"""Caso RF-18: concatenación repetida."""


def mensaje(palabras):
    resultado = ""
    for palabra in palabras:
        resultado += palabra + " "  # hallazgo: concatenación en bucle
    return resultado.strip()
