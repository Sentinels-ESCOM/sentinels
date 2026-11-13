"""Patrón 2: recorrido con range(len(x)) en lugar de enumerate."""

import random


# ---------------------------------------------------------------------------
# Entrada fija reproducible
# ---------------------------------------------------------------------------

def entrada():
    """Devuelve una lista de 400 000 enteros generados con semilla fija."""
    rng = random.Random(7)
    return [rng.randint(1, 1_000) for _ in range(400_000)]


# ---------------------------------------------------------------------------
# Versión original (lenta)
# ---------------------------------------------------------------------------

def etiquetar_posiciones_lento(valores):
    """Etiqueta cada valor con su índice de base 1.

    Hallazgo: uso de range(len(valores)) para acceder a índices y luego
    al elemento mediante valores[indice]. Este patrón es redundante y
    menos legible cuando sólo se necesita el índice junto al valor;
    además introduce una indirección innecesaria en cada iteración.

    Devuelve una lista de cadenas con el formato 'posición: valor'.
    """
    etiquetas = []
    for indice in range(len(valores)):          # range(len(...)) innecesario
        etiquetas.append(f"{indice + 1}: {valores[indice]}")
    return etiquetas


# ---------------------------------------------------------------------------
# Versión optimizada
# ---------------------------------------------------------------------------

def etiquetar_posiciones_rapido(valores):
    """Produce la misma lista de etiquetas usando enumerate.

    enumerate entrega directamente el par (índice, valor) sin calcular
    la longitud ni acceder por índice en cada vuelta. Más legible e idiomático.
    """
    etiquetas = []
    for indice, valor in enumerate(valores, start=1):
        etiquetas.append(f"{indice}: {valor}")
    return etiquetas
