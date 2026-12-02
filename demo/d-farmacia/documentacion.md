# Farmacia «San Rafael» — documentación

Punto de venta de una farmacia de barrio. Lo usan el dependiente de mostrador y la encargada.

## Requerimientos funcionales

- RF-01: El sistema debe buscar un medicamento por su nombre y mostrar su precio.
- RF-02: El sistema debe dar de alta medicamentos nuevos en el catálogo.
- RF-03: El sistema debe registrar una venta con la cantidad de piezas y su total.
- RF-04: El sistema debe guardar los usuarios del mostrador con su contraseña.

## Requerimientos no funcionales

- RNF-01: Las contraseñas deben guardarse cifradas con un algoritmo seguro, nunca en texto plano.
- RNF-02: Ninguna credencial debe escribirse en el código fuente; se leen de variables de entorno.
- RNF-03: Las consultas a la base de datos deben usar parámetros, nunca texto armado con datos del usuario.

## Reglas de negocio

- RN-01: Un medicamento caducado nunca se vende.
- RN-02: No se vende más de la existencia disponible.
