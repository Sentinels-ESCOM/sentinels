"""Reglas de los pedidos. Los totales esperados se calcularon a mano con los precios del menú."""

import pytest

from cafeteria.menu import Existencias, ProductoNoDisponible
from cafeteria.pedidos import Pedido, PedidoRechazado

LUNES, VIERNES = 0, 4


def existencias():
    return Existencias({"cuernito": 6, "galleta": 12, "te": 20, "bagel": 4}, tazas_grano=12)


def test_no_mas_de_15_articulos():
    pedido = Pedido("Prueba", existencias())
    pedido.agregar("galleta", 10)
    pedido.agregar("te", 5)  # 15 justos: sí
    with pytest.raises(PedidoRechazado):
        pedido.agregar("te", 1)  # el 16.º: no
    assert pedido.articulos() == 15


def test_no_se_vende_lo_agotado():
    pedido = Pedido("Prueba", existencias())
    with pytest.raises(ProductoNoDisponible):
        pedido.agregar("bagel", 5)  # hay 4


def test_bebida_con_grano_deja_al_menos_2_tazas():
    pedido = Pedido("Prueba", Existencias({}, tazas_grano=3))
    pedido.agregar("latte", 1)  # quedan 2: sí
    with pytest.raises(ProductoNoDisponible):
        pedido.agregar("latte", 1)  # quedaría 1: no


def test_total_lunes_con_combo_y_dos_por_uno():
    # 2 americanos (70) + cuernito (55) + capuchino (48) = 173
    # 2x1: un americano gratis = 35; combo capuchino + cuernito = 103 x 0.15 = 15.45
    # 173 - 50.45 = 122.55
    pedido = Pedido("Prueba", existencias())
    pedido.agregar("americano", 2)
    pedido.agregar("cuernito")
    pedido.agregar("capuchino")
    assert pedido.total(LUNES) == 122.55


def test_para_llevar_paga_empaque_y_viernes_no_hay_dos_por_uno():
    # Mismo pedido: 173; sin 2x1; combo capuchino + cuernito = 15.45; empaque 4 x 5 = 20
    # 173 - 15.45 + 20 = 177.55
    pedido = Pedido("Prueba", existencias(), para_llevar=True)
    pedido.agregar("americano", 2)
    pedido.agregar("cuernito")
    pedido.agregar("capuchino")
    assert pedido.cargo_empaque() == 20.0
    assert pedido.total(VIERNES) == 177.55


def test_cobrar_descuenta_existencias_y_cierra_el_pedido():
    inventario = existencias()
    pedido = Pedido("Prueba", inventario)
    pedido.agregar("americano", 3)
    pedido.agregar("cuernito", 2)
    pedido.cobrar(VIERNES)
    assert inventario.tazas_grano == 9
    assert inventario.piezas["cuernito"] == 4
    with pytest.raises(PedidoRechazado):
        pedido.agregar("galleta")


def test_no_se_cobra_un_pedido_vacio():
    with pytest.raises(PedidoRechazado):
        Pedido("Prueba", existencias()).cobrar(LUNES)


def test_quitar_regresa_la_cuenta():
    pedido = Pedido("Prueba", existencias())
    pedido.agregar("galleta", 3)
    pedido.quitar("galleta", 2)
    assert pedido.lineas == {"galleta": 1}
    pedido.quitar("galleta")
    assert pedido.lineas == {}
