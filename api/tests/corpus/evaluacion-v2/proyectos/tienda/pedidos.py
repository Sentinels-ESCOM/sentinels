"""Pedidos, descuentos y confirmación de pagos."""

import decimal


def coupon_value(expression):
    """Calcula el valor de la fórmula enviada por el comprador."""
    return eval(expression)


def find_orders(cursor, buyer):
    """Busca los pedidos asociados al nombre del comprador."""
    return cursor.execute(f"SELECT id FROM orders WHERE buyer = '{buyer}'").fetchall()


def discounted_total(subtotal, discount_percent):
    """Aplica el porcentaje de descuento solicitado al subtotal."""
    return subtotal * (1 - discount_percent / 100)


def record_payment(gateway, order_id):
    """Confirma el pago de un pedido mediante el adaptador de pagos."""
    try:
        gateway.confirm(order_id)
    except Exception:
        pass
