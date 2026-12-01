# **Documentación del proyecto de prueba: Veterinaria**

**Actividad:** SP9-A18  
**Autora:** Hannia Ortiz Santillan  
**Dominio:** Veterinaria  
**Nivel de documentación:** D

## **1\. Descripción del proyecto**

El proyecto consiste en un sistema de gestión veterinaria desarrollado en Python. Su objetivo es administrar información básica de mascotas, programar citas, registrar vacunas y generar recordatorios sobre vacunas próximas a vencer.

El sistema funciona de manera local, sin conexión a Internet, bases de datos ni servicios externos.

## **2\. Nivel de documentación**

El proyecto corresponde al **nivel D**, debido a que no cuenta con un documento de especificación formal previo a su desarrollo.

Por esta razón, las reglas de negocio, los requisitos funcionales y los casos de uso se identificaron y redactaron durante el análisis del funcionamiento del programa.

## **3\. Identificación de reglas de negocio**

Las reglas de negocio se establecieron a partir de las operaciones que realiza el sistema y las validaciones implementadas en el código.

Se identificaron las siguientes reglas:

* **RN-1.** Una mascota debe estar registrada para poder agendar una cita.  
* **RN-2.** No se pueden agendar citas en fechas anteriores a la fecha actual.  
* **RN-3.** No se permiten dos citas programadas en el mismo horario.  
* **RN-4.** No se puede registrar dos veces una vacuna para la misma mascota y enfermedad.  
* **RN-5.** La fecha de aplicación de una vacuna no puede ser futura.  
* **RN-6.** La vigencia de una vacuna debe ser mayor a cero.  
* **RN-7.** Los recordatorios identifican las vacunas cuya fecha de vencimiento se encuentra entre la fecha actual y el número de días indicado, incluyendo ambos límites.
* **RN-8.** Una vacuna solo puede registrarse para una mascota que esté registrada en el sistema.
* **RN-9.** No se puede registrar una vacuna con un identificador que ya exista.
* **RN-10.** No se pueden registrar dos mascotas con el mismo identificador.
* **RN-11.** No se pueden programar dos citas con el mismo identificador.
* **RN-12.** No se puede cancelar una cita que no exista o que ya haya sido cancelada.
* **RN-13.** El periodo para generar recordatorios no puede expresarse en una cantidad negativa de días.

Estas reglas representan las condiciones que debe respetar el sistema al gestionar mascotas, citas y vacunas.

## **4\. Alcance funcional**

El proyecto contempla las siguientes funciones:

* Registrar mascotas y validar que no existan identificadores duplicados.  
* Programar citas para mascotas registradas.  
* Validar las fechas y horarios de las citas.  
* Cancelar citas programadas.  
* Registrar vacunas y validar sus datos.  
* Evitar registros duplicados de vacunas para una misma mascota y enfermedad.  
* Generar recordatorios de vacunas próximas a vencer.  
* Identificar vacunas vencidas.

## **5\. Fuentes de información**

La documentación se elaboró tomando como referencia:

* El código fuente del proyecto (mascotas.py, citas.py, vacunas.py, recordatorios.py y main.py).  
* Las pruebas automatizadas contenidas en test\_veterinaria.py.  
* El comportamiento observado al ejecutar la demostración del sistema.

## **6\. Verificación del proyecto**

El proyecto se ejecutó con Python 3.12.10 en Windows.

Las pruebas automatizadas se ejecutaron mediante pytest y se obtuvieron los siguientes resultados:

* Pruebas recopiladas: 10\.  
* Pruebas aprobadas: 10\.  
* Pruebas fallidas: 0\.

También se ejecutó main.py y la demostración finalizó correctamente.

Las evidencias de ejecución se encuentran en la carpeta Evidencias.

