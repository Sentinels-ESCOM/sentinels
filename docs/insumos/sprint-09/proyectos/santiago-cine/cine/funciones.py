"""Gestión de películas, salas y funciones cinematográficas."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class Clasificacion(str, Enum):
    A = "A"       # Todo público
    B = "B"       # Adolescentes (12+)
    B15 = "B15"   # Mayores de 15 años
    C = "C"       # Adultos exclusivamente (18+)


class TipoSala(str, Enum):
    TRADICIONAL = "Tradicional"
    VIP = "VIP"


MINUTOS_ANTICIPACION_MINIMA = 5


@dataclass(frozen=True)
class Pelicula:
    id_pelicula: str
    titulo: str
    duracion_minutos: int
    clasificacion: Clasificacion


@dataclass(frozen=True)
class Sala:
    numero: int
    tipo: TipoSala
    filas: int
    columnas: int

    @property
    def capacidad_total(self) -> int:
        return self.filas * self.columnas


@dataclass
class Funcion:
    id_funcion: str
    pelicula: Pelicula
    sala: Sala
    horario: datetime

    def tiempo_restante_minutos(self, momento_actual: datetime) -> float:
        """Calcula los minutos restantes entre el momento actual y el inicio de la función."""
        delta = self.horario - momento_actual
        return delta.total_seconds() / 60.0

    def admite_venta(self, momento_actual: datetime) -> bool:
        """Regla de negocio: la venta solo se permite al menos 5 minutos antes de la función."""
        return self.tiempo_restante_minutos(momento_actual) >= MINUTOS_ANTICIPACION_MINIMA
