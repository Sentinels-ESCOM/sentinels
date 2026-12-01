"""Búsqueda lineal repetida."""


def filtrar_permitidos(candidatos, permitidos):
    """Conserva candidatos presentes en la lista permitida."""
    resultado = []
    for candidato in candidatos:
        if candidato in permitidos:
            resultado.append(candidato)
    return resultado
