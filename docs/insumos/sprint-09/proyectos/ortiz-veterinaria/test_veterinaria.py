
import pytest
from datetime import datetime, date, timedelta

from mascotas import Mascota, RegistroMascotas
from citas import Cita, AgendaVeterinaria
from vacunas import Vacuna, RegistroVacunas
from recordatorios import GestorRecordatorios


@pytest.fixture
def sistema():
    mascotas = RegistroMascotas()
    mascota = Mascota("M001", "Max", "perro", 3, "Ana López")
    mascotas.registrar(mascota)

    agenda = AgendaVeterinaria(mascotas)
    vacunas = RegistroVacunas(mascotas)
    recordatorios = GestorRecordatorios(vacunas)

    return mascotas, agenda, vacunas, recordatorios


def test_registrar_mascota(sistema):
    mascotas, _, _, _ = sistema

    assert mascotas.buscar("M001").nombre == "Max"


def test_rechazar_mascota_duplicada(sistema):
    mascotas, _, _, _ = sistema

    duplicada = Mascota("M001", "Luna", "gato", 2, "Luis")

    with pytest.raises(ValueError):
        mascotas.registrar(duplicada)


def test_rechazar_cita_sin_mascota_registrada(sistema):
    _, agenda, _, _ = sistema

    cita = Cita(
        "C001",
        "M999",
        datetime.now() + timedelta(days=2),
        "Consulta"
    )

    with pytest.raises(ValueError):
        agenda.agendar(cita)


def test_rechazar_cita_en_fecha_pasada(sistema):
    _, _, _, _ = sistema

    with pytest.raises(ValueError):
        Cita(
            "C001",
            "M001",
            datetime.now() - timedelta(days=1),
            "Consulta"
        )


def test_rechazar_citas_en_mismo_horario(sistema):
    _, agenda, _, _ = sistema

    fecha = datetime.now() + timedelta(days=2)

    cita1 = Cita("C001", "M001", fecha, "Revisión")
    cita2 = Cita("C002", "M001", fecha, "Vacunación")

    agenda.agendar(cita1)

    with pytest.raises(ValueError):
        agenda.agendar(cita2)


def test_registrar_vacuna(sistema):
    _, _, vacunas, _ = sistema

    vacuna = Vacuna(
        "V001",
        "M001",
        "Antirrábica",
        "Rabia",
        date.today(),
        365
    )

    assert vacunas.registrar(vacuna) is True
    assert len(vacunas.listar()) == 1


def test_rechazar_vacuna_futura(sistema):
    _, _, _, _ = sistema

    with pytest.raises(ValueError):
        Vacuna(
            "V001",
            "M001",
            "Antirrábica",
            "Rabia",
            date.today() + timedelta(days=1),
            365
        )


def test_rechazar_vacuna_duplicada(sistema):
    _, _, vacunas, _ = sistema

    vacuna1 = Vacuna(
        "V001", "M001", "Antirrábica", "Rabia",
        date.today(), 365
    )

    vacuna2 = Vacuna(
        "V002", "M001", "Otra antirrábica", "Rabia",
        date.today(), 365
    )

    vacunas.registrar(vacuna1)

    with pytest.raises(ValueError):
        vacunas.registrar(vacuna2)


def test_generar_recordatorio(sistema):
    _, _, vacunas, recordatorios = sistema

    vacuna = Vacuna(
        "V001",
        "M001",
        "Antirrábica",
        "Rabia",
        date.today() - timedelta(days=340),
        365
    )

    vacunas.registrar(vacuna)

    avisos = recordatorios.generar_recordatorios(30)

    assert len(avisos) == 1
    assert "Antirrábica" in avisos[0]


def test_detectar_vacuna_vencida(sistema):
    _, _, vacunas, recordatorios = sistema

    vacuna = Vacuna(
        "V001",
        "M001",
        "Antirrábica",
        "Rabia",
        date.today() - timedelta(days=400),
        365
    )

    vacunas.registrar(vacuna)

    assert len(recordatorios.vacunas_vencidas()) == 1
