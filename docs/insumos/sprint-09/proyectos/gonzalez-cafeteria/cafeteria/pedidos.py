"""Pedidos de la cafetería: agregar, quitar y cobrar."""

from cafeteria.menu import MENU, Existencias
from cafeteria.promociones import descuento_total
from cafeteria.reglas import CARGO_EMPAQUE_POR_ARTICULO, MAX_ARTICULOS_POR_PEDIDO


class PedidoRechazado(Exception):
    """El pedido no cumple una regla de la cafetería."""


class Pedido:
    """Un pedido de un cliente, para comer aquí o para llevar."""

    def __init__(self, cliente: str, existencias: Existencias, para_llevar: bool = False):
        self.cliente = cliente
        self.existencias = existencias
        self.para_llevar = para_llevar
        self.lineas: dict[str, int] = {}
        self.cobrado = False

    def articulos(self) -> int:
        """Cuántas piezas lleva el pedido."""
        return sum(self.lineas.values())

    def agregar(self, clave: str, cantidad: int = 1) -> None:
        """Agrega piezas de un producto si caben en el pedido y hay existencias."""
        if self.cobrado:
            raise PedidoRechazado("El pedido ya se cobró.")
        if cantidad <= 0:
            raise PedidoRechazado("La cantidad debe ser mayor que cero.")
        if self.articulos() + cantidad > MAX_ARTICULOS_POR_PEDIDO:
            raise PedidoRechazado(
                f"Un pedido lleva como máximo {MAX_ARTICULOS_POR_PEDIDO} artículos."
            )
        ya_pedidos = self.lineas.get(clave, 0)
        self.existencias.verificar(clave, ya_pedidos + cantidad)
        self.lineas[clave] = ya_pedidos + cantidad

    def quitar(self, clave: str, cantidad: int = 1) -> None:
        """Quita piezas de un producto del pedido."""
        if clave not in self.lineas:
            raise PedidoRechazado(f"«{clave}» no está en el pedido.")
        restantes = self.lineas[clave] - cantidad
        if restantes > 0:
            self.lineas[clave] = restantes
        else:
            del self.lineas[clave]

    def subtotal(self) -> float:
        """Precio de lista de todo el pedido, sin promociones."""
        return sum(MENU[clave].precio * cantidad for clave, cantidad in self.lineas.items())

    def cargo_empaque(self) -> float:
        """Empaque de 5 pesos por artículo, solo para llevar."""
        if not self.para_llevar:
            return 0.0
        return self.articulos() * CARGO_EMPAQUE_POR_ARTICULO

    def total(self, dia_semana: int) -> float:
        """Subtotal menos promociones más empaque."""
        subtotal = self.subtotal()
        descuento = descuento_total(self.lineas, subtotal, dia_semana)
        return round(subtotal - descuento + self.cargo_empaque(), 2)

    def cobrar(self, dia_semana: int) -> float:
        """Cobra el pedido: descuenta existencias y ya no se puede cambiar."""
        if not self.lineas:
            raise PedidoRechazado("No se puede cobrar un pedido vacío.")
        if self.cobrado:
            raise PedidoRechazado("El pedido ya se cobró.")
        for clave, cantidad in self.lineas.items():
            self.existencias.verificar(clave, cantidad)
        for clave, cantidad in self.lineas.items():
            self.existencias.descontar(clave, cantidad)
        self.cobrado = True
        return self.total(dia_semana)
