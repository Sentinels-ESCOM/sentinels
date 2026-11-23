"""Combos, 2x1 y tope de descuento. Esperados calculados a mano."""

from cafeteria.promociones import descuento_combos, descuento_dos_por_uno, descuento_total

LUNES, JUEVES, VIERNES, DOMINGO = 0, 3, 4, 6


def test_dos_por_uno_solo_de_lunes_a_jueves():
    lineas = {"americano": 2}
    assert descuento_dos_por_uno(lineas, LUNES) == 35.0
    assert descuento_dos_por_uno(lineas, JUEVES) == 35.0
    assert descuento_dos_por_uno(lineas, VIERNES) == 0.0
    assert descuento_dos_por_uno(lineas, DOMINGO) == 0.0


def test_dos_por_uno_con_numero_impar():
    # 3 americanos: un par (uno gratis) y uno que se paga
    assert descuento_dos_por_uno({"americano": 3}, LUNES) == 35.0


def test_combo_junta_la_bebida_y_el_alimento_mas_caros():
    # latte (52) + cuernito (55) = 107 x 0.15 = 16.05; el té queda sin alimento
    lineas = {"latte": 1, "te": 1, "cuernito": 1}
    assert round(descuento_combos(lineas, VIERNES), 2) == 16.05


def test_americano_del_dos_por_uno_no_entra_a_combo():
    # Lunes: los 2 americanos van al 2x1; la galleta no tiene bebida para combo
    assert descuento_combos({"americano": 2, "galleta": 1}, LUNES) == 0.0
    # Viernes: no hay 2x1, así que un americano (35) + galleta (18) = 53 x 0.15 = 7.95
    assert round(descuento_combos({"americano": 2, "galleta": 1}, VIERNES), 2) == 7.95


def test_el_descuento_nunca_pasa_del_30_por_ciento():
    # 4 americanos (140) + 2 galletas (36) = 176; 2x1 = 70; tope 176 x 0.30 = 52.80
    lineas = {"americano": 4, "galleta": 2}
    assert descuento_total(lineas, 176.0, LUNES) == 52.8
