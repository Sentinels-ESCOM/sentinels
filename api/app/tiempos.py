"""Medición de la mejora con tiempos antes y después (RF-20, SP8-A07).

Nunca devuelve un número sin entorno aislado, sin entrada fija o con el tiempo
agotado: en esos casos devuelve «no medido» con su razón.
"""
import os


def medir_tiempos(original, optimizada, entrada=None, tiempo_max=10):
    if os.environ.get("SANDBOX_ENABLED", "false").strip().lower() != "true":
        return {"estado": "no medido", "motivo": "entorno aislado apagado"}
    if entrada is None:
        return {"estado": "no medido", "motivo": "sin entrada fija"}
    return {"estado": "no medido", "motivo": "medición pendiente (SP8-A07.1)"}
