"""Pruebas del torniquete (reglas R2, R3 y R4)."""

from datetime import date, datetime

from gimnasio.accesos import Torniquete
from gimnasio.congelamientos import congelar
from gimnasio.membresias import Gimnasio

HOY = date(2026, 1, 5)


def torniquete_con_socios() -> Torniquete:
    """S001 mensual básico y S002 trimestral total, inscritos el 5 de enero de 2026."""
    gym = Gimnasio()
    gym.inscribir("S001", "Ramiro Tejeda", date(1998, 3, 14), "mensual", "basico", HOY)
    gym.inscribir("S002", "Lucía Andrade", date(2001, 7, 2), "trimestral", "total", HOY)
    return Torniquete(gym)


def test_r2_membresia_vencida_no_entra():
    torniquete = torniquete_con_socios()
    assert torniquete.registrar_entrada("S001", datetime(2026, 2, 3, 8, 0)).permitido
    acceso = torniquete.registrar_entrada("S001", datetime(2026, 2, 4, 8, 0))
    assert not acceso.permitido
    assert acceso.motivo == "membresía vencida"


def test_r3_membresia_congelada_no_entra():
    torniquete = torniquete_con_socios()
    congelar(torniquete.gimnasio, "S002", date(2026, 1, 10), 10)
    acceso = torniquete.registrar_entrada("S002", datetime(2026, 1, 12, 8, 0))
    assert not acceso.permitido
    assert acceso.motivo == "membresía congelada"
    assert torniquete.registrar_entrada("S002", datetime(2026, 1, 20, 8, 0)).permitido


def test_r4_plan_basico_solo_de_6_a_16():
    torniquete = torniquete_con_socios()
    assert torniquete.registrar_entrada("S001", datetime(2026, 1, 6, 7, 30)).permitido
    assert torniquete.registrar_entrada("S001", datetime(2026, 1, 6, 15, 59)).permitido
    assert not torniquete.registrar_entrada("S001", datetime(2026, 1, 6, 5, 30)).permitido
    assert not torniquete.registrar_entrada("S001", datetime(2026, 1, 6, 16, 30)).permitido


def test_r4_plan_total_de_5_a_23():
    torniquete = torniquete_con_socios()
    assert torniquete.registrar_entrada("S002", datetime(2026, 1, 6, 5, 30)).permitido
    assert torniquete.registrar_entrada("S002", datetime(2026, 1, 6, 22, 59)).permitido
    assert not torniquete.registrar_entrada("S002", datetime(2026, 1, 6, 23, 0)).permitido


def test_socio_no_registrado_no_entra():
    torniquete = torniquete_con_socios()
    acceso = torniquete.registrar_entrada("S999", datetime(2026, 1, 6, 9, 0))
    assert not acceso.permitido
    assert acceso.motivo == "socio no registrado"


def test_bitacora_cuenta_entradas_y_rechazos():
    torniquete = torniquete_con_socios()
    torniquete.registrar_entrada("S001", datetime(2026, 1, 6, 7, 30))
    torniquete.registrar_entrada("S001", datetime(2026, 1, 6, 19, 0))
    torniquete.registrar_entrada("S002", datetime(2026, 1, 6, 19, 0))
    torniquete.registrar_entrada("S002", datetime(2026, 1, 7, 9, 0))
    assert len(torniquete.entradas_del_dia(date(2026, 1, 6))) == 2
    assert len(torniquete.rechazos()) == 1
