**ACTIVIDAD:** SP4-A32 Catálogo de reglas con la regla del motor  
**RESPONSABLE:** Ortiz Santillan Hannia Maybelline \- Análisis y documentación  
**FECHA:** Sáb 17-oct-26 20:00     ✓  Subida el 17-Oct-26  
**SUBACTIVIDADES:**  
 **A32.1**	Columna nueva con la regla de origen que usa el motor para cada RF-07…RF-12 (p. ej. ruff N802), con cita del archivo del código integrado de Sergio.      x  
**A32.2**	Un ejemplo «mal» de cada RF tomado del corpus v1 de Mary (archivo y línea)   ✓  
**ARCHIVO:** docs/insumos/sprint-04/ortiz-catalogo-reglas.md  
Va como anexo en el documento final

## **Objetivo:** Documentar las reglas de buenas prácticas RF-07 a RF-12 que evalúa el motor de análisis de Sentinels, indicando la regla de origen que utiliza la implementación de Sergio y un ejemplo defectuoso tomado del corpus de prueba etiquetado v1 de Mary.

     **Catálogo de reglas con la regla del motor**

| RF | Archivo de corpus | Ejemplo incorrecto | Línea  |
| ----- | :---: | ----- | :---: |
| **07 Detectar nombres que no siguen PEP 8** | rf07\_nombres.py | def CalcularTotal(precio): Es incorrecto porque el nombre de la función no sigue la convención `snake_case` de Python, ya que utiliza mayúsculas al inicio de cada palabra. | 18 |
| **08 Detectar funciones, clases y módulos sin docstring** | rf08\_docstrings.py | def obtener\_nombre(cliente): Es incorrecto porque la función no tiene una docstring que explique su propósito. | 8 |
| **09 Detectar problemas de formato.** | rf09\_formato.py | `import os` Es incorrecto porque se importa el módulo `os`, pero no se utiliza en el archivo. Esto deja una importación innecesaria que puede eliminarse.  | 3 |
| **10 Detectar complejidad excesiva.** | rf10\_complejidad.py | def validar\_positivo(valor):     """Contiene cinco niveles de condicionales."""     if valor \> 0:         if valor \> 1:             if valor \> 2:                 if valor \> 3:                     if valor \> 4:                         return True     return False Es incorrecto porque la función contiene cinco niveles de condicionales anidados, cuando el criterio de RF-10 permite como máximo cuatro niveles de anidamiento.  | 4-12 |
| **11 Detectar código muerto y duplicado** | rf11\_codigo\_muerto.py | def funcion\_olvidada():     """Esta función nunca se llama dentro del corpus."""        return "olvidada" Es incorrecto porque a función no tiene llamadas dentro del corpus, por lo que constituye un ejemplo de posible código muerto.  | 4-6 |
| **12 Detectar manejo de errores deficiente.** | rf12\_errores.py | except:  Es incorrecto porque no especifica el tipo de excepción que se desea capturar.  | 8 |

Este catálogo incluye únicamente las reglas de buenas prácticas RF-07 a RF-12. Las reglas de seguridad quedan fuera del alcance de esta entrega y se documentará en el sprint correspondiente. 

Estos ejemplos están respaldados por api/tests/corpus/buenas\_practicas/ y las etiquetas de api/tests/corpus/buenas\_practicas/etiquetas.json. 

**Nota:** Durante la revisión de los archivos disponibles del proyecto, se identificaron los ejemplos del corpus de buenas prácticas y las reglas que deben evaluarse para RF-07 a RF-12. Sin embargo, no fue posible completar la validación de todas las reglas contra la implementación real del motor, ya que no se encontró disponible el archivo de código fuente que contiene su definición. Por este motivo, las reglas que requieren confirmación directa del motor quedan pendientes de validación.

Se documentaron los ejemplos incorrectos, el archivo de origen y la razón por la que cada caso representa una mala práctica, utilizando la información disponible. Para completar la subactividad, será necesario revisar la implementación del motor y confirmar que cada ejemplo corresponda con la regla que este aplica. 