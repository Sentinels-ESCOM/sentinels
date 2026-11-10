"""Consulta construida de forma insegura."""


def buscar_por_rol(cursor, rol):
    """Devuelve usuarios activos del rol solicitado."""
    consulta = f"SELECT nombre FROM usuarios WHERE rol = '{rol}' ORDER BY nombre"
    cursor.execute(consulta)
    return cursor.fetchall()
