"""Cálculo de cargos para las rentas de bicicletas."""

from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class Tarifa:
    """Valores usados para calcular el importe de una renta."""

    cargo_inicial: float = 20.0
    minutos_incluidos: int = 30
    minutos_por_bloque: int = 30
    cargo_por_bloque: float = 12.0
    limite_recargo: int = 240
    recargo_tiempo_extendido: float = 50.0


def calcular_cargo(minutos: int, tarifa: Tarifa | None = None) -> float:
    """Calcula el cargo con bloques de tiempo y un posible recargo."""

    if minutos <= 0:
        raise ValueError("La duración de la renta debe ser mayor que cero.")

    tarifa_vigente = tarifa or Tarifa()
    total = tarifa_vigente.cargo_inicial

    minutos_extra = max(0, minutos - tarifa_vigente.minutos_incluidos)
    if minutos_extra:
        bloques_extra = ceil(minutos_extra / tarifa_vigente.minutos_por_bloque)
        total += bloques_extra * tarifa_vigente.cargo_por_bloque

    if minutos > tarifa_vigente.limite_recargo:
        total += tarifa_vigente.recargo_tiempo_extendido

    return round(total, 2)


def describir_cargo(minutos: int, tarifa: Tarifa | None = None) -> list[str]:
    """Devuelve una explicación breve de los conceptos cobrados."""

    tarifa_vigente = tarifa or Tarifa()
    conceptos = [
        f"Cargo inicial: ${tarifa_vigente.cargo_inicial:.2f} "
        f"por los primeros {tarifa_vigente.minutos_incluidos} minutos"
    ]

    minutos_extra = max(0, minutos - tarifa_vigente.minutos_incluidos)
    if minutos_extra:
        bloques_extra = ceil(minutos_extra / tarifa_vigente.minutos_por_bloque)
        subtotal = bloques_extra * tarifa_vigente.cargo_por_bloque
        conceptos.append(
            f"Tiempo adicional: {bloques_extra} bloque(s), ${subtotal:.2f}"
        )

    if minutos > tarifa_vigente.limite_recargo:
        conceptos.append(
            f"Recargo por tiempo extendido: "
            f"${tarifa_vigente.recargo_tiempo_extendido:.2f}"
        )

    return conceptos

