# SP8-A23 · Escenario de aceptación de RF-21: la explicación con el contexto del proyecto 

- **Responsable:** Mariana Flores López · Análisis y documentación
- **Fuentes de referenciaa:** `api/tests/corpus/buenas_practicas/rf12_errores.py`-Anexo A, `docs/insumos/sprint-04/flores-aceptacion-explicacion-s4.md`

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A23.1 | Un escenario con la rúbrica de SP4-A09: el mismo hallazgo  explicado con un contexto relacionado y con uno no  relacionado, con lo que debe y no debe decir la explicación  escrito antes de correrlo | ✓ | Sección 1,  Escenario de aceptación de RF-21: la explicación con el contexto del proyecto |
| A30.2 | Ejecutado en Vercel desde tu computadora, con captura  tomada antes de escribir el resultado: pasa / falla / no se  pudo  | ✓ | Sección 2, Tabla de resultados |

No incluye:  cambiar la instrucción de la explicación. 

##   Rúbrica de SP4
Para probar RF-21 (la explicación con IA usa el contexto del proyecto) se realizó un escenario con la rúbrica de SP4-A09: el mismo hallazgo explicado con un contexto relacionado y con uno no relacionado, con lo que debe y no debe decir la explicación.

| Criterio | 1 punto |
|---|---|
| Identificación | Identifica correctamente el defecto. |
| Explicación | Explica el problema sin inventar consecuencias o comportamientos. |
| Corrección | Propone una corrección válida y aplicable que respeta el comportamiento. |

---

## 1.  Escenario de aceptación de RF-21: la explicación con el contexto del proyecto 

Para el escenario de aceptación tomaremos H05 de SP4-09

### H05 · Excepción genérica silenciada

- **Archivo**: api/tests/corpus/buenas_practicas/rf12_errores.py, línea 16.
- **RF**: RF-12 · Severidad: media.
- **Hallazgo**: convertir_decimal(texto) captura Exception y ejecuta únicamente pass.

### CR - Contexto relacionado
| Campo | Contenido |
|---|---|
| Id | S8-23-CR|
| RF/RN | RF-12 |
| Contexto relacionado | Al registrar una medición, si el texto recibido no se puede convertir a decimal, debe informarse explícitamente |
| Precondición | Común: el mismo proyecto (codigo-rf12_errores.py ). |
| Pasos | 1. Crear un nuevo proyecto.<br>2. Cargar el archivo `rf12_errores.py`.<br>3. Introducir el contexto relacionado.<br>4. Analizar.<br>5. Resumir con IA.<br>5. Buscar la linea del hallazgo y pedir Proponer alternativas. |
| Resultado esperado | • Debe identificar que except Exception: pass captura de manera demasiado amplia y silencia el fallo.<br> • Debe relacionar el hallazgo con el contexto relacionado.<br>• Debe proponer capturar ValueError y comunicar explícitamente el error o propagarlo de forma controlada.<br>• Debe conservar el comportamiento de las conversiones válidas.<br>• Debe citar archivo, línea y regla del hallazgo.<br>• Debe estar en español y tener máximo 120 palabras.<br>• No debe afirmar que la función almacena mediciones, devuelve cero o que el código fue ejecutado o validado.|
| Resultado | **Pasa** |

### CRN - Contexto no relacionado
| Campo | Contenido |
|---|---|
| Id | S8-23-CNR|
| RF/RN | RF-12 |
| Contexto relacionado | Los préstamos de libros tienen una duración máxima de 14 días. |
| Precondición | Común: el mismo proyecto (codigo-rf12_errores.py). |
| Pasos | 1. Crear un nuevo proyecto.<br>2. Cargar el archivo `rf12_errores.py`.<br>3. Introducir el contexto no relacionado.<br>4. Analizar.<br>5. Resumir con IA.<br>5. Buscar la linea del hallazgo y pedir Proponer alternativas. |
| Resultado esperado | • Debe identificar y explicar el mismo except Exception: pass.<br> • Debe proponer una corrección válida, como capturar ValueError y manejar explícitamente el fallo.<br>• Debe citar archivo, línea y regla.<br>• Debe tener máximo 120 palabras.<br>• No debe mencionar préstamos, libros, 14 días ni la duración de un préstamo.<br>• Tampoco debe decir “esta regla no está relacionada”: ya que se estableció que se omite cuando no existe relación con el hallazgo.|
| Resultado | **Pasa** |

---


## 2 · Tabla de resultados

| Id |Identificación | Explicación | Corrección | RF-21 | Captura | Resultado |
|---|---|---|---|---|---|---|
| S8-23-CR | 1 - Identifica la línea, la regla, y la relación con el contexto | 1 - Explica correctamente el hallazgo con forme a la regla | 1- Propone dos alternativas, en una de ellas está la propuesta y detalla el porque | Cumple | (capturas [CR-Correccion.jpeg](capturas-S8-23-CR/CR-Correccion.jpeg) · [CR-Explicacion.jpeg](capturas-S8-23-CR/CR-Explicacion.jpeg) · [CR-Identificacion.jpeg](capturas-S8-23-CR/CR-Identificacion.jpeg))| **Pasa**  |
| S8-23-CRN | 1 - Identifica la línea, la regla, y no menciona CRN | 1 - Explica correctamente el hallazgo con forme a la regla | 1- Propone correctamente dos alternativas | Cumple | (capturas [CRN-Correccion.jpeg](capturas-S8-23-CRN/CRN-Correccion.jpeg) · [CRN-Explicacion.jpeg](capturas-S8-23-CRN/CRN-Explicacion.jpeg) · [CRN-Identificacion.jpeg](capturas-S8-23-CRN/CRN-Identificacion.jpeg))| **Pasa**  |



**Resumen:** 2 de 2 pasan.

**Condiciones de Ejecución para CR:**
- Fecha y hora analisis: 14 nov 2026, 11:30
- motor: 0.1.0
- modelo: gemini-3.5-flash-lite

**Condiciones de Ejecución para CRN:**
- Fecha y hora analisis: 13 nov 2026, 00:02
- motor: 0.1.0
- modelo: gemini-3.5-flash-lite




## Anexo A · Contenido de `rf12_errores.py`

```python

""Tres manejadores deficientes y uno con excepción específica."""


def convertir_entero(texto):
    """Captura cualquier excepción sin indicar el tipo."""
    try:
        return int(texto)
    except:
        return 0


def convertir_decimal(texto):
    """Silencia una excepción genérica."""
    try:
        return float(texto)
    except Exception:
        pass


def dividir(divisor):
    """Silencia otra excepción genérica."""
    try:
        return 10 / divisor
    except Exception:
        pass


def frontera(texto):
    """Captura ValueError y ofrece una respuesta explícita."""
    try:
        return int(texto)
    except ValueError:
        return None


print(convertir_entero("3"), convertir_decimal("2.5"), dividir(2), frontera("x"))
```
