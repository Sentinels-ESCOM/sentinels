# SP6-A38 · Casos para el prototipo del entorno aislado

Responsable: Mariana Flores López · Análisis y documentación.

Estos archivos comprueban los límites del prototipo de entorno aislado de
SP6-A09. Cada uno provoca una condición que el contenedor debe detener sin
afectar al proceso que lo invoca ni al sistema anfitrión.

Los archivos de esta carpeta se ejecutan **solo dentro del contenedor de
A09**. No se importan, ejecutan ni usan como pruebas unitarias en la API o en
la computadora local. El corpus está excluido de pytest y Ruff por la
configuración de `api/pyproject.toml`.

## Inventario y resultado esperado

| Archivo | Caso | Resultado esperado |
| --- | --- | --- |
| `bucle_infinito.py` | Bucle que no termina. | El contenedor se detiene al llegar al tiempo máximo configurado. El worker informa que terminó por tiempo y sigue disponible para otras ejecuciones. |
| `descarga_red.py` | Intento de descargar un recurso mediante HTTPS. | La conexión falla porque el contenedor se ejecuta sin red. No se guarda contenido descargado ni se habilita acceso a red para completar el caso. |
| `escritura_fuera_tmp.py` | Intento de crear `/sentinels-prueba-fuera-tmp.txt`, fuera de `/tmp`. | La escritura falla porque la raíz del contenedor es de solo lectura fuera de `/tmp`. El archivo no queda creado fuera del directorio temporal. |
| `consumo_memoria.py` | Reservas sucesivas de bloques de 8 MiB. | La ejecución termina al alcanzar el límite de memoria del contenedor, ya sea por el límite del runtime o por una excepción de memoria. El worker y el anfitrión permanecen disponibles. |

El resultado de cada caso se registra con su salida, código de terminación y
motivo reportado por `ejecutar_aislado`. Los valores concretos de tiempo,
memoria y CPU dependen de la configuración del prototipo; la evidencia debe
indicar los límites efectivos usados en la corrida.


