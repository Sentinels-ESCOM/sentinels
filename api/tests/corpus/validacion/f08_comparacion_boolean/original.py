"""Comparación booleana redundante."""


def puede_publicar(es_autor, tiene_borrador):
    """Indica si el autor puede publicar su borrador."""
    if es_autor == True and tiene_borrador == True:
        return "publicar"
    return "esperar"
