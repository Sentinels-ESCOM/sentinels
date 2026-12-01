from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Ticket:
    plate: str
    entry_at: datetime


@dataclass(frozen=True)
class OperationResult:
    ok: bool
    message: str
    fee: int = 0


class ParkingError(Exception):
    """Error de dominio para operaciones inválidas del estacionamiento."""