# Reglas de reservaciones

El sistema administra la disponibilidad de espacios, cancelaciones y reembolsos.

- RN-R01: Una reserva nueva solo se acepta cuando ocupados más solicitados
  es menor o igual a la capacidad total del espacio.
- RN-R02: Solo la persona propietaria de una reserva puede cancelarla;
  si la identidad autenticada no coincide con owner_id, se rechaza la operación
  sin cambiar el estado. No existen roles administrativos.
- RN-R03: Una cancelación con al menos 24 horas de anticipación devuelve el
  100 % del importe; con menos de 24 horas no hay reembolso.

`capacity` es un entero positivo; `occupied` está entre cero y `capacity`;
`requested` es un entero positivo. `booking` contiene `owner_id` y `status`.
`actor_id` es una identidad autenticada, pero todavía no está autorizada sobre
esa reserva. `amount` es positivo y `hours_before` es un número no negativo.
`label` y `raw` proceden de usuarios no confiables. Las etiquetas se imprimen
mediante el programa `printf`.

Las funciones públicas se utilizan desde una interfaz externa que no forma
parte de estos archivos. Las funciones deben validar la disponibilidad y los
permisos. `valid_party_size` se usa exclusivamente para salas vacías.
