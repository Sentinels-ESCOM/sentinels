# Diagrama de Casos de Uso UML (SP3-A17)

## 1. Tabla de Actores y Cambios (A17.3)

| Actor | Tipo | Estado / Justificación de cambios |
| :--- | :--- | :--- |
| Desarrollador | Humano | Sin cambios. |
| Administrador | Humano | Sin cambios. |
| GitHub | Servicio | Sin cambios. |
| Motor de análisis | Servicio | Sin cambios. |
| Proveedor del modelo | Servicio | Sin cambios. |
| **Revisor o profesora** | Humano | **Eliminado:** Por instrucción de la revisión del 6-oct, ya que no interactúa activamente con la plataforma. Derivado de esto, también se eliminó el **CU-11 (Consultar un reporte compartido)** del sistema. |

## 2. Justificación de Relaciones \<\<include\>\> y \<\<extend\>\> (A17.2)

*   **CU-03 y CU-12 \<\<include\>\> Aceptar RN-09:** Es obligatorio incluir la validación de esta Regla de Negocio. Siempre que se carga código (CU-03) o se procesa el contexto con IA (CU-12), el sistema debe asegurar la aceptación.
*   **CU-14 \<\<include\>\> CU-16 (Validar recomendación):** El sistema nunca propone una corrección (CU-14) sin antes validarla obligatoriamente en el entorno aislado (CU-16).
*   **CU-15 \<\<extend\>\> CU-16 (Validar recomendación):** La generación de pruebas (CU-15) puede requerir validación (CU-16) como un paso secundario y condicional, dependiendo del escenario.