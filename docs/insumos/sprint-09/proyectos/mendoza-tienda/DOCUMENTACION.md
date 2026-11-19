# Documentación del proyecto

**Nivel:** A (completa): reglas de negocio, requerimientos funcionales y caso de uso.

## Dominio

La tienda mantiene un catálogo de productos con precios en centavos y existencias enteras. El cliente agrega productos a un carrito, puede aplicar un cupón que cumpla sus condiciones y confirma el pedido. El sistema calcula el envío, registra las partidas y descuenta el inventario.

## Reglas de negocio

| ID | Regla |
|---|---|
| R01 | La cantidad agregada al carrito debe ser un entero mayor que cero. |
| R02 | La cantidad acumulada de un producto en el carrito no puede superar las existencias disponibles al agregarlo. |
| R03 | Un cupón solo se acepta si está activo y el subtotal alcanza su compra mínima. |
| R04 | El descuento aplicado es el porcentaje del subtotal indicado por el cupón y nunca supera el subtotal. |
| R05 | El envío cuesta 99 pesos cuando el subtotal previo al descuento es menor a 500 pesos y es gratis desde 500 pesos. |
| R06 | No se puede confirmar un pedido con el carrito vacío. |
| R07 | Al confirmar un pedido, se validan de nuevo todas las existencias antes de descontar ninguna; si una partida no tiene existencias suficientes, el inventario no cambia y el carrito se conserva. |

Cada regla está identificada también en el código mediante el mismo ID y tiene cobertura en `tests/test_tienda.py`.

## Requerimientos funcionales

| ID | Requerimiento |
|---|---|
| RF-01 | El sistema permite agregar al carrito un producto existente del catálogo con la cantidad solicitada. |
| RF-02 | Al confirmar el pedido, el sistema calcula y conserva el subtotal, el descuento, el envío y el total. |
| RF-03 | Al confirmar el pedido, el sistema crea un pedido con sus partidas y descuenta las unidades vendidas del inventario. |

## Caso de uso

| ID | Caso de uso |
|---|---|
| CU-01 | El cliente agrega productos disponibles del catálogo a su carrito, aplica un cupón vigente y confirma un pedido con número y total. |

## Qué hice, con mis palabras

<!-- Escribe aquí tus 3–5 líneas. -->
