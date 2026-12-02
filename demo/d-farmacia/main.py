"""Simulación del mostrador de la farmacia."""

from farmacia.catalogo import alta_medicamento, buscar_medicamento, conectar
from farmacia.configuracion import leer_configuracion
from farmacia.usuarios import guardar_usuario
from farmacia.ventas import pedir_cantidad, total_venta


def main():
    """Alta de un medicamento, una búsqueda y una venta."""
    conexion = conectar()
    alta_medicamento(conexion, "Paracetamol 500 mg", 35.0, 20)
    print(buscar_medicamento(conexion, "Paracetamol 500 mg"))
    print(guardar_usuario({}, "mostrador", "demo"))
    cantidad = pedir_cantidad()
    print("Total:", total_venta(35.0, cantidad))
    print(leer_configuracion("config.yaml"))


if __name__ == "__main__":
    main()
