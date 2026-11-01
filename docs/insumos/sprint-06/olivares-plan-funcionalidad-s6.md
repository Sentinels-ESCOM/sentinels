# Plan de pruebas de funcionalidad (Calidad del Software)

## A35.1 Métricas de funcionalidad

Para la presentación final del proyecto Sentinels, la calidad de la funcionalidad del sistema se evaluará utilizando el modelo de calidad de la norma ISO/IEC 25010. Se medirán las siguientes métricas de la característica de **Idoneidad funcional**:

1. **Completitud funcional:** Mide el grado en el que las funciones del sistema cubren las tareas y los objetivos del usuario (requerimientos comprometidos).
   * **Fórmula:** `(Número de Requerimientos Funcionales implementados y probados / Número total de Requerimientos Funcionales comprometidos) * 100`

2. **Exactitud funcional:** Mide la capacidad del sistema para proveer los resultados correctos con el nivel de precisión requerido.
   * **Fórmula:** `(Número de casos de prueba con el resultado esperado / Número total de casos de prueba ejecutados) * 100`

**Fuente (APA 7):**
International Organization for Standardization. (2011). *Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — System and software quality models* (ISO/IEC 25010:2011). 

## A35.2 Escenarios por RF comprometido y plan de ejecución

A continuación se listan los escenarios de prueba por Requerimiento Funcional (reutilizando los identificadores de aceptación de Sprints anteriores) y la asignación de ejecución para la fase final del proyecto.

### Inventario de escenarios por RF
* **Cuentas y Proyectos (RF-01 a RF-06, RF-29, RF-30, RF-32, RN-09):** `AC-S3-01` a `AC-S3-17`
* **Buenas Prácticas y Tablero (RF-07 a RF-12, RF-24, RF-25, RN-01, RN-06):** Escenarios del motor estático (SP4-A05)
* **Seguridad Básica y GitHub (RF-13 a RF-16):** `AC-S5-01` a `AC-S5-07`
* **Nuevos RF (Sprint 7 al 10):** Escenarios por definir para RF-18, RF-19, RF-20, RF-22, RF-23, RF-26, RF-27, RF-28, RF-31 y RF-34.

### Ejecución por bloques (Sprints 7 a 10)
La ejecución de las pruebas sobre la aplicación desplegada se dividirá en bloques asignados principalmente al subequipo de Análisis y documentación:

* **Sprint 7 (Optimización y pruebas de IA):** Francisco Javier Santiago Illoldi (ejecución web sobre despliegue) y Mariana Flores López (ejecución de IA sobre conjunto de evaluación v2).
* **Sprint 8 (Validación de recomendaciones):** Francisco Javier Santiago Illoldi (ejecución de escenarios de validación en entorno aislado).
* **Sprint 9 (Tablero completo, exportación y administración):** Francisco Javier Santiago Illoldi (ejecución de escenarios UI/UX y exportación).
* **Sprint 10 (Estabilización final):** Todo el subequipo de Análisis y Documentación (María Fernanda Olivares Morales, Francisco Javier Santiago Illoldi, Mariana Flores López y Hannia Maybelline Ortiz Santillán) realizará el recorrido completo y la medición final de completitud y exactitud para la entrega.