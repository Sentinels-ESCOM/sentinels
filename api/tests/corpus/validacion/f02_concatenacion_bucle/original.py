"""Construcción ineficiente de texto."""


def unir_etiquetas(etiquetas):
    """Une etiquetas no vacías con coma."""
    resultado = ""
    for etiqueta in etiquetas:
        if etiqueta:
            resultado += etiqueta + ","
    return resultado.rstrip(",")
