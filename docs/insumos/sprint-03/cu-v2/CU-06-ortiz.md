**ACTIVIDAD:** SP3-A24 CU-06 Consultar el tablero y el detalle de un hallazgo  
**RESPONSABLE:** Ortiz Santillan Hannia Maybelline   
**FECHA:** 09-Octubre-2026          
Incompleto: Pendiente de revisar si ya están definidos los mensajes exactos que debe mostrar el sistema en casos no aprobados (errores), para tambien poder ponerlos en las trayectorias. 

**CU-06: Consultar el tablero y el detalle de un hallazgo**   
**Autor:** Ortiz Santillan Hannia Maybelline 

| Caso de Uso:  | CU-06: Consultar el tablero y el detalle de un hallazgo  |
| :---- | :---- |
| **Actor:** | Desarrollador |
| **Propósito:**  | Permitir al desarrollador consultar los resultados del análisis mediante un tablero que presenta conteos por eje y severidad, así como una lista de hallazgos y el detalle de cada uno. |
| **Entradas:**  | En la Pantalla 1: Lista de proyectos, el Desarrollador selecciona el proyecto que desea consultar, si así lo establece el flujo. En la Pantalla 3: Tablero de hallazgos, el Desarrollador selecciona un hallazgo para consultar su detalle. |
| **Salidas:**  | En la Pantalla 3: Tablero de hallazgos, el sistema presenta los conteos del análisis por eje y severidad. El sistema muestra la lista de hallazgos con el archivo y la línea correspondientes. Al seleccionar un hallazgo, el sistema presenta su detalle. |
| **Precondiciones:** |  Debe existir un proyecto con un análisis realizado y resultados disponibles para consultar. El Desarrollador debe poder acceder a esos resultados. |
| **Poscondiciones:**   | El Desarrollador puede visualizar el resumen del análisis y consultar el detalle del hallazgo seleccionado. La consulta no modifica los resultados del análisis. |
| **Errores:** |  Pendiente  |
| **Fuente:** | RF-25 y diagrama de casos de uso de Sentinels. |

**Trayectoria principal**  
1\. 	El desarrollador accede a la Pantalla 1: Lista de proyectos y selecciona el proyecto cuyos resultados desea consultar, si este es el punto de entrada definido.  
2\. 	El sistema muestra la información del proyecto y permite acceder a los resultados del análisis, según el flujo establecido.  
3\. 	El desarrollador accede a la Pantalla 3: Tablero de hallazgos.  
4\. 	El sistema presenta el tablero con los conteos de hallazgos por eje y severidad.  
5\. 	El sistema muestra la lista de hallazgos identificados, incluyendo el archivo y la línea donde se localiza cada uno.  
6\. 	El desarrollador selecciona un hallazgo de la lista para consultar su información.  
7\. 	El sistema presenta el detalle del hallazgo seleccionado.  
8\. 	El sistema mantiene la correspondencia entre los conteos del tablero y la lista de hallazgos, conforme al RF-25.  
9\. 	El desarrollador consulta la información del hallazgo y termina el caso de uso.

**Trayectoria alternativa A:** No hay resultados disponibles, es decir, cuando se seleccione un proyecto y no tenga resultados de análisis disponibles.

A-1 El sistema detecta que no hay resultados disponibles para mostrar.  
A-2 El sistema maneja la ausencia de resultados conforme al comportamiento definido en los requisitos del proyecto.  
A-3 El desarrollador no puede consultar los conteos ni la lista de hallazgos de ese análisis.  
A-4 El sistema finaliza esta trayectoria sin mostrar resultados inexistentes.  
   
**Trayectoria alternativa B:** No se puede consultar el detalle, es decir, cuando se seleccione el detalle de un hallazgo y no este disponible.  
   
B-1 El desarrollador selecciona un hallazgo de la lista para consultar su detalle.  
B-2 El sistema intenta recuperar la información del hallazgo seleccionado.  
B-3 El sistema maneja la imposibilidad de mostrar el detalle conforme a los requisitos definidos.  
B-3 El desarrollador continúa utilizando el tablero si el sistema permite regresar a él.

