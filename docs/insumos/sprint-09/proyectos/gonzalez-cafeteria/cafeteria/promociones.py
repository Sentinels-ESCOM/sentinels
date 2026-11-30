"""Combos y promociones: cuánto se descuenta a un pedido."""

from cafeteria.menu import ALIMENTO, BEBIDA, MENU
from cafeteria.reglas import (
    DESCUENTO_COMBO,
    DIAS_DOS_POR_UNO,
    PRODUCTO_DOS_POR_UNO,
    TOPE_DESCUENTO,
)


def _precios_por_categoria(lineas: dict[str, int], categoria: str) -> list[float]:
    """Una entrada por pieza, del precio más alto al más bajo."""
    precios = []
    for clave, cantidad in lineas.items():
        producto = MENU[clave]
        if producto.categoria == categoria:
            precios.extend([producto.precio] * cantidad)
    return sorted(precios, reverse=True)


def descuento_dos_por_uno(lineas: dict[str, int], dia_semana: int) -> float:
    """De lunes a jueves, de cada dos americanos uno es gratis."""
    if dia_semana not in DIAS_DOS_POR_UNO:
        return 0.0
    cantidad = lineas.get(PRODUCTO_DOS_POR_UNO, 0)
    return (cantidad // 2) * MENU[PRODUCTO_DOS_POR_UNO].precio


def descuento_combos(lineas: dict[str, int], dia_semana: int) -> float:
    """Cada bebida con un alimento forma un combo con 15 % de descuento.

    Los americanos que ya salieron gratis por el 2x1 no entran a combo: una pieza no
    recibe dos promociones.
    """
    sin_dos_por_uno = dict(lineas)
    if dia_semana in DIAS_DOS_POR_UNO and PRODUCTO_DOS_POR_UNO in sin_dos_por_uno:
        cantidad = sin_dos_por_uno[PRODUCTO_DOS_POR_UNO]
        sin_dos_por_uno[PRODUCTO_DOS_POR_UNO] = cantidad - (cantidad // 2) * 2

    bebidas = _precios_por_categoria(sin_dos_por_uno, BEBIDA)
    alimentos = _precios_por_categoria(sin_dos_por_uno, ALIMENTO)
    combos = zip(bebidas, alimentos)
    return sum((bebida + alimento) * DESCUENTO_COMBO for bebida, alimento in combos)


def descuento_total(lineas: dict[str, int], subtotal: float, dia_semana: int) -> float:
    """Suma de promociones, sin pasar del 30 % del subtotal."""
    descuento = descuento_dos_por_uno(lineas, dia_semana) + descuento_combos(lineas, dia_semana)
    return round(min(descuento, subtotal * TOPE_DESCUENTO), 2)
