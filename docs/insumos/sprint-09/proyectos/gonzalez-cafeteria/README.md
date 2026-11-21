# Cafetería: pedidos, combos y promociones

Proyecto de prueba pequeño, escrito para el proyecto Sentinels (SP9-A14). Sirve para comprobar qué tan
bien Sentinels lee la documentación y el código de un sistema con reglas de negocio. No es un sistema
real.

## Qué es

Un programa de Python que lleva los pedidos de una cafetería: arma un pedido con productos del menú,
revisa que haya existencias, aplica los combos y el 2x1 en café americano, cobra el empaque de los
pedidos para llevar e imprime el ticket. Los datos viven en memoria; no usa red, base de datos ni
interfaz web.

## Cómo correrlo

Requiere Python 3.12 (también corre en 3.11) y `pytest`. Desde esta carpeta:

```
python demo.py
python -m pytest -q
```

`demo.py` imprime cuatro recorridos: un pedido de lunes con combo y 2x1, el mismo pedido un viernes
para llevar, un pedido donde las promociones llegan al tope de descuento y los pedidos que la
cafetería no acepta.

## Qué contiene

- `cafeteria/reglas.py`: los límites y porcentajes del negocio.
- `cafeteria/menu.py`: el menú, los productos y las existencias del día.
- `cafeteria/promociones.py`: combos, 2x1 y tope de descuento.
- `cafeteria/pedidos.py`: agregar, quitar y cobrar un pedido.
- `cafeteria/ticket.py`: el ticket impreso.
- `demo.py`: el recorrido de demostración.
- `tests/`: pruebas de `pytest`.
- `DOCUMENTACION.md`: lo que el dueño de la cafetería pidió del sistema (nivel C: solo requerimientos).

## Cómo hacer el zip para Sentinels

Sin `ESPERADO.md`, `PRUEBA.md` ni `capturas/` (Sentinels no debe ver las respuestas). En PowerShell,
desde `docs/insumos/sprint-09/proyectos/`:

```
Compress-Archive -Path gonzalez-cafeteria\cafeteria, gonzalez-cafeteria\tests, gonzalez-cafeteria\demo.py, gonzalez-cafeteria\README.md -DestinationPath $HOME\Desktop\cafeteria.zip
```

## De dónde salió

Escrito para el proyecto Sentinels (ESCOM-IPN), sprint 9, con ayuda de una IA; no se copió de ningún
repositorio. Todos los nombres de personas y productos son inventados.

## Qué hice, con mis palabras

Es un programa que lleva los pedidos de una cafetería: arma el pedido, revisa que haya existencias, aplica los combos y el 2x1 y cobra el empaque si es para llevar.
Puse las reglas del negocio en un solo archivo (reglas.py) para que fuera fácil encontrarlas y probarlas.
Para saber que funciona corro demo.py, que imprime varios pedidos, y pytest, que revisa cada regla con totales que calculé anteriormente.
