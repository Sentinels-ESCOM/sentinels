# Conjunto de validación de alternativas (SP7-A23)

Este conjunto es una referencia escrita antes de invocar un modelo. Cada carpeta
contiene una función pequeña con un hallazgo, `original.py`, una corrección en
`correcta.diff`, una alternativa que elimina el hallazgo pero rompe el contrato
en `saboteada.diff` y su decisión en `esperado.json`.

Las ocho carpetas con `test_original.py` tienen tres pruebas manuales que pasan
con el original. Al aplicar `correcta.diff`, esas mismas pruebas deben conservar
el comportamiento; al aplicar `saboteada.diff`, al menos una debe fallar. Las
carpetas `f09_token_hardcodeado` y `f10_ruta_sin_validar` se dejan sin pruebas
deliberadamente para que A06 ejercite la generación de pruebas.

Las funciones son puras o reciben dependencias simulables; no usan red ni
escriben fuera de su carpeta.

## Lista de funciones sembradas

**Seguridad**
* `f01_sql_fstring`: Concatenación insegura en consulta SQL (Inyección SQL).
* `f09_token_hardcodeado`: *(Sin pruebas)* Secreto embebido en el código.
* `f10_ruta_sin_validar`: *(Sin pruebas)* Construcción de ruta sin contener el directorio base (Path Traversal).

**Optimización**
* `f02_concatenacion_bucle`: Construcción ineficiente de texto con `+=` en un bucle.
* `f04_membresia_lista`: Búsqueda lineal repetida verificando membresía en una lista.

**Buenas Prácticas e Idiomáticas**
* `f03_range_len`: Recorrido indexado evitable con `range(len())`.
* `f05_append_bucle`: Transformación ineficiente de listas con `append` repetido (en lugar de comprensión).
* `f06_default_mutable`: Acumulador con valor por defecto mutable (uso de lista vacía `[]` como default).
* `f07_except_amplio`: Manejo de errores excesivamente amplio (`except Exception`).
* `f08_comparacion_booleana`: Comparación booleana redundante (`== True`).