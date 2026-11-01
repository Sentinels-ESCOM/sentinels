"""Ejecución aislada de archivos del corpus (RNF-01, SP6-A09).

Con SANDBOX_ENABLED=false responde sin llamar a Docker.
"""
import os


def ejecutar_aislado(archivo, tiempo_max):
    if os.environ.get("SANDBOX_ENABLED", "true").lower() == "false":
        return {"estado": "entorno aislado apagado"}
    raise NotImplementedError("A09.1: ejecución en contenedor pendiente")
