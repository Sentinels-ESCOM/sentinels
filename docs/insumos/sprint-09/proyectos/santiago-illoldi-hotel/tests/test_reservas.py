"""Pruebas de las reglas de reservación y cancelación del hotel."""
from datetime import date, datetime

import pytest

from hotel.cancelaciones import calcular_cargo_cancelacion
from hotel.modelos import Habitacion, ReservacionRechazada
from hotel.reservas import Hotel


@pytest.fixture
def hotel():
    return Hotel([Habitacion(101, "sencilla"), Habitacion(201, "doble"), Habitacion(301, "suite")])


def test_reservacion_valida_calcula_total(hotel):
    r = hotel.reservar("Ana Torres", 201, date(2027, 3, 3), date(2027, 3, 6), 2)
    assert r.noches == 3
    assert r.total == 3600.0
    assert r.estado == "activa"


def test_no_mas_de_14_noches(hotel):
    with pytest.raises(ReservacionRechazada):
        hotel.reservar("Dani Luna", 301, date(2027, 3, 1), date(2027, 3, 16), 2)


def test_14_noches_justas_se_aceptan(hotel):
    r = hotel.reservar("Dani Luna", 301, date(2027, 3, 1), date(2027, 3, 15), 2)
    assert r.noches == 14


def test_no_se_traslapan_fechas_en_la_misma_habitacion(hotel):
    hotel.reservar("Ana Torres", 201, date(2027, 3, 3), date(2027, 3, 6), 2)
    with pytest.raises(ReservacionRechazada):
        hotel.reservar("Beto Ríos", 201, date(2027, 3, 5), date(2027, 3, 8), 2)


def test_el_dia_de_salida_se_puede_reservar_de_nuevo(hotel):
    hotel.reservar("Ana Torres", 201, date(2027, 3, 3), date(2027, 3, 6), 2)
    r = hotel.reservar("Beto Ríos", 201, date(2027, 3, 6), date(2027, 3, 8), 2)
    assert r.folio == 2


def test_no_se_rebasa_la_capacidad(hotel):
    with pytest.raises(ReservacionRechazada):
        hotel.reservar("Carla Soto", 101, date(2027, 3, 3), date(2027, 3, 5), 3)


def test_temporada_alta_exige_minimo_3_noches(hotel):
    with pytest.raises(ReservacionRechazada):
        hotel.reservar("Félix Mora", 301, date(2026, 12, 20), date(2026, 12, 21), 2)


def test_temporada_alta_cobra_30_por_ciento_mas(hotel):
    r = hotel.reservar("Félix Mora", 101, date(2026, 12, 20), date(2026, 12, 23), 1)
    assert r.total == 3 * 800.0 * 1.30


def test_estancia_de_7_noches_tiene_10_por_ciento_de_descuento(hotel):
    r = hotel.reservar("Elena Vega", 101, date(2027, 4, 1), date(2027, 4, 8), 1)
    assert r.total == 7 * 800.0 * 0.90


def test_un_huesped_no_tiene_mas_de_2_reservaciones_activas(hotel):
    hotel.reservar("Gaby Pina", 101, date(2027, 5, 1), date(2027, 5, 3), 1)
    hotel.reservar("Gaby Pina", 101, date(2027, 6, 1), date(2027, 6, 3), 1)
    with pytest.raises(ReservacionRechazada):
        hotel.reservar("Gaby Pina", 101, date(2027, 9, 1), date(2027, 9, 3), 1)


def test_cancelar_libera_el_cupo_de_reservaciones_activas(hotel):
    a = hotel.reservar("Gaby Pina", 101, date(2027, 5, 1), date(2027, 5, 3), 1)
    hotel.reservar("Gaby Pina", 101, date(2027, 6, 1), date(2027, 6, 3), 1)
    hotel.cancelar(a.folio, datetime(2027, 4, 1, 9, 0))
    r = hotel.reservar("Gaby Pina", 101, date(2027, 9, 1), date(2027, 9, 3), 1)
    assert r.estado == "activa"


def test_cancelar_con_48_horas_o_mas_es_gratis(hotel):
    r = hotel.reservar("Ana Torres", 201, date(2027, 3, 3), date(2027, 3, 6), 2)
    assert hotel.cancelar(r.folio, datetime(2027, 3, 1, 15, 0)) == 0.0


def test_cancelar_con_menos_de_48_horas_cobra_la_primera_noche(hotel):
    r = hotel.reservar("Ana Torres", 201, date(2027, 3, 3), date(2027, 3, 6), 2)
    assert hotel.cancelar(r.folio, datetime(2027, 3, 2, 12, 0)) == 1200.0


def test_no_se_puede_cancelar_una_reservacion_que_ya_comenzo(hotel):
    r = hotel.reservar("Ana Torres", 201, date(2027, 3, 3), date(2027, 3, 6), 2)
    with pytest.raises(ReservacionRechazada):
        hotel.cancelar(r.folio, datetime(2027, 3, 3, 16, 0))


def test_calcular_cargo_directo(hotel):
    r = hotel.reservar("Ana Torres", 201, date(2027, 3, 3), date(2027, 3, 6), 2)
    assert calcular_cargo_cancelacion(r, "doble", datetime(2027, 3, 3, 1, 0)) == 1200.0
