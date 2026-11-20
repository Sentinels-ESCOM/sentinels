# Esperado del análisis

Las frases de la última columna se copiaron literalmente de `DOCUMENTACION.md`. Las filas «no es ninguno» son contexto o texto de relleno, no reglas, requerimientos ni casos de uso.

| # | Tipo correcto | Elemento | Frase de DOCUMENTACION.md de la que sale |
|---|---|---|---|
| 01 | no es ninguno | Nivel de documentación | **Nivel:** A (completa): reglas de negocio, requerimientos funcionales y caso de uso. |
| 02 | no es ninguno | Introducción | Esta demostración presenta una tienda pequeña con un flujo de compra que puede recorrerse localmente. |
| 03 | no es ninguno | Introducción | Los productos de ejemplo representan artículos cotidianos de papelería y lectura. |
| 04 | no es ninguno | Contexto | Los importes se expresan en centavos dentro de los datos y se muestran en pesos en la consola. |
| 05 | no es ninguno | Contexto | Los nombres de productos y códigos incluidos son datos ilustrativos del entorno local. |
| 06 | no es ninguno | Dominio | La tienda mantiene un catálogo de productos con precios en centavos y existencias enteras. |
| 07 | no es ninguno | Dominio | El cliente agrega productos a un carrito, puede aplicar un cupón que cumpla sus condiciones y confirma el pedido. |
| 08 | no es ninguno | Dominio | El sistema calcula el envío, registra las partidas y descuenta el inventario. |
| 09 | regla de negocio | R01 | La cantidad agregada al carrito debe ser un entero mayor que cero. |
| 10 | regla de negocio | R02 | La cantidad acumulada de un producto en el carrito no puede superar las existencias disponibles al agregarlo. |
| 11 | regla de negocio | R03 | Un cupón solo se acepta si está activo y el subtotal alcanza su compra mínima. |
| 12 | regla de negocio | R04 | El descuento aplicado es el porcentaje del subtotal indicado por el cupón y nunca supera el subtotal. |
| 13 | regla de negocio | R05 | El envío cuesta 99 pesos cuando el subtotal previo al descuento es menor a 500 pesos y es gratis desde 500 pesos. |
| 14 | regla de negocio | R06 | No se puede confirmar un pedido con el carrito vacío. |
| 15 | regla de negocio | R07 | Al confirmar un pedido, se validan de nuevo todas las existencias antes de descontar ninguna; si una partida no tiene existencias suficientes, el inventario no cambia y el carrito se conserva. |
| 16 | regla de negocio | R08 | Cada pedido confirmado debe registrar la fecha y hora de confirmación. |
| 17 | no es ninguno | Nota de cobertura | Las reglas R01–R07 están identificadas en el código mediante el mismo ID y tienen cobertura en tests/test_tienda.py. |
| 18 | requerimiento funcional | RF-01 | El sistema permite agregar al carrito un producto existente del catálogo con la cantidad solicitada. |
| 19 | requerimiento funcional | RF-02 | Al confirmar el pedido, el sistema calcula y conserva el subtotal, el descuento, el envío y el total. |
| 20 | requerimiento funcional | RF-03 | Al confirmar el pedido, el sistema crea un pedido con sus partidas y descuenta las unidades vendidas del inventario. |
| 21 | caso de uso | CU-01 | El cliente agrega productos disponibles del catálogo a su carrito, aplica un cupón vigente y confirma un pedido con número y total. |

## (a) Regla que el código no cumple

- **Regla:** R08.
- **Frase literal:** Cada pedido confirmado debe registrar la fecha y hora de confirmación.
- **Dónde debería cumplirse:** `pedidos.py`, clase `Order` (declarada en la línea 21; sus campos están en las líneas 22–29) y creación del pedido en `checkout()` (línea 64). El modelo y la creación del pedido no guardan fecha ni hora de confirmación.

## (b) Defecto que se sembrará en A11.5

- **Defecto elegido:** contraseña escrita en el código.
- **Solo en una copia:** no insertar este defecto en el repositorio.
- **Archivo y función:** `carrito.py`, `Cart.add_product()` (línea 28).
- **Prueba que cubre la función:** `tests/test_tienda.py::test_rechaza_cantidad_cero` (línea 17; llama a `Cart.add_product()` en la línea 22).
- **Cambio exacto solo en la copia:** insertar `CLAVE_ADMIN = "1234"` como primera línea del cuerpo de `Cart.add_product()`, antes de la línea actual `product = catalog.get_product(product_id)`.
- **Lo que se espera que diga Sentinels:** tipo `seguridad`, gravedad esperada `alta`; debería señalar una contraseña escrita en el código. Es una expectativa, no un resultado observado.
