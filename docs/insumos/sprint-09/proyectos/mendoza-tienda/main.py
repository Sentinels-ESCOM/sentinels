"""Demostración local de una compra en la tienda."""

from carrito import Cart, Coupon
from catalogo import Catalog, Product
from pedidos import checkout


def format_money(amount_cents: int) -> str:
    pesos, centavos = divmod(amount_cents, 100)
    return f"${pesos}.{centavos:02d} MXN"


def main() -> None:
    catalog = Catalog(
        [
            Product("CAFE-01", "Café molido", 15_900, 10),
            Product("TE-01", "Té de manzanilla", 8_500, 5),
        ]
    )
    cart = Cart()
    cart.add_product(catalog, "CAFE-01", 2)
    cart.add_product(catalog, "TE-01", 1)
    coupon = Coupon("BIENVENIDA10", 10, 30_000)
    order = checkout(cart, catalog, "P-0001", coupon)

    print("Tienda en línea — demostración de compra")
    print(f"Pedido: {order.order_number}")
    for line in order.lines:
        print(f"- {line.quantity} x {line.product_name}")
    print(f"Subtotal: {format_money(order.subtotal_cents)}")
    print(f"Descuento: {format_money(order.discount_cents)}")
    print(f"Envío: {format_money(order.shipping_cents)}")
    print(f"Total: {format_money(order.total_cents)}")
    print(f"Existencias restantes de café: {catalog.get_product('CAFE-01').stock}")


if __name__ == "__main__":
    main()
