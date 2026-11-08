# SP7-A01 · Detección de patrones ineficientes (estado)

- A01.1 y A01.2: no hechas. Falta el corpus de optimización de Mariana (SP7-A24), y la guía pide escribir primero las pruebas con sus líneas esperadas.
- A01.3: no hecha, por la misma razón.
- A01.4: no hecha. Sin corpus no hay tabla de detección antes ni después.
- A01.5 y el resto: no hechas.

Estado al 7-nov 18:30: el corpus de Mariana no ha llegado. Pendiente desde el jueves 5.

## Estado al cierre del sábado 7-nov

- A01.1 parcial: concatenación en bucle ✓. range(len(x)) pendiente: el corpus de Mariana marca la línea 6 de rf18_range_len.py, pero la guía dice que se marca solo si el índice se usa como x[i]. Pregunta enviada a Mariana y Luis Fernando; el caso queda como xfail hasta que respondan.
- A01.2 ✓ in sobre una lista creada en el archivo dentro de un bucle (commit de este paso). El caso de parámetro de Mariana (rf18_in_lista_bucle.py) queda xfail hasta decisión de Mariana y Luis Fernando.
- A01.3 parcial: corpus de optimización presente en tests/corpus/optimizacion; falta el caso negativo.
- A01.4 pendiente: tabla antes y después.
