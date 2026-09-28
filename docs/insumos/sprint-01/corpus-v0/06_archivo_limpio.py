"""Archivo de prueba sin defectos sembrados.

Sirve para medir falsos positivos: ninguna regla del corpus deberia
producir un hallazgo aqui.
"""

import os

MAX_INTENTOS = 3
TIEMPO_ESPERA_SEGUNDOS = 10


class Rectangulo:
    """Representa un rectangulo y calcula sus propiedades geometricas."""

    def __init__(self, base, altura):
        """Guarda las medidas del rectangulo."""
        self.base = base
        self.altura = altura

    def area(self):
        """Regresa el area del rectangulo."""
        return self.base * self.altura

    def perimetro(self):
        """Regresa el perimetro del rectangulo."""
        return 2 * (self.base + self.altura)


def obtener_variable_entorno(nombre_variable, valor_por_defecto=None):
    """Lee una variable de entorno de forma segura, sin exponer secretos."""
    return os.environ.get(nombre_variable, valor_por_defecto)


def calcular_promedio(numeros):
    """Calcula el promedio de una lista de numeros."""
    if not numeros:
        return 0
    return sum(numeros) / len(numeros)
