# Prototipo del entorno aislado (SP6-A09)

Rama: feat/nucleo/entorno-aislado (código en 185925b; pruebas en 00e8ddd y 185925b).
Entorno: macOS, Docker Desktop, versión del motor 29.6.2, imagen python:3.12-slim.

## Estado de las subactividades

- A09.1 ✓ ejecutar_aislado(archivo, tiempo_max) corre el archivo en un contenedor con --network none, --cpus 0.5, --memory 128m, --pids-limit 64, --read-only, --tmpfs /tmp, --user 65534:65534 y el archivo montado solo lectura. El contenedor se elimina al terminar, incluso si hay timeout.
- A09.2 ✗ Pendiente. Los casos de Mariana (A38, bucle infinito, descarga, escritura fuera de /tmp y consumo de memoria) no estaban en develop al cierre del sábado 31. Causa registrada; se completará cuando lleguen.
- A09.3 ✓ Con SANDBOX_ENABLED=false responde «entorno aislado apagado» sin llamar a Docker. Prueba: tests/test_aislado.py::test_sandbox_apagado_responde_sin_docker.
- A09.4 ✓ Este documento: comandos, salidas y opciones para producción.

## Salidas

- Bucle infinito (prueba propia en tests/test_aislado.py): «tiempo agotado» en 5 s; sin contenedores sobrantes después.
- Suite completa: 770 passed.

## Dónde podría correr en producción (para ADR-0003)

- Render no ofrece Docker dentro del servicio web, así que la ejecución no puede quedar allí tal como está.
- Opción A: un servicio separado que solo ejecute contenedores, con el mismo comando. Costo por confirmar.
- Opción B: una máquina dedicada con Docker, llamada desde la API. Costo por confirmar.
- Mientras tanto, la ejecución sigue apagada en Render (SANDBOX_ENABLED=false).
