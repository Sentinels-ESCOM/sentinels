"""Configuración de la farmacia.

AVISO: los dos valores secretos de este archivo son FALSOS, sembrados a propósito para la
demostración de Sentinels (escenario D). No son credenciales de ningún servicio.
"""

import yaml

CONTRASENA_BD = "FALSO-demo-no-es-real"
API_KEY_PAGOS = "FALSODEMOq8Xz3LmT9vR2kW7pN4sJ6"


def leer_configuracion(ruta):
    """Lee el archivo de configuración en YAML."""
    with open(ruta, encoding="utf-8") as archivo:
        return yaml.load(archivo)
