"""Reservaciones del hotel: reglas para reservar y para cancelar."""
from datetime import date, datetime

from hotel.cancelaciones import calcular_cargo_cancelacion
from hotel.modelos import (
    CAPACIDAD_POR_TIPO,
    Habitacion,
    Reservacion,
    ReservacionRechazada,
)
from hotel.tarifas import MINIMO_NOCHES_TEMPORADA_ALTA, es_temporada_alta, noches_de, total_estancia

MAX_NOCHES = 14
MAX_RESERVACIONES_ACTIVAS_POR_HUESPED = 2


class Hotel:
    """Un hotel con sus habitaciones y sus reservaciones."""

    def __init__(self, habitaciones: list[Habitacion]):
        self.habitaciones = {h.numero: h for h in habitaciones}
        self.reservaciones: dict[int, Reservacion] = {}
        self._siguiente_folio = 1

    def reservaciones_activas_de(self, huesped: str) -> list[Reservacion]:
        """Reservaciones activas que tiene un huésped."""
        return [r for r in self.reservaciones.values() if r.huesped == huesped and r.estado == "activa"]

    def esta_libre(self, numero: int, llegada: date, salida: date) -> bool:
        """Dice si una habitación está libre en todas las noches de un rango de fechas."""
        for r in self.reservaciones.values():
            if r.habitacion == numero and r.estado == "activa":
                if llegada < r.salida and r.llegada < salida:
                    return False
        return True

    def reservar(self, huesped: str, numero: int, llegada: date, salida: date, personas: int) -> Reservacion:
        """Crea una reservación si cumple todas las reglas del hotel."""
        if numero not in self.habitaciones:
            raise ReservacionRechazada("La habitación no existe.")
        tipo = self.habitaciones[numero].tipo
        noches = (salida - llegada).days
        if noches < 1:
            raise ReservacionRechazada("La salida debe ser después de la llegada.")
        if noches > MAX_NOCHES:
            raise ReservacionRechazada("Máximo 14 noches seguidas por reservación.")
        if personas > CAPACIDAD_POR_TIPO[tipo]:
            raise ReservacionRechazada("Se rebasa la capacidad de la habitación.")
        if any(es_temporada_alta(n) for n in noches_de(llegada, salida)) and noches < MINIMO_NOCHES_TEMPORADA_ALTA:
            raise ReservacionRechazada("En temporada alta el mínimo es de 3 noches.")
        if len(self.reservaciones_activas_de(huesped)) >= MAX_RESERVACIONES_ACTIVAS_POR_HUESPED:
            raise ReservacionRechazada("Un huésped no puede tener más de 2 reservaciones activas.")
        if not self.esta_libre(numero, llegada, salida):
            raise ReservacionRechazada("La habitación ya está ocupada en esas fechas.")

        reservacion = Reservacion(
            folio=self._siguiente_folio,
            habitacion=numero,
            huesped=huesped,
            llegada=llegada,
            salida=salida,
            personas=personas,
            total=total_estancia(tipo, llegada, salida),
        )
        self.reservaciones[reservacion.folio] = reservacion
        self._siguiente_folio += 1
        return reservacion

    def cancelar(self, folio: int, ahora: datetime) -> float:
        """Cancela una reservación y devuelve el cargo por cancelar (0 si es gratis)."""
        if folio not in self.reservaciones:
            raise ReservacionRechazada("La reservación no existe.")
        reservacion = self.reservaciones[folio]
        if reservacion.estado != "activa":
            raise ReservacionRechazada("La reservación ya estaba cancelada.")
        tipo = self.habitaciones[reservacion.habitacion].tipo
        cargo = calcular_cargo_cancelacion(reservacion, tipo, ahora)
        reservacion.estado = "cancelada"
        return cargo
