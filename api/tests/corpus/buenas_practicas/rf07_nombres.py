"""Casos de nomenclatura; las declaraciones incorrectas son intencionales."""

tasa = 0.16  # Constante de configuración: debe llamarse TASA.


class cliente:
    """Representa un cliente de ejemplo."""

    def __init__(self, nombre):
        """Guarda el nombre recibido."""
        self.nombre = nombre

    def _privada(self):
        """Devuelve el nombre; el prefijo privado es válido."""
        return self.nombre


def CalcularTotal(precio):
    """Agrega la tasa al precio."""
    return precio * (1 + tasa)


print(cliente("Ana")._privada(), CalcularTotal(100))
