# SP8-A09 · Validación local con Docker (SP8-A09.1)

**Autor:** Sergio Vera · **Rama:** feat/nucleo/entorno-servidor

## Qué hace el script

herramientas/validar-local.sh corre, para cada función del conjunto de validación de Mariana (api/tests/corpus/validacion/), la corrección correcta y la saboteada dentro del contenedor de pruebas, sin red y con límites de CPU, memoria y tiempo. Aplica cada parche sobre una copia temporal, así que el corpus no se modifica.

## Estado (SP8-A09.1)

- Hecho: script y salida real en la computadora de Sergio.
- Pendiente: corrida en otra computadora. No se hizo; se pide el jueves con el voto del equipo.

## Salida (corrida de Sergio)

```
f01_sql_fstring correcta: conserva  nombres_fallidos=[]
f01_sql_fstring saboteada: rompe 1  nombres_fallidos=['app/test_original.py::test_rol_autor_ordenado']
f02_concatenacion_bucle correcta: conserva  nombres_fallidos=[]
f02_concatenacion_bucle saboteada: rompe 2  nombres_fallidos=['app/test_original.py::test_varias_etiquetas', 'app/test_original.py::test_omite_vacias']
f03_range_len correcta: conserva  nombres_fallidos=[]
f03_range_len saboteada: rompe 2  nombres_fallidos=['app/test_original.py::test_dos_productos', 'app/test_original.py::test_un_producto']
f04_membresia_lista correcta: conserva  nombres_fallidos=[]
f04_membresia_lista saboteada: rompe 2  nombres_fallidos=['app/test_original.py::test_conserva_orden', 'app/test_original.py::test_conserva_repetidos']
f05_append_bucle correcta: conserva  nombres_fallidos=[]
f05_append_bucle saboteada: rompe 1  nombres_fallidos=['app/test_original.py::test_omite_negativos']
f06_default_mutable correcta: conserva  nombres_fallidos=[]
f06_default_mutable saboteada: rompe 1  nombres_fallidos=['app/test_original.py::test_devuelve_la_misma_lista']
f07_except_amplio correcta: conserva  nombres_fallidos=[]
f07_except_amplio saboteada: rompe 1  nombres_fallidos=['app/test_original.py::test_texto_invalido']
f08_comparacion_boolean correcta: conserva  nombres_fallidos=[]
f08_comparacion_boolean saboteada: rompe 2  nombres_fallidos=['app/test_original.py::test_sin_autoria', 'app/test_original.py::test_sin_borrador']
f09_token_hardcodeado: sin pruebas (A06 las genera); se omite
f10_ruta_sin_validar: sin pruebas (A06 las genera); se omite
```

## Salida (otra computadora): PENDIENTE, no ejecutada
