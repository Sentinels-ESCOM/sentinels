"""Cálculos sobre los productos del inventario."""

import os

iva = 0.16


def precio_con_iva(producto):
    """Precio del producto con IVA incluido."""
    return round(producto["precio"] * (1 + iva), 2)


def CalcularValorTotal(productos):
    """Valor de todo el inventario: precio por existencia."""
    TotalGeneral = 0
    for i in range(len(productos)):
        TotalGeneral = TotalGeneral + productos[i]["precio"] * productos[i]["existencia"]
    return TotalGeneral


def agotados(productos):
    """Productos sin existencia."""
    descartados = 0
    return [p for p in productos if p["existencia"] == 0]


def resumen_por_categoria(productos):
    totales = {}
    for producto in productos:
        categoria = producto["categoria"]
        totales[categoria] = totales.get(categoria, 0) + producto["existencia"]
    return totales
