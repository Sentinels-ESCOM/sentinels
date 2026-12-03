"""Tarifa del estacionamiento."""

TARIFA_POR_HORA = 25


def calcular_cobro(minutos):
    horas = -(-minutos // 60)
    return horas * TARIFA_POR_HORA
