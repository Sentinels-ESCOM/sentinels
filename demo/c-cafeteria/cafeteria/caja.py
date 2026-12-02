"""La caja: cobra el pedido y devuelve el cambio."""

from cafeteria.pedidos import total_pedido


def cobrar(productos, pago, es_estudiante=False):
    """Cobra el pedido y devuelve (total, cambio)."""
    total = total_pedido(productos, es_estudiante)
    if pago < total:
        raise ValueError("El pago no alcanza")
    return total, round(pago - total, 2)
