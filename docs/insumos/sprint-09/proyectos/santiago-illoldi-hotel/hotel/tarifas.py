"""Tarifas del hotel: temporada alta, recargo y descuento por estancia larga."""
from datetime import date, timedelta

from hotel.modelos import TARIFA_BASE_POR_TIPO

# Temporadas altas como (mes inicial, día inicial, mes final, día final), ambos días incluidos.
TEMPORADAS_ALTAS = ((12, 15, 1, 5), (7, 1, 8, 15))

RECARGO_TEMPORADA_ALTA = 0.30
MINIMO_NOCHES_TEMPORADA_ALTA = 3
NOCHES_PARA_DESCUENTO = 7
DESCUENTO_ESTANCIA_LARGA = 0.10


def es_temporada_alta(dia: date) -> bool:
    """Dice si una noche cae en temporada alta."""
    actual = (dia.month, dia.day)
    for mes_ini, dia_ini, mes_fin, dia_fin in TEMPORADAS_ALTAS:
        inicio = (mes_ini, dia_ini)
        fin = (mes_fin, dia_fin)
        if inicio <= fin:
            if inicio <= actual <= fin:
                return True
        elif actual >= inicio or actual <= fin:
            return True
    return False


def precio_noche(tipo: str, dia: date) -> float:
    """Precio de una noche de un tipo de habitación, con recargo si es temporada alta."""
    base = TARIFA_BASE_POR_TIPO[tipo]
    if es_temporada_alta(dia):
        return round(base * (1 + RECARGO_TEMPORADA_ALTA), 2)
    return base


def noches_de(llegada: date, salida: date) -> list[date]:
    """Lista las noches de una estancia: desde la llegada hasta la víspera de la salida."""
    return [llegada + timedelta(days=i) for i in range((salida - llegada).days)]


def total_estancia(tipo: str, llegada: date, salida: date) -> float:
    """Total de una estancia: suma de noches y descuento si es una estancia larga."""
    total = sum(precio_noche(tipo, noche) for noche in noches_de(llegada, salida))
    if (salida - llegada).days >= NOCHES_PARA_DESCUENTO:
        total = total * (1 - DESCUENTO_ESTANCIA_LARGA)
    return round(total, 2)
