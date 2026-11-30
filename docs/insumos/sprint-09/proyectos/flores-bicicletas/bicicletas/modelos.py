"""Modelos básicos para el sistema de renta de bicicletas."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EstadoBicicleta(str, Enum):
    """Estados posibles de una bicicleta."""

    DISPONIBLE = "disponible"
    EN_RENTA = "en_renta"


class EstadoRenta(str, Enum):
    """Estados posibles de una renta."""

    ACTIVA = "activa"
    FINALIZADA = "finalizada"


@dataclass
class Bicicleta:
    """Bicicleta que puede estar en una estación o en renta."""

    codigo: str
    estado: EstadoBicicleta = EstadoBicicleta.DISPONIBLE
    estacion_actual: str | None = None


@dataclass
class Estacion:
    """Punto donde se guardan y entregan bicicletas."""

    codigo: str
    nombre: str
    capacidad: int
    bicicletas: list[str] = field(default_factory=list)

    @property
    def lugares_disponibles(self) -> int:
        return self.capacidad - len(self.bicicletas)

    def recibir_bicicleta(self, codigo_bicicleta: str) -> None:
        if self.lugares_disponibles <= 0:
            raise ValueError(f"La estación {self.nombre} no tiene lugares disponibles.")
        if codigo_bicicleta in self.bicicletas:
            raise ValueError("La bicicleta ya se encuentra en esta estación.")
        self.bicicletas.append(codigo_bicicleta)
        self.bicicletas.sort()

    def retirar_bicicleta(self, codigo_bicicleta: str) -> None:
        if codigo_bicicleta not in self.bicicletas:
            raise ValueError("La bicicleta no se encuentra en la estación.")
        self.bicicletas.remove(codigo_bicicleta)


@dataclass
class Renta:
    """Registro del uso de una bicicleta por una persona."""

    numero: int
    usuario: str
    bicicleta: str
    estacion_origen: str
    inicio: datetime
    estado: EstadoRenta = EstadoRenta.ACTIVA
    estacion_destino: str | None = None
    fin: datetime | None = None
    minutos: int | None = None
    cargo: float | None = None

