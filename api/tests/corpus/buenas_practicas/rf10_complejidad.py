"""Tres funciones superan el máximo de cuatro niveles de anidamiento."""


def validar_positivo(valor):
    """Contiene cinco niveles de condicionales."""
    if valor > 0:
        if valor > 1:
            if valor > 2:
                if valor > 3:
                    if valor > 4:
                        return True
    return False


def validar_negativo(valor):
    """Contiene cinco niveles de condicionales."""
    if valor < 0:
        if valor < -1:
            if valor < -2:
                if valor < -3:
                    if valor < -4:
                        return -1
    return 0


def validar_texto(texto):
    """Contiene cinco niveles de condicionales."""
    if texto:
        if texto.startswith("a"):
            if texto.endswith("z"):
                if len(texto) > 2:
                    if texto.isalpha():
                        return texto.upper()
    return ""


def frontera(valor):
    """Contiene exactamente cuatro niveles, permitidos por RF-10."""
    if valor != 0:
        if valor != 1:
            if valor != 2:
                if valor != 3:
                    return valor
    return None


print(validar_positivo(5), validar_negativo(-5), validar_texto("abz"), frontera(4))
