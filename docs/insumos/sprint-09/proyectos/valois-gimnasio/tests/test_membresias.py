"""Pruebas de inscripción, vencimiento y renovación (reglas R1 y R7)."""

from datetime import date

import pytest

from gimnasio.membresias import Gimnasio, OperacionRechazada

HOY = date(2026, 1, 5)


def gimnasio_con_socio() -> Gimnasio:
    """Un gimnasio con un socio mensual básico inscrito el 5 de enero de 2026."""
    gym = Gimnasio()
    gym.inscribir("S001", "Ramiro Tejeda", date(1998, 3, 14), "mensual", "basico", HOY)
    return gym


def test_r1_menor_de_15_anios_no_se_inscribe():
    gym = Gimnasio()
    with pytest.raises(OperacionRechazada):
        gym.inscribir("S003", "Emilio Rangel", date(2012, 9, 30), "mensual", "basico", HOY)
    assert "S003" not in gym.socios


def test_r1_con_15_anios_cumplidos_si_se_inscribe():
    gym = Gimnasio()
    gym.inscribir("S004", "Paola Ibarra", date(2011, 1, 5), "mensual", "basico", HOY)
    assert "S004" in gym.socios


def test_inscripcion_cobra_plan_mas_inscripcion():
    gym = Gimnasio()
    mensual_basico = gym.inscribir(
        "S001", "Ramiro Tejeda", date(1998, 3, 14), "mensual", "basico", HOY
    )
    anual_total = gym.inscribir("S002", "Lucía Andrade", date(2001, 7, 2), "anual", "total", HOY)
    assert mensual_basico == 750
    assert anual_total == 8100


def test_no_se_inscribe_dos_veces_el_mismo_socio():
    gym = gimnasio_con_socio()
    with pytest.raises(OperacionRechazada):
        gym.inscribir("S001", "Ramiro Tejeda", date(1998, 3, 14), "mensual", "basico", HOY)


def test_membresia_mensual_vence_a_los_30_dias():
    gym = gimnasio_con_socio()
    assert gym.buscar("S001").membresia.vencimiento == date(2026, 2, 3)


def test_renovar_vigente_encadena_el_periodo_sin_inscripcion():
    gym = gimnasio_con_socio()
    assert gym.renovar("S001", "mensual", "basico", date(2026, 1, 20)) == 450
    membresia = gym.buscar("S001").membresia
    assert membresia.inicio == date(2026, 2, 4)
    assert membresia.vencimiento == date(2026, 3, 5)


def test_r7_renovar_30_dias_despues_de_vencer_no_cobra_inscripcion():
    gym = gimnasio_con_socio()
    assert gym.renovar("S001", "mensual", "basico", date(2026, 3, 5)) == 450


def test_r7_renovar_mas_de_30_dias_despues_de_vencer_cobra_inscripcion():
    gym = gimnasio_con_socio()
    assert gym.renovar("S001", "mensual", "basico", date(2026, 3, 6)) == 750
    assert gym.buscar("S001").membresia.inicio == date(2026, 3, 6)
