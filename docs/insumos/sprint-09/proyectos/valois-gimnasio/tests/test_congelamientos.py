"""Pruebas de congelamientos (reglas R5 y R6)."""

from datetime import date

import pytest

from gimnasio.congelamientos import congelar, dias_congelados
from gimnasio.membresias import Gimnasio, OperacionRechazada

HOY = date(2026, 1, 5)


def gimnasio_trimestral() -> Gimnasio:
    """S002 con plan trimestral total del 5 de enero al 4 de abril de 2026."""
    gym = Gimnasio()
    gym.inscribir("S002", "Lucía Andrade", date(2001, 7, 2), "trimestral", "total", HOY)
    return gym


def test_r5_menos_de_7_dias_se_rechaza():
    gym = gimnasio_trimestral()
    with pytest.raises(OperacionRechazada):
        congelar(gym, "S002", date(2026, 1, 10), 6)


def test_r5_mas_de_30_dias_se_rechaza():
    gym = gimnasio_trimestral()
    with pytest.raises(OperacionRechazada):
        congelar(gym, "S002", date(2026, 1, 10), 31)


def test_r5_7_y_30_dias_se_aceptan():
    gym = gimnasio_trimestral()
    congelar(gym, "S002", date(2026, 1, 10), 7)
    congelar(gym, "S002", date(2026, 2, 1), 30)
    assert dias_congelados(gym.buscar("S002").membresia) == 37


def test_r6_los_dias_congelados_se_suman_al_vencimiento():
    gym = gimnasio_trimestral()
    assert gym.buscar("S002").membresia.vencimiento == date(2026, 4, 4)
    congelar(gym, "S002", date(2026, 1, 10), 10)
    assert gym.buscar("S002").membresia.vencimiento == date(2026, 4, 14)


def test_r6_maximo_2_congelamientos_por_anio():
    gym = gimnasio_trimestral()
    congelar(gym, "S002", date(2026, 1, 10), 7)
    congelar(gym, "S002", date(2026, 2, 1), 7)
    with pytest.raises(OperacionRechazada):
        congelar(gym, "S002", date(2026, 3, 1), 7)
    assert len(gym.buscar("S002").membresia.congelamientos) == 2


def test_no_se_congela_una_membresia_vencida():
    gym = gimnasio_trimestral()
    with pytest.raises(OperacionRechazada):
        congelar(gym, "S002", date(2026, 4, 5), 7)


def test_congelamientos_encimados_se_rechazan():
    gym = gimnasio_trimestral()
    congelar(gym, "S002", date(2026, 1, 10), 10)
    with pytest.raises(OperacionRechazada):
        congelar(gym, "S002", date(2026, 1, 15), 7)
