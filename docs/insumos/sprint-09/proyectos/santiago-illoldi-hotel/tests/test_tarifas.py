"""Pruebas de las temporadas y las tarifas del hotel."""
from datetime import date

from hotel.tarifas import es_temporada_alta, noches_de, precio_noche, total_estancia


def test_diciembre_y_enero_son_temporada_alta():
    assert es_temporada_alta(date(2026, 12, 15))
    assert es_temporada_alta(date(2026, 12, 31))
    assert es_temporada_alta(date(2027, 1, 5))


def test_fuera_de_las_fechas_no_es_temporada_alta():
    assert not es_temporada_alta(date(2026, 12, 14))
    assert not es_temporada_alta(date(2027, 1, 6))
    assert not es_temporada_alta(date(2027, 3, 10))


def test_verano_es_temporada_alta():
    assert es_temporada_alta(date(2027, 7, 1))
    assert es_temporada_alta(date(2027, 8, 15))
    assert not es_temporada_alta(date(2027, 8, 16))


def test_precio_noche_con_recargo():
    assert precio_noche("suite", date(2027, 3, 10)) == 2500.0
    assert precio_noche("suite", date(2027, 7, 10)) == 3250.0


def test_noches_de_no_incluye_el_dia_de_salida():
    assert noches_de(date(2027, 3, 1), date(2027, 3, 4)) == [date(2027, 3, 1), date(2027, 3, 2), date(2027, 3, 3)]


def test_estancia_que_cruza_de_temporada_mezcla_tarifas():
    # 14 y 15 de diciembre: una noche normal y una de temporada alta.
    assert total_estancia("sencilla", date(2026, 12, 14), date(2026, 12, 16)) == 800.0 + 1040.0
