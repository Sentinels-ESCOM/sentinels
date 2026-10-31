"""Caso intencional de bucle infinito (tiempo de CPU no acotado).

Resultado esperado:
    El contenedor se detiene forzosamente al alcanzar el tiempo máximo configurado
    (timeout / watchdog externo de A09). El worker reporta terminación por tiempo
    y el anfitrión permanece estable.
"""

import sys

print("[aislado:bucle_infinito] Iniciando ejecucion continua...", flush=True)

while True:
    pass


