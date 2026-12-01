from __future__ import annotations

from datetime import date, datetime
import math

from models import OperationResult, ParkingError, Ticket


class ParkingLot:
    CAPACITY: int = 10
    FREE_MINUTES: int = 15
    HOURLY_RATE: int = 20
    DAILY_CAP: int = 200

    def __init__(self, capacity: int = CAPACITY) -> None:
        if capacity <= 0:
            raise ParkingError("La capacidad debe ser mayor a cero.")
        self.capacity = capacity
        self._active_tickets: dict[str, Ticket] = {}
        self._daily_charged: dict[tuple[str, date], int] = {}

    @staticmethod
    def _normalize_plate(plate: str) -> str:
        cleaned = plate.strip().upper()
        if not cleaned:
            raise ParkingError("La placa no puede estar vacía.")
        return cleaned

    @property
    def occupied_count(self) -> int:
        return len(self._active_tickets)

    def is_parked(self, plate: str) -> bool:
        return self._normalize_plate(plate) in self._active_tickets

    def enter(self, plate: str, entry_at: datetime) -> OperationResult:
        code = self._normalize_plate(plate)

        # Regla 1: No permitir entrar si ya está dentro
        if code in self._active_tickets:
            return OperationResult(
                ok=False,
                message=f"Entrada rechazada: {code} ya se encuentra dentro.",
            )

        # Regla 2: Capacidad máxima de 10 lugares
        if len(self._active_tickets) >= self.capacity:
            return OperationResult(
                ok=False,
                message="Entrada rechazada: estacionamiento lleno.",
            )

        self._active_tickets[code] = Ticket(plate=code, entry_at=entry_at)
        return OperationResult(
            ok=True,
            message=f"Entrada registrada para {code} a las {entry_at.isoformat()}.",
        )

    def _calculate_raw_fee(self, elapsed_minutes: float) -> int:
        if elapsed_minutes <= 0:
            return 0
        # Regla 3: Primeros 15 minutos gratis
        if elapsed_minutes <= self.FREE_MINUTES:
            return 0
        # Regla 4: $20 por hora o fracción
        billable_hours = math.ceil(elapsed_minutes / 60.0)
        return billable_hours * self.HOURLY_RATE

    def _apply_daily_cap(self, plate: str, day: date, raw_fee: int) -> int:
        if raw_fee <= 0:
            return 0
        key = (plate, day)
        already_charged = self._daily_charged.get(key, 0)
        remaining_cap = max(0, self.DAILY_CAP - already_charged)
        final_fee = min(raw_fee, remaining_cap)
        self._daily_charged[key] = already_charged + final_fee
        return final_fee

    def exit(self, plate: str, exit_at: datetime) -> OperationResult:
        code = self._normalize_plate(plate)

        # Regla 6: La placa tiene que estar registrada como dentro
        ticket = self._active_tickets.get(code)
        if ticket is None:
            return OperationResult(
                ok=False,
                message=f"Salida rechazada: {code} no está registrado adentro.",
            )

        if exit_at < ticket.entry_at:
            raise ParkingError("La hora de salida no puede ser anterior a la entrada.")

        del self._active_tickets[code]

        elapsed_minutes = (exit_at - ticket.entry_at).total_seconds() / 60.0
        raw_fee = self._calculate_raw_fee(elapsed_minutes)

        # Regla 5: Tope diario de $200 por vehículo y día
        charge_day = exit_at.date()
        final_fee = self._apply_daily_cap(code, charge_day, raw_fee)

        return OperationResult(
            ok=True,
            message=f"Salida de {code}. Cobro: ${final_fee}.",
            fee=final_fee,
        )