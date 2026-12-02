# Estacionamiento «Plaza Lindavista» — documentación

Sistema para controlar un estacionamiento público de 20 lugares. Lo opera el cajero de la caseta.

## Requerimientos funcionales

- RF-01: El sistema debe registrar la entrada de un vehículo con su placa y la hora de llegada.
- RF-02: El sistema debe registrar la salida de un vehículo y calcular el tiempo que estuvo.
- RF-03: El sistema debe calcular el cobro con una tarifa de 25 pesos por hora o fracción.
- RF-04: El sistema debe permitir reservar un lugar por 60 minutos; si el conductor no llega en ese tiempo, el sistema libera el lugar automáticamente.

## Requerimientos no funcionales

- RNF-01: El cobro debe calcularse en menos de un segundo.

## Reglas de negocio

- RN-01: Un lugar no puede estar ocupado y reservado al mismo tiempo.
- RN-02: Si el estacionamiento está lleno, no se acepta la entrada de ningún vehículo.
