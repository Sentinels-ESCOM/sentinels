"""Patrón 4: construcción de lista con append en bucle."""

import random


# ---------------------------------------------------------------------------
# Entrada fija reproducible
# ---------------------------------------------------------------------------

def entrada():
    """Devuelve una lista de 2 000 000 enteros generados con semilla fija."""
    rng = random.Random(13)
    return [rng.randint(-500, 500) for _ in range(2_000_000)]


# ---------------------------------------------------------------------------
# Versión original (lenta)
# ---------------------------------------------------------------------------

def cuadrados_positivos_lento(enteros):
    """Calcula cuadrados de los enteros no negativos.

    Hallazgo: se usa resultado.append(…) dentro de un bucle for para
    construir la lista de salida. Cada llamada a append tiene un pequeño
    coste de invocación; para listas grandes el acumulado es notable
    comparado con una comprensión de lista, que Python optimiza
    internamente.
    """
    resultado = []
    for entero in enteros:
        if entero >= 0:
            resultado.append(entero * entero)   # append iterativo
    return resultado


# ---------------------------------------------------------------------------
# Versión optimizada
# ---------------------------------------------------------------------------

def cuadrados_positivos_rapido(enteros):
    """Produce la misma lista mediante comprensión de lista.

    La comprensión de lista utiliza el bytecode LIST_APPEND que Python
    optimiza de forma especial, evitando la búsqueda del atributo 'append'
    en cada iteración y reduciendo el overhead de llamadas de función.
    El resultado es exactamente el mismo.
    """
    return [entero * entero for entero in enteros if entero >= 0]
