"""Recorrido de la cafetería: python demo.py"""

from cafeteria.menu import Existencias, ProductoNoDisponible
from cafeteria.pedidos import Pedido, PedidoRechazado
from cafeteria.ticket import ticket

LUNES, VIERNES = 0, 4


def existencias_del_dia() -> Existencias:
    """Lo que hay al abrir la cafetería."""
    return Existencias(
        {"cuernito": 6, "pan_dulce": 10, "bagel": 4, "galleta": 12, "te": 20, "chocolate": 8},
        tazas_grano=12,
    )


def intentar(descripcion: str, accion) -> None:
    """Corre una acción que debe ser rechazada e imprime el motivo."""
    try:
        accion()
        print(f"  {descripcion}: se aceptó (no debía)")
    except (PedidoRechazado, ProductoNoDisponible) as error:
        print(f"  {descripcion}: rechazado · {error}")


def main() -> None:
    """Imprime pedidos de ejemplo con sus reglas."""
    existencias = existencias_del_dia()

    print("1. Combo y 2x1 un lunes, para comer aquí")
    pedido = Pedido("Marisol Quintero", existencias)
    pedido.agregar("americano", 2)
    pedido.agregar("cuernito")
    pedido.agregar("capuchino")
    print(ticket(pedido, LUNES))
    print(f"  Cobrado: {pedido.cobrar(LUNES):.2f}\n")

    print("2. El mismo pedido un viernes, para llevar (sin 2x1, con empaque)")
    pedido = Pedido("Ramiro Celis", existencias, para_llevar=True)
    pedido.agregar("americano", 2)
    pedido.agregar("cuernito")
    pedido.agregar("capuchino")
    print(ticket(pedido, VIERNES))
    print(f"  Cobrado: {pedido.cobrar(VIERNES):.2f}\n")

    print("3. Tope de 30 % de descuento")
    pedido = Pedido("Elena Barragán", existencias)
    pedido.agregar("americano", 4)
    pedido.agregar("galleta", 2)
    print(ticket(pedido, LUNES))
    print()

    print("4. Lo que la cafetería no permite")
    grande = Pedido("Tobías Lara", existencias)
    grande.agregar("galleta", 10)
    intentar("16 artículos en un pedido", lambda: grande.agregar("te", 6))
    intentar("5 bagels con 4 en existencia", lambda: Pedido("Inés Ruiz", existencias).agregar("bagel", 5))
    sin_grano = Existencias({}, tazas_grano=3)
    intentar("2 lattes con 3 tazas de grano", lambda: Pedido("Inés Ruiz", sin_grano).agregar("latte", 2))
    intentar("cobrar un pedido vacío", lambda: Pedido("Inés Ruiz", existencias).cobrar(LUNES))


if __name__ == "__main__":
    main()
