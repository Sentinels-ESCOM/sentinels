# Documentación del proyecto de bicicletas

## Descripción general

La idea del proyecto es contar con un programa sencillo para administrar la renta de bicicletas en diferentes puntos de la ciudad. No buscamos hacer una aplicación muy grande, sino una demostración que se pueda utilizar desde la terminal y que permita observar cómo cambia la disponibilidad de las estaciones.

Para comenzar, el sistema debe permitir registrar una estación indicando su código, nombre y capacidad. También el sistema debe permitir registrar una bicicleta y asignarla a una estación existente. Con estos datos será posible preparar las estaciones antes de atender a las personas. Quizá más adelante sería conveniente mostrar las estaciones en un mapa, aunque esa posibilidad todavía no está decidida.

Como parte de la consulta general, el sistema debe mostrar cuántas bicicletas y cuántos lugares libres tiene cada estación. La información debe ser fácil de leer porque se utilizará para decidir desde dónde retirar una bicicleta y dónde devolverla. Sería bueno agregar colores a la terminal en otra versión, pero por el momento es solo una idea.

Cuando alguien necesite una bicicleta, el sistema debe permitir iniciar una renta indicando la persona y la estación de origen, y debe asignar una bicicleta disponible. Después, el sistema debe permitir finalizar una renta indicando la estación de destino y debe registrar el tiempo total de uso. De esta manera se puede observar el recorrido básico de una renta sin utilizar una base de datos ni conectarse a servicios externos.

Al terminar la devolución, el sistema debe calcular y mostrar el cargo de la renta de acuerdo con su duración. También el sistema debe mostrar las rentas que todavía están activas, incluyendo su número, persona, bicicleta y fecha de inicio. Esta consulta ayudará a reconocer cuáles bicicletas siguen fuera de una estación.

Finalmente, el sistema debe mostrar un menú en la terminal para consultar estaciones, iniciar rentas, finalizar rentas, consultar rentas activas y salir. Se espera que los mensajes sean comprensibles para una persona que abre el programa por primera vez. Gracias por su apoyo y por revisar esta documentación.

