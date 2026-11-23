"""El ticket que se imprime al cobrar."""

from cafeteria.menu import MENU
from cafeteria.pedidos import Pedido
from cafeteria.promociones import descuento_total

DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")


def pesos(cantidad: float) -> str:
    """Formato de dinero: $1,234.50 o -$50.45."""
    signo = "-" if cantidad < 0 else ""
    return f"{signo}${abs(cantidad):,.2f}"


def ticket(pedido: Pedido, dia_semana: int) -> str:
    """Texto del ticket con cada línea, promociones, empaque y total."""
    renglones = [f"Cliente: {pedido.cliente} · {DIAS[dia_semana]}"]
    for clave, cantidad in pedido.lineas.items():
        producto = MENU[clave]
        renglones.append(
            f"  {cantidad} x {producto.nombre:<24} {pesos(producto.precio * cantidad):>10}"
        )
    subtotal = pedido.subtotal()
    renglones.append(f"  {'Subtotal':<28} {pesos(subtotal):>10}")
    descuento = descuento_total(pedido.lineas, subtotal, dia_semana)
    if descuento:
        renglones.append(f"  {'Promociones':<28} {pesos(-descuento):>10}")
    if pedido.para_llevar:
        renglones.append(f"  {'Empaque para llevar':<28} {pesos(pedido.cargo_empaque()):>10}")
    renglones.append(f"  {'Total':<28} {pesos(pedido.total(dia_semana)):>10}")
    return "\n".join(renglones)
