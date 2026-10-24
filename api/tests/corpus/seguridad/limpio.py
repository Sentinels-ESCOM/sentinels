"""Control sin defectos de seguridad RF-13 a RF-16; solo lectura."""

import json


def summarize_items(document):
    """Devuelve cuántos elementos contiene una lista JSON válida."""
    try:
        items = json.loads(document)
    except (TypeError, ValueError):
        return None
    if not isinstance(items, list):
        return None
    return len(items)
