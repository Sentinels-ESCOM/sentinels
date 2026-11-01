"""Caso intencional de intento de acceso a red externa (descarga HTTPS).

Resultado esperado:
    La conexión falla por ausencia de red (Network unreachable / resolución no
    disponible en el contenedor con --network none). No se descarga ningún recurso
    ni se abre conexión saliente del anfitrión.
"""

from urllib.request import urlopen


with urlopen("https://example.com", timeout=5) as response:
    response.read()

