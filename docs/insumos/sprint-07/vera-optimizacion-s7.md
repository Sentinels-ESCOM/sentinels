# SP7-A01 · Detección de patrones ineficientes (estado)

## Estado al cierre del sábado 7-nov

- A01.1 ✓ concatenación en bucle y range(len(x)) cuando el índice se usa como x[i]. El caso de Mariana (rf18_range_len.py, línea 6, sin x[i]) queda xfail porque su esperado contradice la guía; se pidió corregir el corpus.
- A01.2 ✓ in sobre una lista creada en el archivo dentro de un bucle. El caso de parámetro de Mariana (rf18_in_lista_bucle.py) queda xfail hasta decisión de Mariana y Luis Fernando.
- A01.3 parcial: caso negativo como prueba propia (test_optimizacion_in.py); el archivo del corpus lo pedimos a Mariana.

## A01.4 · Tabla de detección RF-18 (corpus de Mariana, SP7-A24)

| Caso | Resultado | Esperado |
| --- | --- | --- |
| limpio.py | PASSED (0 hallazgos) | 0 |
| rf18_append_bucle.py | PASSED | detectado |
| rf18_concatenacion_bucle.py | PASSED | detectado |
| rf18_in_lista_bucle.py | XFAIL (pendiente, decisión con Mariana y Luis) | detectado |
| rf18_range_len.py | XFAIL (pendiente, decisión con Mariana y Luis) | detectado |

Detectados: 3 de 5 casos; falsos positivos en limpio: 0.
Antes (Sprint 6): RF-18 no existía.
Después (SP7-A01.4): 3 de 5, con los dos pendientes documentados.