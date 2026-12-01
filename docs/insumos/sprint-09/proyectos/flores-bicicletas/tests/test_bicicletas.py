"""Pruebas del sistema de renta de bicicletas."""

from datetime import datetime, timedelta

import pytest

from bicicletas import SistemaBicicletas, calcular_cargo
from bicicletas.modelos import EstadoBicicleta, EstadoRenta


@pytest.fixture
def sistema() -> SistemaBicicletas:
    sistema_prueba = SistemaBicicletas()
    sistema_prueba.registrar_estacion("CENTRO", "Estación Centro", capacidad=2)
    sistema_prueba.registrar_estacion("NORTE", "Estación Norte", capacidad=2)
    sistema_prueba.registrar_bicicleta("B001", "CENTRO")
    sistema_prueba.registrar_bicicleta("B002", "CENTRO")
    sistema_prueba.registrar_bicicleta("B003", "NORTE")
    return sistema_prueba


def test_registra_estacion_y_bicicleta() -> None:
    sistema = SistemaBicicletas()

    estacion = sistema.registrar_estacion("sur", "Estación Sur", capacidad=3)
    bicicleta = sistema.registrar_bicicleta("b010", "sur")

    assert estacion.codigo == "SUR"
    assert estacion.bicicletas == ["B010"]
    assert bicicleta.estacion_actual == "SUR"
    assert bicicleta.estado == EstadoBicicleta.DISPONIBLE


def test_consulta_disponibilidad_de_estaciones(
    sistema: SistemaBicicletas,
) -> None:
    estaciones = sistema.consultar_estaciones()

    assert estaciones == [
        {
            "codigo": "CENTRO",
            "nombre": "Estación Centro",
            "bicicletas": 2,
            "lugares": 0,
        },
        {
            "codigo": "NORTE",
            "nombre": "Estación Norte",
            "bicicletas": 1,
            "lugares": 1,
        },
    ]


def test_inicia_renta_y_retira_bicicleta(
    sistema: SistemaBicicletas,
) -> None:
    inicio = datetime(2026, 11, 20, 9, 0)

    renta = sistema.iniciar_renta("Ana", "CENTRO", inicio)

    assert renta.numero == 1
    assert renta.bicicleta == "B001"
    assert renta.estado == EstadoRenta.ACTIVA
    assert sistema.bicicletas["B001"].estado == EstadoBicicleta.EN_RENTA
    assert sistema.estaciones["CENTRO"].bicicletas == ["B002"]


def test_impide_dos_rentas_activas_para_la_misma_persona(
    sistema: SistemaBicicletas,
) -> None:
    sistema.iniciar_renta("Ana", "CENTRO")

    with pytest.raises(ValueError, match="ya tiene una renta activa"):
        sistema.iniciar_renta("Ana", "CENTRO")


def test_rechaza_renta_si_no_hay_bicicletas() -> None:
    sistema = SistemaBicicletas()
    sistema.registrar_estacion("VACIA", "Estación Vacía", capacidad=2)

    with pytest.raises(ValueError, match="No hay bicicletas disponibles"):
        sistema.iniciar_renta("Luis", "VACIA")


def test_finaliza_renta_y_calcula_cargo(
    sistema: SistemaBicicletas,
) -> None:
    inicio = datetime(2026, 11, 20, 9, 0)
    renta = sistema.iniciar_renta("Ana", "CENTRO", inicio)

    finalizada = sistema.finalizar_renta(
        renta.numero,
        "NORTE",
        inicio + timedelta(minutes=70),
    )

    assert finalizada.estado == EstadoRenta.FINALIZADA
    assert finalizada.minutos == 70
    assert finalizada.cargo == 44.0
    assert finalizada.estacion_destino == "NORTE"
    assert sistema.bicicletas["B001"].estacion_actual == "NORTE"


def test_rechaza_devolucion_en_estacion_llena(
    sistema: SistemaBicicletas,
) -> None:
    sistema.registrar_estacion("LLENA", "Estación Llena", capacidad=1)
    sistema.registrar_bicicleta("B010", "LLENA")
    inicio = datetime(2026, 11, 20, 9, 0)
    renta = sistema.iniciar_renta("Ana", "CENTRO", inicio)

    with pytest.raises(ValueError, match="estación de destino está llena"):
        sistema.finalizar_renta(
            renta.numero,
            "LLENA",
            inicio + timedelta(minutes=15),
        )

    assert renta.estado == EstadoRenta.ACTIVA
    assert sistema.bicicletas[renta.bicicleta].estado == EstadoBicicleta.EN_RENTA


def test_consulta_solamente_las_rentas_activas(
    sistema: SistemaBicicletas,
) -> None:
    inicio = datetime(2026, 11, 20, 9, 0)
    renta_ana = sistema.iniciar_renta("Ana", "CENTRO", inicio)
    renta_luis = sistema.iniciar_renta("Luis", "CENTRO", inicio)
    sistema.finalizar_renta(
        renta_ana.numero,
        "NORTE",
        inicio + timedelta(minutes=20),
    )

    activas = sistema.consultar_rentas_activas()

    assert [renta.numero for renta in activas] == [renta_luis.numero]
    assert activas[0].usuario == "Luis"


def test_agrega_recargo_a_renta_mayor_de_cuatro_horas() -> None:
    assert calcular_cargo(241) == 166.0

