"""Tres manejadores deficientes y uno con excepción específica."""


def convertir_entero(texto):
    """Captura cualquier excepción sin indicar el tipo."""
    try:
        return int(texto)
    except:
        return 0


def convertir_decimal(texto):
    """Silencia una excepción genérica."""
    try:
        return float(texto)
    except Exception:
        pass


def dividir(divisor):
    """Silencia otra excepción genérica."""
    try:
        return 10 / divisor
    except Exception:
        pass


def frontera(texto):
    """Captura ValueError y ofrece una respuesta explícita."""
    try:
        return int(texto)
    except ValueError:
        return None


print(convertir_entero("3"), convertir_decimal("2.5"), dividir(2), frontera("x"))
