"""Menú de la cafetería y existencias del día."""

from dataclasses import dataclass

from cafeteria.reglas import MINIMO_TAZAS_GRANO

BEBIDA = "bebida"
ALIMENTO = "alimento"


@dataclass(frozen=True)
class Producto:
    """Un producto del menú con su precio en pesos."""

    clave: str
    nombre: str
    categoria: str
    precio: float
    usa_grano: bool = False


MENU = {
    "americano": Producto("americano", "Café americano", BEBIDA, 35.0, usa_grano=True),
    "capuchino": Producto("capuchino", "Capuchino", BEBIDA, 48.0, usa_grano=True),
    "latte": Producto("latte", "Latte", BEBIDA, 52.0, usa_grano=True),
    "te": Producto("te", "Té de la casa", BEBIDA, 30.0),
    "chocolate": Producto("chocolate", "Chocolate caliente", BEBIDA, 45.0),
    "cuernito": Producto("cuernito", "Cuernito de jamón", ALIMENTO, 55.0),
    "pan_dulce": Producto("pan_dulce", "Concha", ALIMENTO, 22.0),
    "bagel": Producto("bagel", "Bagel con queso crema", ALIMENTO, 48.0),
    "galleta": Producto("galleta", "Galleta de avena", ALIMENTO, 18.0),
}


class ProductoNoDisponible(Exception):
    """El producto no existe en el menú o ya no hay para venderlo."""


class Existencias:
    """Lo que queda en la cafetería durante el día."""

    def __init__(self, piezas: dict[str, int], tazas_grano: int):
        self.piezas = dict(piezas)
        self.tazas_grano = tazas_grano

    def producto(self, clave: str) -> Producto:
        """Regresa el producto del menú o avisa que no existe."""
        if clave not in MENU:
            raise ProductoNoDisponible(f"«{clave}» no está en el menú.")
        return MENU[clave]

    def verificar(self, clave: str, cantidad: int) -> None:
        """Avisa si no alcanza para vender `cantidad` piezas del producto."""
        producto = self.producto(clave)
        if producto.usa_grano:
            if self.tazas_grano - cantidad < MINIMO_TAZAS_GRANO:
                raise ProductoNoDisponible(
                    f"No queda grano suficiente para {cantidad} {producto.nombre}."
                )
        elif self.piezas.get(clave, 0) < cantidad:
            raise ProductoNoDisponible(f"Se agotó: {producto.nombre}.")

    def descontar(self, clave: str, cantidad: int) -> None:
        """Resta lo vendido de las existencias."""
        producto = self.producto(clave)
        if producto.usa_grano:
            self.tazas_grano -= cantidad
        else:
            self.piezas[clave] = self.piezas.get(clave, 0) - cantidad
