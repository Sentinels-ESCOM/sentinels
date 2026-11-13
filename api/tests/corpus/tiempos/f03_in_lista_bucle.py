"""Patrón 3: búsqueda 'in' repetida sobre lista en lugar de set."""

import random


# ---------------------------------------------------------------------------
# Entrada fija reproducible
# ---------------------------------------------------------------------------

def entrada():
    """Devuelve un par (candidatos, permitidos) con semilla fija.

    candidatos: lista de 60 000 enteros entre 0 y 9 999.
    permitidos: lista de 500 enteros únicos entre 0 y 9 999.

    El tamaño de 'permitidos' es suficientemente grande para que la
    diferencia O(n) vs O(1) por búsqueda sea apreciable.
    """
    rng = random.Random(99)
    permitidos = rng.sample(range(10_000), 500)   # lista, no set
    candidatos = [rng.randint(0, 9_999) for _ in range(60_000)]
    return candidatos, permitidos


# ---------------------------------------------------------------------------
# Versión original (lenta)
# ---------------------------------------------------------------------------

def filtrar_permitidos_lento(candidatos, permitidos):
    """Conserva los candidatos presentes en la lista de permitidos.

    Hallazgo: 'candidato in permitidos' recorre toda la lista en cada
    iteración. Cuando 'permitidos' tiene n elementos y 'candidatos' tiene
    m elementos, el coste es O(m·n).
    """
    resultado = []
    for candidato in candidatos:
        if candidato in permitidos:   # búsqueda lineal O(n) en cada vuelta
            resultado.append(candidato)
    return resultado


# ---------------------------------------------------------------------------
# Versión optimizada
# ---------------------------------------------------------------------------

def filtrar_permitidos_rapido(candidatos, permitidos):
    """Produce el mismo resultado convirtiendo 'permitidos' a set primero.

    La pertenencia a un set es O(1) amortizado, por lo que el coste total
    pasa de O(m·n) a O(m + n). El resultado es idéntico al de la versión
    lenta porque se conserva el orden de 'candidatos' y la misma condición.
    """
    permitidos_set = set(permitidos)   # conversión única O(n)
    resultado = []
    for candidato in candidatos:
        if candidato in permitidos_set:   # búsqueda O(1) amortizado
            resultado.append(candidato)
    return resultado
