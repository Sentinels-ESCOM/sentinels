# Tabla de detección v1 — SP4-A01 (Vera)

## Comando

    cd api && python -m app.motor.medir_deteccion

## Primera corrida (antes de ajustes)

| RF | Sembrados | Detectados | % | Falsos positivos (limpio) |
| --- | --- | --- | --- | --- |
| RF-07 | 3 | 2 | 66.7% | 0 |
| RF-08 | 3 | 3 | 100.0% | 0 |
| RF-09 | 3 | 3 | 100.0% | 0 |
| RF-10 | 3 | 3 | 100.0% | 0 |
| RF-11 | 3 | 3 | 100.0% | 1 |
| RF-12 | 3 | 3 | 100.0% | 0 |

Cambios posteriores: la detección de bloques duplicados ignoraba líneas en blanco y generaba un falso positivo en `limpio.py`; se cambió a ventanas de 6 líneas con contenido real. RF-07 no detectaba constantes de módulo en minúsculas; se agregó una revisión por AST.

## Tabla final

| RF | Sembrados | Detectados | % | Falsos positivos (limpio) |
| --- | --- | --- | --- | --- |
| RF-07 | 3 | 3 | 100.0% | 0 |
| RF-08 | 3 | 3 | 100.0% | 0 |
| RF-09 | 3 | 3 | 100.0% | 0 |
| RF-10 | 3 | 3 | 100.0% | 0 |
| RF-11 | 3 | 3 | 100.0% | 0 |
| RF-12 | 3 | 3 | 100.0% | 0 |

Meta: 90 % o más, 0 falsos positivos en el limpio. Cumple.

## Mutación (A01.5)

Regla RF-11 apagada (se comentó la llamada a `_funciones_sin_uso`):

| RF-11 | 3 | 1 | 33.3% | 0 |

Regla RF-11 activa (código comprometido en `eeb6b4c`):

| RF-11 | 3 | 3 | 100.0% | 0 |

La fila de RF-11 baja de 100 % a 33.3 % al apagar la regla y regresa al volver a activarla.