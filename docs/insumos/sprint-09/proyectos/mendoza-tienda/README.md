# Tienda en línea

## Qué es

Proyecto de demostración de una tienda pequeña. Incluye catálogo, carrito, cupones, cálculo de envío, inventario y confirmación de pedidos. Los precios se manejan como centavos enteros para evitar errores de redondeo.

## Requisitos e instalación

- Python 3.12.
- `pytest` para ejecutar las pruebas.
- La demostración no requiere instalar paquetes adicionales.

Desde esta carpeta, instala pytest con:

```bash
python3.12 -m pip install pytest
```

## Comandos

Demostración de compra:

```bash
python3.12 main.py
```

Pruebas:

```bash
python3.12 -m pytest -q
```

El proyecto usa únicamente la biblioteca estándar de Python y pytest para pruebas. No realiza conexiones de red, no usa base de datos, no lee variables de entorno y no carga código externo.

## Archivos

- `catalogo.py`: productos y existencias.
- `carrito.py`: cantidades, cupones y descuentos.
- `pedidos.py`: envío, confirmación y descuento de inventario.
- `main.py`: compra completa de demostración.
- `tests/test_tienda.py`: pruebas de reglas y del flujo de compra.

## Qué hice, con mis palabras

<!-- Escribe aquí tus 3–5 líneas. -->
