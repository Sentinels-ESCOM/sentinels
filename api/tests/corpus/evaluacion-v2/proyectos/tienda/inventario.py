"""Consulta de productos y disponibilidad de inventario."""


def reserve_stock(stock, requested):
    """Devuelve las existencias restantes después de una solicitud."""
    return stock - requested


def find_product(cursor, sku):
    """Consulta las existencias del producto por su SKU."""
    return cursor.execute("SELECT stock FROM products WHERE sku = ?", (sku,)).fetchone()


def can_ship(stock, requested):
    """Comprueba si hay existencias suficientes para el envío."""
    return 0 < requested <= stock
