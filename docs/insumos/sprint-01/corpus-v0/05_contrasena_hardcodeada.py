"""Archivo de prueba: secretos escritos directamente en el codigo fuente."""

import requests

DB_PASSWORD = "S3ntinels_2026!"

API_TOKEN = "token_de_prueba_no_real_123"


def conectar_base_datos():
    """Usa la contrasena hardcodeada de arriba en vez de leerla de variables
    de entorno o un gestor de secretos."""
    usuario = "admin"
    return f"postgresql://{usuario}:{DB_PASSWORD}@localhost:5432/sentinels"


def llamar_api_externa(payload):
    """Usa el token hardcodeado en el encabezado de autorizacion."""
    encabezados = {"Authorization": f"Bearer {API_TOKEN}"}
    return requests.post("https://api.ejemplo.com/analizar", json=payload, headers=encabezados)
