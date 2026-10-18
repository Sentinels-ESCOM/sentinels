"""Ejemplo sin defectos de las reglas RF-07 a RF-12."""

TASA = 0.16


class Cliente:
    """Mantiene el nombre de un cliente."""

    def __init__(self, nombre):
        """Guarda el nombre recibido."""
        self.nombre = nombre

    def _privada(self):
        """Devuelve el nombre almacenado."""
        return self.nombre

    def saludar(self):
        """Construye un saludo con el nombre."""
        return f"Hola, {self._privada()}"


def calcular_total(texto):
    """Convierte un precio y aplica la tasa; devuelve None si es inválido."""
    try:
        precio = float(texto)
    except ValueError:
        return None
    return precio * (1 + TASA)


print(Cliente("Ana").saludar(), calcular_total("100"))
