# Prototipo del entorno aislado (SP6-A09)

Rama: feat/nucleo/entorno-aislado (código en 185925b; pruebas en 00e8ddd y 185925b).
Entorno: macOS, Docker Desktop, versión del motor 29.6.2, imagen python:3.12-slim.

## Estado de las subactividades

- A09.1 ✓ ejecutar_aislado(archivo, tiempo_max) corre el archivo en un contenedor con --network none, --cpus 0.5, --memory 128m, --pids-limit 64, --read-only, --tmpfs /tmp, --user 65534:65534 y el archivo montado solo lectura. El contenedor se elimina al terminar, incluso si hay timeout.
- A09.2 ✓ Casos de Mariana (A38) corridos desde feat/documentacion/evaluacion-v2: los cuatro cumplen. El bucle se detiene a 5.2 s tras el arreglo de timeout dentro del contenedor (commit b3faca9).
- A09.3 ✓ Con SANDBOX_ENABLED=false responde «entorno aislado apagado» sin llamar a Docker. Prueba: tests/test_aislado.py::test_sandbox_apagado_responde_sin_docker.
  Por defecto (SANDBOX_ENABLED sin definir) el entorno queda apagado; ajuste de Luis Fernando en PR #267.
- A09.4 ✓ Este documento: comandos, salidas y opciones para producción.

## Salidas

- Bucle infinito (prueba propia en tests/test_aislado.py): «tiempo agotado», en 15 s con tiempo_max=5 (ver hallazgo 1 de A09.2); sin contenedores sobrantes después.
- Suite completa: 770 passed.

## Dónde podría correr en producción (para ADR-0003)

- Render no ofrece Docker dentro del servicio web, así que la ejecución no puede quedar allí tal como está.
- Opción A: un servicio separado que solo ejecute contenedores, con el mismo comando. Costo por confirmar.
- Opción B: una máquina dedicada con Docker, llamada desde la API. Costo por confirmar.
- Mientras tanto, la ejecución sigue apagada en Render (SANDBOX_ENABLED=false).

## A09.2 · Casos de Mariana (A38)

Casos tomados de feat/documentacion/evaluacion-v2 (api/tests/corpus/aislado/), sin copiarlos a esta rama. Corridos con ejecutar_aislado y SANDBOX_ENABLED=true, tiempo_max=5.

Límites efectivos: --network none, --memory 128m, --cpus 0.5, --pids-limit 64, --read-only, --tmpfs /tmp, --user 65534:65534.

| Caso | Estado | Resultado | Tiempo real |
| --- | --- | --- | --- |
| bucle_infinito.py | tiempo agotado | ✓ Se detiene por tiempo | 15.1 s (ver hallazgo 1) |
| descarga_red.py | error | ✓ Falla por falta de red (Temporary failure in name resolution) | 0.5 s |
| escritura_fuera_tmp.py | error | ✓ Falla por sistema de archivos de solo lectura (Read-only file system) | 0.3 s |
| consumo_memoria.py | error | ✓ Termina por límite de memoria, código 137 (corrida directa con docker run) | 0.4 s |

Hallazgo 1 (cerrado en b3faca9): el bucle tardó 15 s y no 5 s, porque el contenedor no tenía límite propio y solo Python lo cortaba a tiempo_max + 10. Ahora el comando dentro del contenedor es timeout tiempo_max; el bucle se detiene a 5.2 s.

Hallazgo 2: ejecutar_aislado devuelve solo ok o error, así que no registra el código de salida. Por eso el código 137 se obtuvo con docker run directamente.

Docker ps después de las corridas: sin contenedores sobrantes.
