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

# Correcciones del Diagrama UML (SP4-A26)

## 1. Correcciones de la Auditoría del Sprint 3 (A26.1)
* **Asociaciones de CU-12 y CU-13:** Se agregó la relación explícita del actor "Desarrollador" con ambos casos de uso, ya que él es quien dispara la acción (antes solo estaban asociados al motor y proveedor).
* **Nombre de CU-17:** Se corrigió el nombre de "Priorizar y procesar el diagnóstico" a "Resumir y priorizar el diagnóstico" para que coincida con el documento.
* **Flecha `<<extend>>` de CU-15 y CU-16:** Se invirtió la dirección de la flecha para que apunte correctamente desde el caso base (CU-16) hacia el caso de extensión (CU-15), respetando el estándar UML.
* **Alcance de `<<Aceptar RN-09>>`:** Se eliminó la dependencia del CU-03 (cargar código no consulta a la IA) y se agregaron las flechas de `<<include>>` desde CU-12, CU-13, CU-14, CU-15 y CU-17, que sí requieren la aceptación.

## 2. Relación del Diagrama con las Fichas (A26.2)
A continuación se contrasta la lista de Casos de Uso presentes en el diagrama UML contra los archivos de fichas existentes en el directorio `cu-v2/`:

* **Casos de uso en el diagrama UML (16 en total):** CU-01, CU-02, CU-03, CU-04, CU-05, CU-06, CU-07, CU-08, CU-09, CU-10, CU-12, CU-13, CU-14, CU-15, CU-16, CU-17.
* **Fichas creadas en `cu-v2/` (9 en total):** CU-01, CU-02, CU-03, CU-04, CU-05, CU-06, CU-09, CU-12, CU-13.
* **Faltantes por crear su ficha en `cu-v2/` (7 en total):** CU-07, CU-08, CU-10, CU-14, CU-15, CU-16, CU-17. *(Estas fichas pasarán a la plantilla v2 en los próximos sprints conforme se vayan construyendo).*