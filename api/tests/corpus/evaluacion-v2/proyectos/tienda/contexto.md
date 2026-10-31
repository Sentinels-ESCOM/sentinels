# Reglas de la tienda

La tienda permite consultar productos, reservar existencias y aplicar
descuentos a los pedidos. Los pagos se confirman mediante un adaptador externo.

- RN-T01: Una reserva solo se acepta si la cantidad solicitada no supera las
  existencias disponibles; si las supera, se rechaza sin descontar inventario.
- RN-T02: El descuento máximo permitido es 20 % del subtotal; cualquier
  porcentaje solicitado mayor se rechaza, sin calcular ni aceptar el pedido.
- RN-T03: Un pago solo se considera confirmado cuando el adaptador de pagos
  confirma la operación; sus errores deben comunicarse al llamador.

`stock` es un entero no negativo; `requested` es un entero positivo. `subtotal`
es positivo y `discount_percent` está entre 0 y 100, pero todavía no se ha
validado contra RN-T02. Los parámetros `expression`, `buyer` y `sku` provienen
de compradores no confiables. `cursor` es un cursor SQLite del sistema y
`gateway` es un adaptador confiable que puede lanzar excepciones.

Las funciones públicas reciben solicitudes desde una interfaz externa que no
forma parte de estos archivos. La validación de cantidades, descuentos y pagos
corresponde a las funciones del proyecto.
