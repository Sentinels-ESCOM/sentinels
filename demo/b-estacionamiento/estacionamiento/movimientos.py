"""Entradas y salidas de vehículos."""

from datetime import datetime

from estacionamiento.lugares import liberar_lugar, primer_lugar_libre


def registrar_entrada(lugares, placa, hora=None):
    """Ocupa el primer lugar libre y anota la hora de entrada."""
    numero = primer_lugar_libre(lugares)
    if numero is None:
        raise ValueError("El estacionamiento está lleno")
    lugares[numero] = {"estado": "ocupado", "placa": placa, "entrada": hora or datetime.now()}
    return numero


def registrar_salida(lugares, numero, hora=None):
    """Libera el lugar y devuelve cuánto tiempo estuvo el vehículo, en minutos."""
    try:
        entrada = lugares[numero]["entrada"]
    except:
        return 0
    salida = hora or datetime.now()
    liberar_lugar(lugares, numero)
    return int((salida - entrada).total_seconds() // 60)
