# Tabla de detección de seguridad, antes y después (SP6-A14.4)

Corpus: api/tests/corpus/seguridad/ (18 casos sembrados y limpio.py).
Comando: cd api && python -m app.motor.medir_seguridad
Antes: develop en 4c0d1b4 (estado al cierre del Sprint 5).
Después: feat/nucleo/motor-seguridad-s6 en f2ec0cc (con A14.1, A14.2 y A14.3).

## Antes

| RF | Sembrados | Detectados | % | Falsos positivos (limpio.py) |
| --- | --- | --- | --- | --- |
| RF-13 | 6 | 6 | 100.0% | 0 |
| RF-14 | 4 | 4 | 100.0% | 0 |
| RF-15 | 3 | 3 | 100.0% | 0 |
| RF-16 | 5 | 4 | 80.0% | 0 |

## Después

| RF | Sembrados | Detectados | % | Falsos positivos (limpio.py) |
| --- | --- | --- | --- | --- |
| RF-13 | 6 | 6 | 100.0% | 0 |
| RF-14 | 4 | 4 | 100.0% | 0 |
| RF-15 | 3 | 3 | 100.0% | 0 |
| RF-16 | 5 | 5 | 100.0% | 0 |

## Lectura

RF-16 sube de 4 de 5 a 5 de 5 con A14.2: random dentro de generar_token ya se marca. Ningún otro RF cambia y limpio.py sigue sin falsos positivos. La regla de E501 (A14.3) no aparece en la tabla porque el medidor solo cuenta RF-13 a RF-16.

## Mutación

Las filas de mutación de salida no cambian: RF-13 baja de 100 % a 0 % al descartar sus hallazgos al presentar la tabla. La mutación real con monkeypatch sigue en tests/test_motor.py (test_mutacion_real_rf13_apagada).

## Evidencia

- Salida de la tabla antes: develop 4c0d1b4.
- Salida de la tabla después: rama feat/nucleo/motor-seguridad-s6.
