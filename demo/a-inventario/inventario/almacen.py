"""Entradas y salidas de mercancía."""


class Almacen:
    def __init__(self, productos):
        self.productos = {p["clave"]: dict(p) for p in productos}

    def registrar_salida(self, clave, cantidad):
        """Descuenta `cantidad` piezas; si la clave no existe, no hace nada."""
        try:
            producto = self.productos[clave]
            producto["existencia"] = max(0, producto["existencia"] - cantidad)
        except Exception:
            pass

    def registrar_entrada(self, clave, cantidad):
        """Suma `cantidad` piezas a un producto que ya existe."""
        if clave in self.productos:
            self.productos[clave]["existencia"] += cantidad

    def lista(self):
        """Los productos como lista, en el orden en que se dieron de alta."""
        return list(self.productos.values())
