"""Cancelaciones: cuánto se cobra según qué tan cerca está la llegada."""
from datetime import datetime, time

from hotel.modelos import Reservacion, ReservacionRechazada
from hotel.tarifas import precio_noche

HORAS_CANCELACION_GRATIS = 48
HORA_DE_LLEGADA = time(15, 0)


def horas_para_llegar(reservacion: Reservacion, ahora: datetime) -> float:
    """Horas que faltan desde 'ahora' hasta la hora de llegada de la reservación."""
    llegada = datetime.combine(reservacion.llegada, HORA_DE_LLEGADA)
    return (llegada - ahora).total_seconds() / 3600


def calcular_cargo_cancelacion(reservacion: Reservacion, tipo: str, ahora: datetime) -> float:
    """Cargo por cancelar: gratis con 48 horas o más de anticipación, si no, la primera noche."""
    horas = horas_para_llegar(reservacion, ahora)
    if horas <= 0:
        raise ReservacionRechazada("No se puede cancelar una reservación que ya comenzó.")
    if horas >= HORAS_CANCELACION_GRATIS:
        return 0.0
    return precio_noche(tipo, reservacion.llegada)
