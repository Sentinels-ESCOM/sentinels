# SP1-A12 — Revisión de los requerimientos funcionales desde el backend

**Responsable:** Alma Jessica Toribio Segura
**Subequipo:** Plataforma
**Sprint:** 1
**Proyecto:** Sentinels — Analizador de código Python asistido por IA

## 1. Objetivo

Revisar los requerimientos funcionales definidos para Sentinels desde la perspectiva del backend, identificando su viabilidad técnica, dependencias relevantes y dudas que deberán aclararse antes de su implementación.

## 2. Criterio de revisión

La revisión se centra en los aspectos que impactan directamente al backend: recepción y validación de datos, autenticación y autorización, almacenamiento, procesamiento de proyectos, ejecución de análisis, resultados, reportes y administración.

No se define en esta actividad la arquitectura final ni la implementación.

## 3. Revisión de requerimientos funcionales

| RF    | Requerimiento                                  | Viabilidad backend              | Observación / duda                                                                                                  |
| ----- | ---------------------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| RF-01 | Registro e inicio de sesión                    | Viable                          | Definir proveedor de autenticación, manejo de sesión/token y validación de correo y contraseña.                     |
| RF-02 | Crear proyecto con nombre y descripción        | Viable                          | Requiere relación usuario–proyecto y almacenamiento de fecha de creación.                                           |
| RF-03 | Carga de proyecto mediante ZIP                 | Viable con validaciones         | Validar tamaño, rutas `../`, archivos permitidos y presencia de binarios antes de almacenar o procesar.             |
| RF-04 | Carga desde repositorio público de GitHub      | Viable con restricciones        | Definir validación de URL, límites de tamaño y archivos, así como el comportamiento ante repositorios inaccesibles. |
| RF-05 | Pegar un archivo Python                        | Viable                          | Definir tamaño máximo del contenido y nombre del archivo generado.                                                  |
| RF-06 | Adjuntar contexto en texto, `.md` o `.txt`     | Viable                          | Definir tamaño máximo, almacenamiento y asociación del contexto con el proyecto.                                    |
| RF-07 | Detectar nombres que no siguen PEP 8           | Viable                          | El backend debe recibir y almacenar resultados del análisis con archivo, línea y regla.                             |
| RF-08 | Detectar ausencia de docstrings                | Viable                          | Requiere integrar el resultado de la herramienta de análisis al esquema común de hallazgos.                         |
| RF-09 | Detectar problemas de formato                  | Viable                          | Definir herramientas y reglas concretas y normalizar sus resultados en la API.                                      |
| RF-10 | Detectar complejidad excesiva                  | Viable                          | Los umbrales deben ser configurables si se conserva la parte administrativa del requerimiento.                      |
| RF-11 | Detectar código muerto y duplicado             | Viable con análisis de proyecto | Definir cómo se identificarán llamadas entre archivos y bloques duplicados.                                         |
| RF-12 | Detectar manejo de errores deficiente          | Viable                          | Requiere reglas estáticas y normalización de resultados.                                                            |
| RF-13 | Detectar inyección de código                   | Viable con análisis estático    | Definir reglas exactas y cómo se determina la severidad según el origen de los datos.                               |
| RF-14 | Detectar inyección SQL                         | Viable con análisis estático    | Definir alcance de los patrones y las librerías o constructores SQL considerados.                                   |
| RF-15 | Detectar secretos en código                    | Viable con validaciones         | Definir herramientas y patrones; los secretos no deben devolverse completos en respuestas o reportes.               |
| RF-16 | Detectar deserialización y funciones inseguras | Viable                          | Definir reglas y versiones de las herramientas que soportarán las detecciones.                                      |
| RF-17 | Detectar dependencias vulnerables              | Viable con dependencia externa  | Definir fuente de vulnerabilidades, manejo de falta de conexión y formato de CVE/GHSA.                              |
| RF-18 | Detectar patrones ineficientes                 | Viable                          | Normalizar los resultados del motor de análisis para devolverlos mediante el mismo esquema de hallazgos.            |
| RF-19 | Proponer código optimizado como diff           | Viable con integración de IA    | Definir formato del diff, tamaño máximo y forma de asociarlo al hallazgo.                                           |
| RF-20 | Medir mejora antes/después                     | Viable con sandbox              | Depende de RNF-01; definir límites de ejecución y qué ocurre cuando el código no puede ejecutarse.                  |
| RF-21 | Generar explicación con modelo de lenguaje     | Viable con servicio de IA       | Definir proveedor, límites de consumo y datos que se enviarán al modelo.                                            |
| RF-22 | Generar o reutilizar pruebas unitarias         | Viable con sandbox              | Definir formato de pruebas, límites de ejecución y manejo de proyectos que no tengan pruebas.                       |
| RF-23 | Validar recomendación mediante pruebas         | Viable con sandbox              | Depende de RNF-01 y RF-22; definir estados de validación y errores de ejecución.                                    |
| RF-24 | Mostrar instrumento y confianza                | Viable                          | El esquema de resultados debe conservar el origen del hallazgo y su nivel de confianza.                             |
| RF-25 | Tablero y detalle de hallazgos                 | Viable                          | La API debe entregar conteos, lista y detalle de forma consistente.                                                 |
| RF-26 | Exportar PDF y JSON                            | Viable                          | Definir si el backend genera ambos formatos o entrega los datos para que otra capa los genere.                      |
| RF-27 | Historial y comparación de análisis            | Viable con persistencia         | Cada análisis debe conservarse y tener una forma estable de comparar hallazgos entre versiones.                     |
| RF-28 | Configuración administrativa                   | Viable con autorización         | Definir rol de administrador, configuración editable y qué cambios aplican al siguiente análisis.                   |

