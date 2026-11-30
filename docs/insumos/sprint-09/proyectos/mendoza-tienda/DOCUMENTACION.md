# Documentación del proyecto

**Nivel:** A (completa): reglas de negocio, requerimientos funcionales y caso de uso.

## Introducción

Esta demostración presenta una tienda pequeña con un flujo de compra que puede recorrerse localmente.
Los productos de ejemplo representan artículos cotidianos de papelería y lectura.

## Contexto

Los importes se expresan en centavos dentro de los datos y se muestran en pesos en la consola.
Los nombres de productos y códigos incluidos son datos ilustrativos del entorno local.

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
| R08 | Cada pedido confirmado debe registrar la fecha y hora de confirmación. |

Las reglas R01–R07 están identificadas en el código mediante el mismo ID y tienen cobertura en tests/test_tienda.py.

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
