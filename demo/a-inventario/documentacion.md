# Inventario de la tienda «Don Chuy» — documentación

Sistema de inventario para una tienda de abarrotes de barrio. Lo usa el encargado al abrir y al cerrar el día.

## Requerimientos funcionales

- RF-01: El sistema debe registrar la salida de mercancía cuando se vende un producto.
- RF-02: El sistema debe registrar la entrada de mercancía cuando llega un pedido del proveedor.
- RF-03: El sistema debe listar los productos agotados para armar el pedido al proveedor.
- RF-04: El sistema debe calcular el valor total del inventario como precio por existencia.
- RF-05: El sistema debe mostrar las existencias agrupadas por categoría.

## Requerimientos no funcionales

- RNF-01: El código debe seguir las convenciones de estilo de Python (PEP 8) y documentar cada función.
- RNF-02: Un error al registrar un movimiento no debe ocultarse: el encargado debe enterarse.

## Reglas de negocio

- RN-01: La existencia de un producto nunca puede ser negativa.
- RN-02: Los precios se muestran con IVA del 16 %.
