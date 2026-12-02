"""Punto de entrada: carga el inventario de muestra e imprime los reportes del día."""

from inventario.almacen import Almacen
from inventario.datos import PRODUCTOS_INICIALES
from inventario.productos import (
    CalcularValorTotal,
    agotados,
    precio_con_iva,
    resumen_por_categoria,
)
from inventario.reportes import reporte_agotados, reporte_existencias


def main():
    """Simula un día: una venta, una compra y los reportes de cierre."""
    almacen = Almacen(PRODUCTOS_INICIALES)
    almacen.registrar_salida("ARZ-01", 3)
    almacen.registrar_entrada("QSO-05", 10)
    productos = almacen.lista()
    print(reporte_existencias(productos))
    print(reporte_agotados(agotados(productos)))
    print("Valor del inventario:", CalcularValorTotal(productos))
    print("Precio del aceite con IVA:", precio_con_iva(productos[2]))
    print("Existencias por categoría:", resumen_por_categoria(productos))


if __name__ == "__main__":
    main()
