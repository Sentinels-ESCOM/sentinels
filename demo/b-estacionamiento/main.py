"""Simulación de una mañana en el estacionamiento."""

from datetime import datetime, timedelta

from estacionamiento.cobro import calcular_cobro
from estacionamiento.lugares import apartar_lugar, crear_lugares
from estacionamiento.movimientos import registrar_entrada, registrar_salida


def main():
    """Un apartado, una entrada y una salida con su cobro."""
    lugares = crear_lugares()
    apartar_lugar(lugares, 20, "ABC-123-D")
    llegada = datetime(2026, 12, 8, 9, 0)
    numero = registrar_entrada(lugares, "XYZ-987-A", llegada)
    minutos = registrar_salida(lugares, numero, llegada + timedelta(minutes=95))
    print(f"Lugar {numero}: {minutos} min, cobro ${calcular_cobro(minutos)}")


if __name__ == "__main__":
    main()
