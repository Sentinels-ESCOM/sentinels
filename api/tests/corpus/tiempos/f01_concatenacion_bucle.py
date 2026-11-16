"""Patrón 1: concatenación de cadenas en bucle."""

import random


# ---------------------------------------------------------------------------
# Entrada fija reproducible
# ---------------------------------------------------------------------------

def entrada():
    """Devuelve una lista de 400 000 palabras cortas con semilla fija."""
    rng = random.Random(42)
    palabras = [
        "".join(rng.choices("abcdefghij", k=rng.randint(3, 8)))
        for _ in range(400_000)
    ]
    return palabras


# ---------------------------------------------------------------------------
# Versión original (lenta)
# ---------------------------------------------------------------------------

def construir_csv_lento(palabras):
    """Construye una cadena CSV con las palabras recibidas.

    Hallazgo: concatenación mediante += en cada iteración del bucle.
    Cada concatenación crea un nuevo objeto str, lo que eleva el costo
    a O(n²) en memoria y tiempo para listas largas.
    """
    resultado = ""
    for palabra in palabras:
        if resultado:
            resultado += ","  # coste creciente: cada += copia toda la cadena
        resultado += palabra
    return resultado


# ---------------------------------------------------------------------------
# Versión optimizada
# ---------------------------------------------------------------------------

def construir_csv_rapido(palabras):
    """Construye la misma cadena CSV usando str.join.

    str.join recorre la lista una sola vez y concatena en un único paso,
    evitando copias intermedias. Produce exactamente el mismo resultado.
    """
    return ",".join(palabras)
