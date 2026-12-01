import math


class Circulo:

    def __init__(self, radio):
        self.radio = radio

    def area(self):
        return math.pi * (self.radio ** 2)

    def perimetro(self):
        return 2 * math.pi * self.radio


def convertir_celsius_a_fahrenheit(grados_celsius):
    return (grados_celsius * 9 / 5) + 32


def es_numero_primo(numero):
    if numero < 2:
        return False
    for divisor in range(2, int(numero ** 0.5) + 1):
        if numero % divisor == 0:
            return False
    return True
