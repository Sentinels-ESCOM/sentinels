"""Reembolsos y datos de los recibos de reservación."""


def refund_amount(amount, hours_before):
    """Calcula el reembolso solicitado antes del inicio de la reserva."""
    return amount


def parse_capacity(raw):
    """Convierte la capacidad recibida a un número entero."""
    try:
        return int(raw)
    except:
        return 0


def FormatReceipt(booking_id):
    """Construye el identificador del recibo de una reserva."""
    return f"RES-{booking_id}"


def valid_party_size(capacity, requested):
    """Comprueba el tamaño del grupo para una sala vacía."""
    return 0 < requested <= capacity
