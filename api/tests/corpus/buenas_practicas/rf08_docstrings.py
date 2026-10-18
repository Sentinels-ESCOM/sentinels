# El comentario no sustituye la docstring ausente del módulo.
class Cliente:
    def __init__(self, nombre):
        """Guarda el nombre."""
        self.nombre = nombre


def obtener_nombre(cliente):
    return cliente.nombre


def saludar(nombre):
    """Construye un saludo."""
    return f"Hola, {nombre}"


print(saludar(obtener_nombre(Cliente("Ana"))))
