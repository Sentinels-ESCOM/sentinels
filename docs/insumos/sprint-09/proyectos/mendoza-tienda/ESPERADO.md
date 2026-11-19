# Esperado del análisis

**Formato provisional, a confirmar con la guía de la sección 8.**

Este archivo se preparó a partir de la documentación y el código, antes de consultar Sentinels. Si la guía oficial establece otros tipos, campos o criterios de correspondencia, habrá que adaptar esta tabla y volver a revisar cada expectativa manualmente.

Las frases de origen se copiaron literalmente de `DOCUMENTACION.md`. La categoría esperada indica el tipo que Sentinels debería asignar.

| ID | Tipo | Expectativa | Frase de origen (literal) | Dónde está |
|---|---|---|---|---|
| E01 | regla de negocio | La cantidad agregada al carrito debe ser un entero mayor que cero. | «La cantidad agregada al carrito debe ser un entero mayor que cero.» | `DOCUMENTACION.md` — R01 |
| E02 | regla de negocio | La cantidad acumulada de un producto en el carrito no puede superar las existencias disponibles al agregarlo. | «La cantidad acumulada de un producto en el carrito no puede superar las existencias disponibles al agregarlo.» | `DOCUMENTACION.md` — R02 |
| E03 | regla de negocio | Un cupón solo se acepta si está activo y el subtotal alcanza su compra mínima. | «Un cupón solo se acepta si está activo y el subtotal alcanza su compra mínima.» | `DOCUMENTACION.md` — R03 |
| E04 | regla de negocio | El descuento aplicado es el porcentaje del subtotal indicado por el cupón y nunca supera el subtotal. | «El descuento aplicado es el porcentaje del subtotal indicado por el cupón y nunca supera el subtotal.» | `DOCUMENTACION.md` — R04 |
| E05 | regla de negocio | El envío cuesta 99 pesos cuando el subtotal previo al descuento es menor a 500 pesos y es gratis desde 500 pesos. | «El envío cuesta 99 pesos cuando el subtotal previo al descuento es menor a 500 pesos y es gratis desde 500 pesos.» | `DOCUMENTACION.md` — R05 |
| E06 | regla de negocio | No se puede confirmar un pedido con el carrito vacío. | «No se puede confirmar un pedido con el carrito vacío.» | `DOCUMENTACION.md` — R06 |
| E07 | regla de negocio | Al confirmar un pedido, se validan de nuevo todas las existencias antes de descontar ninguna; si una partida no tiene existencias suficientes, el inventario no cambia y el carrito se conserva. | «Al confirmar un pedido, se validan de nuevo todas las existencias antes de descontar ninguna; si una partida no tiene existencias suficientes, el inventario no cambia y el carrito se conserva.» | `DOCUMENTACION.md` — R07 |
| E08 | requerimiento funcional | El sistema permite agregar al carrito un producto existente del catálogo con la cantidad solicitada. | «El sistema permite agregar al carrito un producto existente del catálogo con la cantidad solicitada.» | `DOCUMENTACION.md` — RF-01 |
| E09 | requerimiento funcional | Al confirmar el pedido, el sistema calcula y conserva el subtotal, el descuento, el envío y el total. | «Al confirmar el pedido, el sistema calcula y conserva el subtotal, el descuento, el envío y el total.» | `DOCUMENTACION.md` — RF-02 |
| E10 | requerimiento funcional | Al confirmar el pedido, el sistema crea un pedido con sus partidas y descuenta las unidades vendidas del inventario. | «Al confirmar el pedido, el sistema crea un pedido con sus partidas y descuenta las unidades vendidas del inventario.» | `DOCUMENTACION.md` — RF-03 |
| E11 | caso de uso | El cliente agrega productos disponibles del catálogo a su carrito, aplica un cupón vigente y confirma un pedido con número y total. | «El cliente agrega productos disponibles del catálogo a su carrito, aplica un cupón vigente y confirma un pedido con número y total.» | `DOCUMENTACION.md` — CU-01 |

## Qué hice, con mis palabras

<!-- Escribe aquí tus 3–5 líneas. -->
