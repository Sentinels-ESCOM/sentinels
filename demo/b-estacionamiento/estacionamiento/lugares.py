"""Los lugares del estacionamiento y su estado."""

TOTAL_LUGARES = 20


def crear_lugares(total=TOTAL_LUGARES):
    """Lugares numerados del 1 al total, todos libres."""
    return {numero: {"estado": "libre", "placa": None} for numero in range(1, total + 1)}


def primer_lugar_libre(lugares):
    """El número del primer lugar libre, o None si está lleno."""
    for numero, lugar in lugares.items():
        if lugar["estado"] == "libre":
            return numero
    return None


def apartar_lugar(lugares, numero, placa):
    """Aparta un lugar para una placa. El lugar queda apartado hasta que alguien lo libere."""
    lugares[numero] = {"estado": "apartado", "placa": placa}
    return lugares[numero]


def liberar_lugar(lugares, numero):
    """Deja el lugar libre otra vez."""
    lugares[numero] = {"estado": "libre", "placa": None}
