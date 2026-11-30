"""Modelos del hotel: tipos de habitación, habitaciones y reservaciones."""
from dataclasses import dataclass
from datetime import date

# Cuántas personas caben en cada tipo de habitación.
CAPACIDAD_POR_TIPO = {"sencilla": 2, "doble": 4, "suite": 5}

# Precio de una noche fuera de temporada alta, en pesos.
TARIFA_BASE_POR_TIPO = {"sencilla": 800.0, "doble": 1200.0, "suite": 2500.0}


class ReservacionRechazada(Exception):
    """Se lanza cuando una reservación o una cancelación no cumple las reglas del hotel."""


@dataclass(frozen=True)
class Habitacion:
    """Una habitación del hotel con su número y su tipo."""

    numero: int
    tipo: str


@dataclass
class Reservacion:
    """Una reservación de una habitación para un huésped en un rango de fechas."""

    folio: int
    habitacion: int
    huesped: str
    llegada: date
    salida: date
    personas: int
    total: float
    estado: str = "activa"

    @property
    def noches(self) -> int:
        """Número de noches entre la llegada y la salida."""
        return (self.salida - self.llegada).days
