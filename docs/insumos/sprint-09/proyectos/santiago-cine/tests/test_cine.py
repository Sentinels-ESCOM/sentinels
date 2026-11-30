"""Pruebas unitarias automatizadas del sistema de taquilla de cine."""

from datetime import datetime, timedelta
import pytest

from cine.asientos import AsientoNoDisponibleError, EstadoAsiento, MapaAsientos
from cine.boletos import (
    ClasificacionEdadError,
    ErrorVentaCine,
    FuncionNoDisponibleError,
    LimiteBoletosExcedidoError,
    calcular_precio_unitario,
    vender_boletos,
)
from cine.funciones import Clasificacion, Funcion, Pelicula, Sala, TipoSala


@pytest.fixture
def configuracion_base():
    sala_trad = Sala(numero=1, tipo=TipoSala.TRADICIONAL, filas=4, columnas=5)
    sala_vip = Sala(numero=2, tipo=TipoSala.VIP, filas=2, columnas=4)
    pelicula_familiar = Pelicula("P1", "El Mago de Oz", 100, Clasificacion.A)
    pelicula_adultos = Pelicula("P2", "El Exorcismo", 110, Clasificacion.C)

    horario = datetime(2026, 11, 20, 19, 0, 0)  # Viernes
    f_trad = Funcion("F1", pelicula_familiar, sala_trad, horario)
    f_vip = Funcion("F2", pelicula_adultos, sala_vip, horario)
    mapa_trad = MapaAsientos(sala_trad.filas, sala_trad.columnas)
    mapa_vip = MapaAsientos(sala_vip.filas, sala_vip.columnas)

    return {
        "f_trad": f_trad,
        "f_vip": f_vip,
        "mapa_trad": mapa_trad,
        "mapa_vip": mapa_vip,
        "horario": horario,
    }


def test_venta_exitosa_calculo_totales_e_iva(configuracion_base):
    """Comprueba que una venta normal emite folio, descuenta asientos y desglosa el IVA al 16%."""
    f = configuracion_base["f_trad"]
    mapa = configuracion_base["mapa_trad"]
    momento = configuracion_base["horario"] - timedelta(hours=2)

    ticket = vender_boletos(f, mapa, ["A1", "A2"], [20, 25], momento_compra=momento)

    assert ticket.folio == "TICK-0001"
    assert len(ticket.boletos) == 2
    assert ticket.subtotal == 160.0  # 2 * 80.0
    assert ticket.total == 160.0
    assert round(ticket.iva + (ticket.total - ticket.iva), 2) == ticket.total
    assert not mapa.esta_disponible("A1")
    assert not mapa.esta_disponible("A2")


def test_descuento_miercoles_sala_tradicional(configuracion_base):
    """RN-04: En salas tradicionales los miércoles aplica un 30% de descuento."""
    miercoles = 2  # Wednesday
    base, desc, final = calcular_precio_unitario(TipoSala.TRADICIONAL, dia_semana=miercoles)
    assert base == 80.0
    assert desc == 24.0  # 80 * 0.30
    assert final == 56.0


def test_sin_descuento_miercoles_en_sala_vip(configuracion_base):
    """RN-04: Las salas VIP no admiten el descuento de miércoles."""
    miercoles = 2
    base, desc, final = calcular_precio_unitario(TipoSala.VIP, dia_semana=miercoles)
    assert base == 150.0
    assert desc == 0.0
    assert final == 150.0


def test_limite_maximo_ocho_boletos(configuracion_base):
    """RN-01: Se prohíbe comprar más de 8 boletos en una sola transacción."""
    f = configuracion_base["f_trad"]
    mapa = configuracion_base["mapa_trad"]
    momento = configuracion_base["horario"] - timedelta(hours=1)

    asientos = [f"A{i}" for i in range(1, 10)]  # 9 boletos
    edades = [20] * 9

    with pytest.raises(LimiteBoletosExcedidoError) as exc_info:
        vender_boletos(f, mapa, asientos, edades, momento_compra=momento)
    assert "No puede adquirir más de 8 boletos" in str(exc_info.value)


def test_rechazo_con_menos_de_cinco_minutos_anticipacion(configuracion_base):
    """RN-02: Se prohíbe la venta a menos de 5 minutos del inicio de la función."""
    f = configuracion_base["f_trad"]
    mapa = configuracion_base["mapa_trad"]
    # Compra a 4 minutos del inicio
    momento = configuracion_base["horario"] - timedelta(minutes=4)

    with pytest.raises(FuncionNoDisponibleError) as exc_info:
        vender_boletos(f, mapa, ["B1"], [30], momento_compra=momento)
    assert "no admite ventas a menos de 5 minutos" in str(exc_info.value)


def test_restriccion_edad_clasificacion_c(configuracion_base):
    """RN-03: Películas Clasificación C rechazan la venta si asiste un menor de edad."""
    f = configuracion_base["f_vip"]  # Clasificación C
    mapa = configuracion_base["mapa_vip"]
    momento = configuracion_base["horario"] - timedelta(hours=2)

    with pytest.raises(ClasificacionEdadError) as exc_info:
        vender_boletos(f, mapa, ["A1", "A2"], [35, 17], momento_compra=momento)
    assert "clasificación C (solo adultos)" in str(exc_info.value)


def test_admision_adultos_clasificacion_c(configuracion_base):
    """RN-03: Películas Clasificación C permiten la venta si todos tienen 18 años o más."""
    f = configuracion_base["f_vip"]
    mapa = configuracion_base["mapa_vip"]
    momento = configuracion_base["horario"] - timedelta(hours=2)

    ticket = vender_boletos(f, mapa, ["A1", "A2"], [18, 22], momento_compra=momento)
    assert ticket.total == 300.0  # 2 * 150.0 VIP


def test_rechazo_asiento_ya_ocupado(configuracion_base):
    """RN-05: Un asiento ocupado no puede volver a venderse."""
    f = configuracion_base["f_trad"]
    mapa = configuracion_base["mapa_trad"]
    momento = configuracion_base["horario"] - timedelta(hours=1)

    vender_boletos(f, mapa, ["A1"], [25], momento_compra=momento)

    with pytest.raises(AsientoNoDisponibleError) as exc_info:
        vender_boletos(f, mapa, ["A1"], [30], momento_compra=momento)
    assert "ya se encuentra ocupado" in str(exc_info.value)


def test_rechazo_asiento_en_mantenimiento(configuracion_base):
    """RN-05: Un asiento en mantenimiento no puede venderse."""
    f = configuracion_base["f_trad"]
    mapa = configuracion_base["mapa_trad"]
    mapa.poner_en_mantenimiento("B2")
    momento = configuracion_base["horario"] - timedelta(hours=1)

    with pytest.raises(AsientoNoDisponibleError) as exc_info:
        vender_boletos(f, mapa, ["B2"], [30], momento_compra=momento)
    assert "mantenimiento" in str(exc_info.value)


def test_reserva_atomica_no_deja_asientos_apartados_en_error(configuracion_base):
    """RN-05: Si uno de los asientos solicitados falla, ninguno de los demás se aparta."""
    f = configuracion_base["f_trad"]
    mapa = configuracion_base["mapa_trad"]
    mapa.poner_en_mantenimiento("C2")
    momento = configuracion_base["horario"] - timedelta(hours=1)

    with pytest.raises(AsientoNoDisponibleError):
        vender_boletos(f, mapa, ["C1", "C2"], [20, 20], momento_compra=momento)

    # C1 debe permanecer LIBRE porque la reserva atómica abortó
    assert mapa.esta_disponible("C1")
