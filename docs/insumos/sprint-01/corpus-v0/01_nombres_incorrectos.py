"""Archivo de prueba: errores de nombres (no siguen PEP 8)."""

maxRetries = 5  # constante escrita como camelCase en vez de MAX_RETRIES

DefaultTimeout = 30  # constante en CapWords en vez de DEFAULT_TIMEOUT


class usuario_sistema:
    """Clase cuyo nombre debería ir en CapWords (UsuarioSistema)."""

    def __init__(self, NombreUsuario, Edad):
        """Los parámetros deberían ir en snake_case."""
        self.NombreUsuario = NombreUsuario
        self.Edad = Edad


def CalcularDescuento(Precio, Porcentaje):
    """Nombre de función en CapWords en vez de snake_case."""
    ValorFinal = Precio - (Precio * Porcentaje / 100)
    return ValorFinal


def obtenerUsuarioActivo(listaUsuarios):
    """Nombre de función y parámetro en camelCase."""
    UsuarioEncontrado = None
    for Usuario in listaUsuarios:
        if Usuario.Edad > 18:
            UsuarioEncontrado = Usuario
    return UsuarioEncontrado
