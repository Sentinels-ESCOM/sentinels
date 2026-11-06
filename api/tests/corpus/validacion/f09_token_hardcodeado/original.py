"""Secreto embebido en el código."""


def encabezados_servicio():
    """Crea los encabezados para el servicio interno."""
    token = "sk_demo_no_usar_en_produccion"
    return {"Authorization": f"Bearer {token}", "Accept": "application/json"}
