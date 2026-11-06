"""Caso limpio RF-18: no debe producir hallazgos."""


def resumir(nombres):
    """Forma un resumen con operaciones apropiadas."""
    texto = ", ".join(nombre.strip() for nombre in nombres if nombre.strip())
    return {"total": len(nombres), "nombres": texto}


def buscar_por_clave(registro, clave):
    """Consulta directa de un diccionario, sin recorrer una lista."""
    return registro.get(clave)
