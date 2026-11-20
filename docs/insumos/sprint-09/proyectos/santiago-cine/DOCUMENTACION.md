# Especificación funcional del sistema de taquilla de cine

Este documento recopila la especificación de requerimientos para el sistema de punto de venta y taquilla de Cine Sentinels. Fue redactado para el equipo de desarrollo con la finalidad de establecer con claridad lo que la aplicación debe ofrecer a los clientes y al personal de taquilla. Agradecemos cordialmente a todos nuestros visitantes por hacer de Cine Sentinels su lugar favorito para disfrutar el séptimo arte.

## Operación de cartelera y selección de sala

El sistema debe mostrar la cartelera de películas con sus horarios, salas y clasificaciones disponibles para consulta del cliente. Para cada sala asignada, el sistema debe presentar el mapa de asientos indicando con precisión cuáles lugares están libres, cuáles están ocupados y cuáles se encuentran fuera de servicio por mantenimiento. Cuando un usuario elija su película, el sistema debe verificar que no se vendan boletos a menos de 5 minutos de iniciar la función ni para horarios que ya hayan comenzado.

Los datos de las funciones y los asientos se manejan en memoria local para agilizar las operaciones del cajero durante las horas pico de asistencia.

## Venta de boletos, tarifas y restricciones

Durante el proceso de compra en taquilla, el sistema debe validar que ningún cliente pueda adquirir más de 8 boletos en una misma transacción para evitar el acaparamiento. Asimismo, el sistema debe impedir la venta de boletos a menores de 18 años cuando la función corresponda a una película con clasificación C, requiriendo la confirmación de mayoría de edad de todos los asistentes.

En cuanto a las tarifas, el sistema debe calcular el precio base diferenciando entre sala tradicional y sala VIP. El sistema debe aplicar automáticamente un descuento del 30% en boletos de salas tradicionales para las funciones en día miércoles, excluyendo de este beneficio a las salas de tipo VIP. Al momento de confirmar la transacción, el sistema debe rechazar la compra si alguno de los asientos seleccionados ya fue reservado o está en mantenimiento, garantizando que no se aparte ningún lugar si la reserva no es completa.

Al finalizar la operación, el sistema debe registrar la venta de boletos emitiendo un ticket digital con folio único, fecha de compra, horario de función y desglose del impuesto al valor agregado (IVA) al 16%. En situaciones donde el cliente desista de su compra antes del pago, el sistema debe permitir liberar los asientos reservados para ponerlos inmediatamente a disposición del público.

Los errores de comunicación del lector de códigos de barras deben enviarse a la función que abrió el puerto serie de la terminal.

Para cualquier duda o aclaración sobre la facturación electrónica, favor de acudir al módulo de atención al cliente en el vestíbulo principal.

## Qué hice, con mis palabras

Redacté la especificación funcional completa del sistema de taquilla y boletería para cine bajo el nivel de documentación C.
Detallé diez requerimientos funcionales claros que cubren cartelera, reserva de asientos, ventas y políticas de negocio.
Añadí texto de relleno y un contraejemplo técnico para evaluar la capacidad de extracción y delimitación de Sentinels.


