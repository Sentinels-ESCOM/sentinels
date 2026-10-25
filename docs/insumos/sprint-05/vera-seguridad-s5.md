# Tabla de detección de seguridad y mutación (SP5-A01.5)

Fecha: 23 de octubre de 2026.
Corpus: api/tests/corpus/seguridad/ (de Mariana, en develop, commit 05d56d7). 18 casos sembrados y el archivo limpio.py.
Comando: cd api && python -m app.motor.medir_seguridad

## Tabla de detección

| RF | Sembrados | Detectados | % | Falsos positivos (limpio.py) |
| --- | --- | --- | --- | --- |
| RF-13 | 6 | 6 | 100.0% | 0 |
| RF-14 | 4 | 4 | 100.0% | 0 |
| RF-15 | 3 | 3 | 100.0% | 0 |
| RF-16 | 5 | 4 | 80.0% | 0 |

Meta: 90 % o más, 0 falsos positivos en el limpio. Resultado: RF-13, RF-14 y RF-15 la cumplen; RF-16 queda en 80 %. Se reporta el número real y no se ajustaron las reglas para llegar a 100 %.

## Caso no detectado

rf16_funciones_inseguras.py, línea 26: random.choices dentro de un return en la función generate_session_token. La regla de random de RF-16 solo revisa asignaciones a una variable cuyo nombre contiene "token", así que no lo marca. Es un límite conocido de la regla, no un error de la prueba.

## Mutación

Mutación de salida: al presentar la tabla se descartan los hallazgos de RF-13. RF-13 baja de 100 % a 0 %; los demás RF no cambian.

Mutación real: la prueba `test_mutacion_real_rf13_apagada` (api/tests/test_motor.py) apaga `_analizar_seguridad` filtrando RF-13 con monkeypatch. Antes de apagarla, verifica que el corpus sí produce hallazgos de RF-13 (control). Con la regla apagada, no queda ninguno.

| RF | Sembrados | Detectados | % | Falsos positivos (limpio.py) |
| --- | --- | --- | --- | --- |
| RF-13 | 6 | 0 | 0.0% | 0 |
| RF-14 | 4 | 4 | 100.0% | 0 |
| RF-15 | 3 | 3 | 100.0% | 0 |
| RF-16 | 5 | 4 | 80.0% | 0 |

La fila de RF-13 baja de 100 % a 0 % con la mutación y los demás RF no cambian.

## Limitaciones

- La coincidencia acepta una diferencia de ±1 línea, igual que en el Sprint 4.
- El dato "de afuera" solo sigue asignaciones dentro del mismo ámbito; no detecta datos que pasan por varias funciones, listas o atributos.
- RF-16 con random solo marca asignaciones a una variable con "token" en el nombre; no cubre random dentro de un return.
- Los falsos positivos se miden solo en limpio.py.

## Evidencia

- api/app/motor/medir_seguridad.py (el script que genera las tablas)
- La salida del comando anterior, pegada en la descripción del PR.
