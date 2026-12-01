"""Acumulador con valor por defecto mutable."""


def agregar_evento(evento, eventos=[]):
    """Agrega un evento y devuelve el acumulado."""
    eventos.append(evento)
    return eventos
