# Biblioteca: préstamos, devoluciones y multas

Proyecto de prueba pequeño, escrito para el proyecto Sentinels. Sirve para comprobar qué tan bien
Sentinels lee la documentación y el código de un sistema con reglas de negocio. No es un sistema real.

## Qué es

Un programa de Python que lleva el préstamo de libros de una biblioteca: da de alta libros y socios,
presta, recibe devoluciones y cobra multas por retraso. Los datos viven en memoria; no usa red,
base de datos ni interfaz web.

## Cómo correrlo

Requiere Python 3.12 (también corre en 3.11). Desde esta carpeta:

```
python demo.py
python -m pytest -q
```

`demo.py` imprime un recorrido: un préstamo, el rechazo de un libro de consulta, una devolución tardía
con su multa, el rechazo por multa pendiente y el préstamo después de pagar.

## Qué contiene

- `biblioteca/catalogo.py`: libros, socios, búsqueda y apartados.
- `biblioteca/prestamos.py`: préstamos y devoluciones con las reglas de negocio.
- `biblioteca/multas.py`: cálculo y registro de multas.
- `demo.py`: el recorrido de demostración.
- `tests/`: pruebas de `pytest`.
- `DOCUMENTACION.md`: la documentación del sistema (nivel A).
- `ESPERADO.md`: lo que se espera que Sentinels encuentre. Se escribió antes de subir el proyecto.

## De dónde salió

Escrito para el proyecto Sentinels (ESCOM-IPN), sprint 9. Todos los nombres de personas, libros y
códigos son inventados.

## Qué hice, con mis palabras

(lo escribe Luis)
