***ACTIVIDAD:** ACTIVIDAD: SP3-A24 CU-06 Consultar el tablero y el detalle de un hallazgo
**RESPONSABLE:** Ortiz Santillan Hannia Maybelline   
**FECHA:** 10-Octubre-2026      ✓  Subida el 10-Oct-26 
Se encuentran en docs/insumos/sprint-03/cu-v2/cu-o6-ortiz.md

**Nota de alcance:** Durante el Sprint 3 se documenta el caso de uso CU-06 Consultar el tablero y el detalle de un hallazgo; la implementación del tablero queda fuera del alcance de este sprint.


**CU-06: Consultar el tablero y el detalle de un hallazgo**   
**Autor:** Ortiz Santillan Hannia Maybelline   
**Objetivo del caso de uso:** Que el desarrollador consulte el reporte de análisis de un proyecto, revise los hallazgos encontrados y acceda al detalle de cada uno para conocer su severidad, ubicación, explicación y estado de validación de las recomendaciones. 

| Campo | Descripción |
| ----- | ----- |
| **Actor(es)** | Desarrollador  |
| **Precondiciones** | El Desarrollador inicia sesión, tiene acceso a un proyecto y existe un análisis completado con un reporte disponible para consultar (CU-05).  |
| **Flujos alternos** | **\[A\] Sin hallazgos registrados:** si el análisis no generó hallazgos, el sistema muestra el tablero sin elementos en la lista y muestra mensaje: «Este análisis no tiene hallazgos registrados.» (propuesto).  |
| **Excepciones**  | **\[E1\] Reporte no disponible:** si el sistema no puede recuperar el reporte, muestra el mensaje: «No se pudo cargar el reporte de este proyecto. Intenta consultarlo de nuevo.» (propuesto). **\[E2\] Detalle no disponible:** si el sistema no puede recuperar el detalle de un hallazgo seleccionado, muestra el mensaje: «No se pudo cargar el detalle de este hallazgo. Intenta seleccionarlo de nuevo.» (propuesto).  |
| **Postcondición** | El desarrollador consulta el tablero y, cuando la información está disponible, revisa el detalle de uno o varios hallazgos. |
| **RF/RN que cubre** | RF-25 (tablero resumen, conteos por eje y severidad, lista de hallazgos con archivo y línea, y detalle de cada hallazgo); RN-02 (clasificación de severidad: crítica — seguridad explotable; alta — seguridad probable u optimización con impacto medido; media — buena práctica con costo de mantenimiento; baja — estilo).; RN-03 (estado de validación de las recomendaciones); RN-06 (declaración de las reglas evaluadas); RNF-03 (identificación y trazabilidad de los hallazgos); RNF-08 (interfaz y mensajes en español de México).  |
| **Pantalla o mockup** | **Pantalla 1:** Lista de proyectos (acceso al reporte) y **Pantalla 3:** Tablero de hallazgos (mockup de Sprint 2).  |

### **Flujo Principal**

1. El desarrollador, en la **Pantalla 1: Lista de proyectos**, selecciona el proyecto cuyo reporte desea consultar.  
2. El sistema recupera el reporte del análisis completado. \[E1\]  
3. El sistema abre la **Pantalla 3: Tablero de hallazgos** y muestra el resumen del análisis, con los conteos por eje y severidad, y la lista de hallazgos con su severidad, regla o herramienta relacionada, archivo y línea.  
4. El desarrollador selecciona un hallazgo de la lista para consultar su detalle. \[E2\]  
5. El sistema muestra la explicación del hallazgo, el diff propuesto y el resultado de validación de la recomendación, cuando corresponda.  
6. El sistema presenta las reglas evaluadas y permite al desarrollador regresar a la lista para consultar otro hallazgo.
