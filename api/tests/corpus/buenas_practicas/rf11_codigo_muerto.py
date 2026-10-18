"""Dos funciones sin llamadas y un par de bloques duplicados."""


def funcion_olvidada():
    """Esta función nunca se llama dentro del corpus."""
    return "olvidada"


def otra_sin_uso(numero):
    """Esta función tampoco tiene llamadas."""
    return numero + 1


def preparar_a(valor):
    """Transforma el valor con un bloque repetido de seis líneas."""
    total = valor + 1
    total *= 2
    total -= 3
    total /= 4
    total += 5
    return total


def preparar_b(valor):
    """Repite exactamente las seis instrucciones de preparar_a."""
    total = valor + 1
    total *= 2
    total -= 3
    total /= 4
    total += 5
    return total


def frontera_llamada(valor):
    """Esta función sí se llama y no es código muerto."""
    return abs(valor)


print(preparar_a(8), preparar_b(12), frontera_llamada(-3))
