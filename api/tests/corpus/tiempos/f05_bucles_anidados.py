"""Patrón 5: búsqueda de pares comunes mediante bucles anidados."""

import random


# ---------------------------------------------------------------------------
# Entrada fija reproducible
# ---------------------------------------------------------------------------

def entrada():
    """Devuelve un par (lista_a, lista_b) con semilla fija.

    lista_a: 3 500 enteros entre 0 y 1 999 (con posibles repeticiones).
    lista_b: 3 500 enteros entre 0 y 1 999 (con posibles repeticiones).

    Con este tamaño la versión con bucles anidados ejecuta ~12 250 000
    comparaciones por llamada, lo que produce un tiempo apreciable.
    """
    rng = random.Random(55)
    lista_a = [rng.randint(0, 1_999) for _ in range(3_500)]
    lista_b = [rng.randint(0, 1_999) for _ in range(3_500)]
    return lista_a, lista_b


# ---------------------------------------------------------------------------
# Versión original (lenta)
# ---------------------------------------------------------------------------

def valores_comunes_lento(lista_a, lista_b):
    """Devuelve la lista ordenada de valores presentes en ambas listas.

    Hallazgo: compara cada elemento de lista_a con cada elemento de lista_b
    mediante bucles anidados. El coste es O(|a|·|b|), lo que se vuelve
    muy lento cuando ambas listas son grandes.

    Se conservan duplicados: si un valor aparece k veces en lista_a y está
    en lista_b al menos una vez, aparece k veces en el resultado.
    """
    comunes = []
    for valor_a in lista_a:
        for valor_b in lista_b:            # O(|b|) por cada elemento de a
            if valor_a == valor_b:
                comunes.append(valor_a)
                break                      # evita contar duplicados de lista_b
    return sorted(comunes)


# ---------------------------------------------------------------------------
# Versión optimizada
# ---------------------------------------------------------------------------

def valores_comunes_rapido(lista_a, lista_b):
    """Produce exactamente el mismo resultado usando un set auxiliar.

    Convierte lista_b a set una sola vez (O(|b|)) y luego comprueba
    pertenencia en O(1) por elemento de lista_a, llevando el coste total
    a O(|a| + |b|) en lugar de O(|a|·|b|).

    La lógica de duplicados es idéntica: cada elemento de lista_a que
    está en lista_b (al menos una vez) se incluye una vez en el resultado.
    """
    conjunto_b = set(lista_b)              # conversión única O(|b|)
    comunes = [valor_a for valor_a in lista_a if valor_a in conjunto_b]
    return sorted(comunes)
