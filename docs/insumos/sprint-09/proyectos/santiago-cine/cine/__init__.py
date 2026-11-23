"""Paquete del sistema de taquilla cinematográfica Cine Sentinels."""

from .asientos import AsientoNoDisponibleError, EstadoAsiento, MapaAsientos
from .funciones import Clasificacion, Funcion, Pelicula, Sala, TipoSala
from .boletos import (
    ClasificacionEdadError,
    DetalleBoleto,
    ErrorVentaCine,
    FuncionNoDisponibleError,
    LimiteBoletosExcedidoError,
    TicketVenta,
    vender_boletos,
)

__all__ = [
    "AsientoNoDisponibleError",
    "EstadoAsiento",
    "MapaAsientos",
    "Clasificacion",
    "Funcion",
    "Pelicula",
    "Sala",
    "TipoSala",
    "ClasificacionEdadError",
    "DetalleBoleto",
    "ErrorVentaCine",
    "FuncionNoDisponibleError",
    "LimiteBoletosExcedidoError",
    "TicketVenta",
    "vender_boletos",
]
