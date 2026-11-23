# **Elementos esperados del proyecto: Veterinaria**

**Actividad:** SP9-A18  
**Autora:** Hannia Ortiz Santillan  
**Dominio:** Veterinaria  
**Nivel de documentación:** D

## **1\. Reglas de negocio esperadas**

Las siguientes reglas se identificaron a partir del comportamiento y las validaciones implementadas en el proyecto.

| ID | Tipo esperado | Regla de negocio | Fuente de la frase o evidencia |
| ----- | ----- | ----- | ----- |
| RN-1 | Regla de negocio | Una mascota debe estar registrada para poder agendar una cita. | citas.py: validación de mascota registrada. |
| RN-2 | Regla de negocio | No se pueden agendar citas en fechas anteriores a la fecha actual. | citas.py: validación de fecha de la cita. |
| RN-3 | Regla de negocio | No se permiten dos citas programadas en el mismo horario. | citas.py: validación de horarios duplicados. |
| RN-4 | Regla de negocio | No se puede registrar dos veces una vacuna para la misma mascota y enfermedad. | vacunas.py: validación de vacunas duplicadas. |
| RN-5 | Regla de negocio | La fecha de aplicación de una vacuna no puede ser futura. | vacunas.py: validación de fecha de aplicación. |
| RN-6 | Regla de negocio | La vigencia de una vacuna debe ser mayor a cero. | vacunas.py: validación de vigencia. |
| RN-7 | Regla de negocio | Los recordatorios identifican las vacunas cuya fecha de vencimiento se encuentra entre la fecha actual y el número de días indicado, incluyendo ambos límites. | recordatorios.py: método `vacunas_proximas_a_vencer`. |
| RN-8 | Regla de negocio  | Una vacuna solo puede registrarse para una mascota que esté registrada en el sistema.  | `vacunas.py`: método `registrar`.  |
| RN-9 | Regla de negocio  | No se puede registrar una vacuna con un identificador que ya exista.  | `vacunas.py`: método `registrar`.  |
| RN-10 | Regla de negocio  | No se pueden registrar dos mascotas con el mismo identificador.  | `mascotas.py`: método `registrar`.  |
| RN-11 | Regla de negocio  | No se pueden programar dos citas con el mismo identificador.  | `citas.py`: método `agendar`.  |
| RN-12 | Regla de negocio  | No se puede cancelar una cita que no exista o que ya haya sido cancelada.  | `citas.py`: método `cancelar`.  |
| RN-13 | Regla de negocio  | El periodo para generar recordatorios no puede expresarse en una cantidad negativa de días.  | `recordatorios.py`: método `vacunas_proximas_a_vencer`.  |

## **2\. Requisitos funcionales esperados**

| ID | Tipo esperado | Requisito funcional | Fuente de la frase o evidencia |
| ----- | ----- | ----- | ----- |
| RF-1 | Requisito funcional | El sistema debe permitir registrar mascotas con sus datos básicos. | mascotas.py: función de registro de mascotas. |
| RF-2 | Requisito funcional | El sistema debe rechazar el registro de mascotas con identificadores duplicados. | mascotas.py: validación de identificadores. |
| RF-3 | Requisito funcional | El sistema debe permitir programar citas para mascotas registradas. | citas.py: función de programación de citas. |
| RF-4 | Requisito funcional | El sistema debe permitir cancelar citas programadas. | citas.py: función de cancelación de citas. |
| RF-5 | Requisito funcional | El sistema debe validar que las citas tengan una fecha válida y un horario disponible. | citas.py: validaciones de fecha y horario. |
| RF-6 | Requisito funcional | El sistema debe permitir registrar vacunas para las mascotas. | vacunas.py: función de registro de vacunas. |
| RF-7 | Requisito funcional | El sistema debe validar los datos de las vacunas antes de registrarlas. | vacunas.py: validaciones de fecha, vigencia y duplicados. |
| RF-8 | Requisito funcional | El sistema debe generar recordatorios de vacunas próximas a vencer. | recordatorios.py: generación de recordatorios. |
| RF-9 | Requisito funcional | El sistema debe identificar las vacunas que ya vencieron. | recordatorios.py: detección de vacunas vencidas. |
| RF-10 | Requisito funcional | El sistema debe mostrar información de mascotas, citas, vacunas y recordatorios durante la demostración. | main.py: ejecución de la demostración. |

## **3\. Casos de uso esperados**

| ID | Tipo esperado | Caso de uso | Actor | Fuente de la frase o evidencia |
| ----- | ----- | ----- | ----- | ----- |
| CU-1 | Caso de uso | Registrar una mascota. | Personal veterinario | mascotas.py: registro de mascotas. |
| CU-2 | Caso de uso | Programar una cita para una mascota. | Personal veterinario | citas.py: programación de citas. |
| CU-3 | Caso de uso | Cancelar una cita programada. | Personal veterinario | citas.py: cancelación de citas. |
| CU-4 | Caso de uso | Registrar una vacuna para una mascota. | Personal veterinario | vacunas.py: registro de vacunas. |
| CU-5 | Caso de uso | Generar recordatorios de vacunación. | Personal veterinario | recordatorios.py: generación de recordatorios. |
| CU-6 | Caso de uso | Identificar vacunas vencidas. | Personal veterinario | recordatorios.py: detección de vacunas vencidas. |

## **4\. Consideraciones para la evaluación**

El nivel de documentación del proyecto es D, por lo que los elementos esperados se identificaron durante el análisis del código y del comportamiento del sistema, no a partir de una especificación formal previa.

Para la evaluación se espera que Sentinels:

* Identifique las reglas de negocio, los requisitos funcionales y los casos de uso.  
* Clasifique cada elemento con el tipo correspondiente.  
* No confunda una regla de negocio con un requisito funcional o un caso de uso.  
* No presente como existente información que no esté respaldada por el proyecto.

Los elementos de este documento serán la referencia para comparar los resultados obtenidos durante las pruebas del proyecto.