## 4. Dudas principales para el equipo

1. ¿Qué proveedor o mecanismo de autenticación se utilizará para RF-01 y qué formato de sesión/token consumirá la API?
2. ¿Cuál será el tamaño máximo permitido para ZIP, archivos Python y archivos de contexto?
3. En RF-04, ¿se permitirá únicamente GitHub público y qué comportamiento tendrá la API cuando el repositorio no exista o no sea accesible?
4. ¿Qué herramienta o conjunto de herramientas se tomará como fuente de los hallazgos estáticos?
5. ¿Cuál será el esquema definitivo de un hallazgo y qué campos serán obligatorios para todos los analizadores?
6. ¿Qué proveedor de modelo de lenguaje se utilizará y cómo se aplicará el límite de consumo indicado en RNF-05?
7. ¿Qué estados tendrá un análisis y cómo consultará la interfaz su progreso?
8. ¿Qué límites concretos tendrá el entorno aislado para CPU, memoria, tiempo y red?
9. ¿Cómo se almacenarán los análisis anteriores para cumplir RF-27 sin exponer proyectos de otros usuarios?
10. ¿Qué usuario tendrá permisos de administrador para RF-28 y qué configuraciones podrá modificar?

## 5. Requerimientos no funcionales con impacto directo en backend

* **RNF-01 — Aislamiento:** El código analizado no debe ejecutarse en el servidor del sistema. Toda ejecución debe ocurrir en un contenedor sin red, con límites de CPU, memoria y tiempo, que se destruya al terminar.
* **RNF-02 — Tiempo de respuesta:** El análisis estático de un proyecto de hasta 50 archivos o 5 000 líneas debe terminar en menos de 60 segundos y el usuario debe poder visualizar el progreso.
* **RNF-03 — Trazabilidad:** Todo hallazgo debe indicar archivo, línea, regla o instrumento y versión del motor.
* **RNF-04 — Precisión declarada:** El sistema debe publicar, por regla, su tasa de detección y de falsos positivos sobre el corpus propio.
* **RNF-05 — Costo acotado:** El consumo del modelo de lenguaje por análisis debe tener un tope configurable. Al alcanzarlo, el análisis debe terminar con la parte estática e indicarlo.
* **RNF-06 — Seguridad de la plataforma:** La plataforma requiere autenticación, autorización por usuario, secretos únicamente en el servidor y manejo de errores internos sin exponer información sensible.
* **RNF-07 — Reproducibilidad:** El sistema debe poder levantarse desde cero mediante los comandos del README en una máquina limpia, dentro del tiempo establecido.
* **RNF-08 — Idioma:** La interfaz, los mensajes y los reportes deben estar en español de México.

## 6. Conclusión

Desde el backend, los requerimientos funcionales son técnicamente viables en términos generales. Las principales dependencias se concentran en autenticación, almacenamiento de proyectos y análisis, integración con herramientas estáticas y modelo de lenguaje, generación y validación de recomendaciones y ejecución aislada.

Antes de implementar conviene cerrar los límites de archivos, estados de análisis, esquema de hallazgos, proveedor de IA, permisos y parámetros del sandbox.

