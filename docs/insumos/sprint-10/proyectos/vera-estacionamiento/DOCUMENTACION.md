# Sistema de Control de Estacionamiento - Sergio Vera

Este proyecto es una simulación en Python que gestiona el registro de entradas y salidas de vehículos, controlando el cupo disponible y calculando los cobros por estancia.

## Reglas de Negocio

1. **Registro de entrada único:** Todo vehículo que ingresa debe registrar su placa y hora de entrada; si el vehículo con esa misma placa ya se encuentra registrado dentro del estacionamiento, la nueva entrada se rechaza.
2. **Capacidad máxima del estacionamiento:** El estacionamiento tiene un límite fijo de **10** lugares disponibles simultáneamente; si los 10 lugares están ocupados, cualquier nuevo intento de entrada se rechaza.
3. **Tiempo de tolerancia gratuito:** Los primeros **15 minutos** de estancia no tienen costo (`$0`); si un vehículo sale dentro de ese límite o exactamente a los 15 minutos, no se le cobra nada.
4. **Tarifa por hora o fracción:** Una vez superados los 15 minutos gratuitos, se cobra una tarifa de **$20** por cada hora o fracción transcurrida desde la hora de entrada.
5. **Tope de cobro diario:** El monto máximo que se puede cobrar a un mismo vehículo durante un mismo día calendario es de **$200**; si el cálculo por horas supera ese límite, el cobro se ajusta automáticamente a $200.
6. **Validación de salida:** Para registrar la salida y calcular el cobro de un vehículo, su placa debe estar previamente registrada como activa dentro del estacionamiento; si no existe un registro de entrada activo, la salida se rechaza.

## Qué hice, con mis palabras

Construí el sistema en Python 3.12 separando los modelos de datos de la lógica principal del estacionamiento para mantener el código ordenado y fácil de probar. Implementé el diccionario de vehículos activos en memoria para validar cupos y evitar duplicados, junto con el cálculo automático de tarifas, fracciones de hora y topes diarios por fecha. Finalmente, creé un script de demostración y una batería de pruebas automatizadas con `pytest` para verificar que cada regla de cobro y acceso funcione correctamente.