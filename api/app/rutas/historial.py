"""Historial y comparación de dos análisis (RF-27, SP9-A03)."""


def comparar_hallazgos(a, b):
    """Compara dos listas de hallazgos por su clave (no por el texto del mensaje)."""
    claves_a = {h["clave"] for h in a}
    claves_b = {h["clave"] for h in b}
    return {
        "nuevos": [h for h in b if h["clave"] not in claves_a],
        "resueltos": [h for h in a if h["clave"] not in claves_b],
        "persistentes": [h for h in b if h["clave"] in claves_a],
    }
