# Comparación real de modelos — SP2-A10

Fecha local: 29-sep-2026; inicio UTC: 2026-09-30T03:11:50.143441+00:00. Python 3.12.8.
Responsable: Mauricio Santiago De Luis. Temperatura 0, sin reintentos; 1,024 tokens de salida por
llamada, 5,120 por análisis, timeout HTTP 30 s y servicio 35 s; pausa de 15 s entre consultas.
Datos de entrada: cinco hallazgos del corpus sintético, sin importar ni ejecutar sus archivos.

Se compara integración (formato e identidad), disponibilidad y latencia; no precisión semántica.
Los fallos se cuentan como **sin salida válida**, no como JSON mal formado devuelto por el modelo.
La latencia de los fallos es tiempo hasta el error/timeout, no tiempo hasta una explicación.

| Ronda | Modelo Gemini 3.5 | Archivo:línea · regla | Formato e identidad válidos | Tiempo ms | HTTP |
|---|---|---|---|---:|---|
| 1 | flash-lite | 01_nombres_incorrectos.py:3 · RF-07 | Sí | 1560 | 200 |
| 1 | flash-lite | 02_sin_docstrings.py:4 · RF-08 | Sí | 1042 | 200 |
| 1 | flash-lite | 03_eval_inseguro.py:20 · RF-13 | Sí | 1550 | 200 |
| 1 | flash-lite | 04_sql_fstring.py:9 · RF-14 | Sí | 1543 | 200 |
| 1 | flash-lite | 05_contrasena_hardcodeada.py:5 · RF-15 | Sí | 1318 | 200 |
| 1 | flash | 01_nombres_incorrectos.py:3 · RF-07 | Sí | 27991 | 200 |
| 1 | flash | 02_sin_docstrings.py:4 · RF-08 | No (sin respuesta) | 30124 | Sin HTTP |
| 1 | flash | 03_eval_inseguro.py:20 · RF-13 | No (sin respuesta) | 30108 | Sin HTTP |
| 1 | flash | 04_sql_fstring.py:9 · RF-14 | No (sin respuesta) | 27840 | 503 |
| 1 | flash | 05_contrasena_hardcodeada.py:5 · RF-15 | No (sin respuesta) | 30124 | Sin HTTP |
| 2 | flash-lite | 01_nombres_incorrectos.py:3 · RF-07 | Sí | 1583 | 200 |
| 2 | flash-lite | 02_sin_docstrings.py:4 · RF-08 | Sí | 1533 | 200 |
| 2 | flash-lite | 03_eval_inseguro.py:20 · RF-13 | Sí | 1675 | 200 |
| 2 | flash-lite | 04_sql_fstring.py:9 · RF-14 | Sí | 1814 | 200 |
| 2 | flash-lite | 05_contrasena_hardcodeada.py:5 · RF-15 | Sí | 1732 | 200 |
| 2 | flash | 01_nombres_incorrectos.py:3 · RF-07 | No (sin respuesta) | 30140 | Sin HTTP |
| 2 | flash | 02_sin_docstrings.py:4 · RF-08 | No (sin respuesta) | 30140 | Sin HTTP |
| 2 | flash | 03_eval_inseguro.py:20 · RF-13 | No (sin respuesta) | 28170 | 503 |
| 2 | flash | 04_sql_fstring.py:9 · RF-14 | No (sin respuesta) | 25354 | 503 |
| 2 | flash | 05_contrasena_hardcodeada.py:5 · RF-15 | No (sin respuesta) | 20996 | 503 |

Flash-Lite: **10/10 válidos**, promedio 1,535 ms; mediana 1,555 ms; intervalo 1,042–1,814 ms.
Flash: **1/10 válido** durante esta medición; sus fallos no demuestran indisponibilidad permanente.

Con el tope de 5,120 se reservan cinco bloques de 1,024, independientemente de que la respuesta real
use menos tokens. Los tokens comunicados por Google se conservan por solicitud en el archivo JSON;
para solicitudes sin respuesta no se conoce el consumo y no se contabiliza como cero.
Google reportó 3,832 tokens totales en las diez respuestas de Flash-Lite y 1,133 en la única respuesta
de Flash. Este último valor es un subtotal observado, no el consumo completo de sus diez intentos.

[Datos originales, respuestas y hashes](comparativa-2026-09-29.json). Se conservan las 20 filas y no
se descartan fallos para favorecer al candidato seleccionado. Las dos rondas muestran variación aun
con temperatura 0. La muestra es pequeña y corresponde a una sola fecha/red.

## Revisión humana pendiente

Las salidas no se convierten en esperados de A21. En particular, la explicación de docstrings de
Flash-Lite en la primera ronda menciona también el constructor además de la clase señalada; revisar
con Sergio y Mary si esa ampliación cumple el alcance de un solo hallazgo. La validación estructural
no puede certificar ausencia de alucinaciones, español correcto ni exactitud técnica completa.

## Conclusión técnica

Seleccionar `gemini-3.5-flash-lite` como valor predeterminado de desarrollo por su disponibilidad
observada, JSON aceptado y menor latencia. Mantener el adaptador configurable y el proveedor simulado
para CI. La aceptación de la ADR aún requiere votación y cuotas reales del proyecto.
