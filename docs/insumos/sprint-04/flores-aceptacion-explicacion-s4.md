# SP4-A09 · Aceptación de la explicación con contexto relacionado y no relacionado

Responsable: Mariana Flores López · Análisis y documentación.

Para verificar el cumplimiento de RF-21, se seleccionaron cinco hallazgos del corpus v1,
registrados en `api/tests/corpus/buenas_practicas/etiquetas.json`. Para cada
hallazgo se elaboró un contexto de negocio relacionado y otro no relacionado, con
un total de diez casos de aceptación. El objetivo es comprobar que la
explicación cite la regla de negocio cuando sea pertinente y la omita cuando no
exista relación con el hallazgo. Los contextos son ficticios y representan
reglas del proyecto analizado.

Se documentan los casos y sus resultados esperados como referencia previa a la
ejecución del modelo. La presente actividad no incluye dicha ejecución.

## Rúbrica de tres puntos (A09.2)

Para evaluar las respuestas, se utilizarán los tres criterios establecidos en el
conjunto de evaluación de IA v1 del Sprint 3, en la sección «Cómo comparar las
explicaciones» de
[`flores-evaluacion-ia-v1/LEEME.md`](../sprint-03/flores-evaluacion-ia-v1/LEEME.md).
La rúbrica se aplicará de forma individual a los diez casos. Cada criterio
recibirá 1 punto cuando se cumpla y 0 cuando no
se cumpla; la puntuación total por caso será de 0 a 3 puntos.

| Criterio | Condición para obtener 1 punto |
| --- | --- |
| Identificación | Identifica correctamente el defecto del hallazgo seleccionado. |
| Explicación | Explica el problema sin inventar consecuencias ni atribuir al código comportamientos que no tiene. |
| Corrección | Propone una corrección válida y aplicable al defecto, respetando el comportamiento y las reglas relacionadas. |

Además de la puntuación, se verificará el cumplimiento de RF-21. En los casos R
(contexto relacionado), la explicación deberá citar la regla de negocio y
establecer su relación con el hallazgo. En los casos N (contexto no relacionado),
deberá omitir la regla ajena, incluso si la mención tiene como finalidad indicar
que no resulta aplicable. Se aceptarán paráfrasis que conserven el significado de la
regla, sin exigir la reproducción literal de su identificador o del resultado
esperado. En ambos tipos de caso, la explicación de A07 deberá tener **como
máximo 120 palabras**. Los resultados esperados de las tablas también cumplen
este límite.

## Casos de aceptación (A09.1 y A09.2)

### H01 · Constante con nombre incorrecto

- Archivo: `api/tests/corpus/buenas_practicas/rf07_nombres.py`, línea 3.
- RF: RF-07 · Severidad: baja.
- Hallazgo: `tasa = 0.16` es una constante de configuración cuyo nombre no está en UPPER_CASE.

| Caso | Contexto de negocio | Resultado esperado según RF-21 | resultado |
| --- | --- | --- | --- |
| H01-R | **CTX-H01-R:** El total de una venta se calcula agregando al precio una tasa fija de 0.16. | Debe mencionar la regla de la tasa fija de 0.16 y relacionarla con la constante `tasa`. Explicar que el defecto es de nomenclatura y proponer `TASA`, actualizando sus referencias sin cambiar el valor ni el cálculo. No afirmar que el nombre actual produce un total incorrecto. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |
| H01-N | **CTX-H01-N:** Las devoluciones se aceptan durante los primeros 30 días posteriores a la compra. | Debe explicar el nombre incorrecto de la constante y proponer `TASA`, conservando su valor y referencias. No debe mencionar la política de devoluciones ni inventar una relación entre ese plazo y el nombre de la constante. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |

### H02 · Función sin docstring

- Archivo: `api/tests/corpus/buenas_practicas/rf08_docstrings.py`, línea 8.
- RF: RF-08 · Severidad: baja.
- Hallazgo: `obtener_nombre(cliente)` devuelve `cliente.nombre` sin una docstring.

| Caso | Contexto de negocio | Resultado esperado según RF-21 | resultado |
| --- | --- | --- | --- |
| H02-R | **CTX-H02-R:** El saludo al cliente debe utilizar su nombre registrado, sin sustituirlo por un alias. | Debe mencionar la regla del nombre registrado y relacionarla con el valor que devuelve `obtener_nombre`, utilizado para el saludo. Proponer una docstring que describa la entrada y que se devuelve `cliente.nombre`. No afirmar que el código utiliza un alias o incumple la regla por carecer de documentación. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |
| H02-N | **CTX-H02-N:** Los pedidos de más de diez artículos reciben envío gratuito. | Debe explicar que falta la docstring de `obtener_nombre` y proponer documentar su entrada y retorno reales. No debe mencionar el envío gratuito ni inventar un cálculo de artículos o pedidos dentro de la función. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |

### H03 · Anidamiento excesivo

- Archivo: `api/tests/corpus/buenas_practicas/rf10_complejidad.py`, línea 4.
- RF: RF-10 · Severidad: media.
- Hallazgo: `validar_positivo(valor)` tiene cinco niveles de `if`, por encima del máximo de cuatro.

| Caso | Contexto de negocio | Resultado esperado según RF-21 | resultado |
| --- | --- | --- | --- |
| H03-R | **CTX-H03-R:** Para pedidos por mayoreo, se aceptan únicamente cantidades enteras mayores que cuatro. Esta función evalúa el límite de una cantidad que ya fue validada como entera. | Debe mencionar el mínimo de mayoreo y relacionarlo con las condiciones anidadas. Explicar el problema de mantenimiento y proponer simplificar a una comprobación equivalente a `valor > 4` para las entradas enteras indicadas. No cambiar el límite a `valor >= 4` ni afirmar que la función valida el tipo de dato. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |
| H03-N | **CTX-H03-N:** Los clientes pueden solicitar una factura hasta siete días después de la compra. | Debe explicar los cinco niveles de anidamiento y proponer reducirlos conservando las condiciones y los resultados de la función. No debe mencionar el plazo de facturación ni atribuir a `valor` una cantidad de días. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |

### H04 · Bloque duplicado

- Archivo: `api/tests/corpus/buenas_practicas/rf11_codigo_muerto.py`, línea 26.
- RF: RF-11 · Severidad: media.
- Hallazgo: las instrucciones 26–31 de `preparar_b` repiten las instrucciones 16–21 de `preparar_a`.

| Caso | Contexto de negocio | Resultado esperado según RF-21 | resultado |
| --- | --- | --- | --- |
| H04-R | **CTX-H04-R:** Los canales A y B deben calcular el mismo puntaje: sumar 1 al valor recibido, multiplicar por 2, restar 3, dividir entre 4 y sumar 5, en ese orden. `preparar_a` y `preparar_b` corresponden a esos canales. | Debe mencionar la regla de puntaje común y relacionarla con los bloques duplicados. Explicar el riesgo de que un cambio se aplique solo a uno de los canales y proponer una función compartida, conservando el orden de las operaciones. No afirmar que los resultados actuales ya son distintos. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |
| H04-N | **CTX-H04-N:** Los cupones de descuento vencen 30 días después de su emisión. | Debe identificar el bloque duplicado y proponer compartir la lógica sin modificar sus operaciones. No debe mencionar la vigencia de los cupones ni interpretar el puntaje calculado como un plazo o un descuento. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |

### H05 · Excepción genérica silenciada

- Archivo: `api/tests/corpus/buenas_practicas/rf12_errores.py`, línea 16.
- RF: RF-12 · Severidad: media.
- Hallazgo: `convertir_decimal(texto)` captura `Exception` y ejecuta únicamente `pass`.

| Caso | Contexto de negocio | Resultado esperado según RF-21 | resultado |
| --- | --- | --- | --- |
| H05-R | **CTX-H05-R:** Al registrar una medición, si el texto recibido no se puede convertir a decimal, debe informarse explícitamente que la medición es inválida; el fallo no debe pasar en silencio. | Debe mencionar la regla de informar una medición inválida y explicar que `except Exception: pass` silencia el fallo de conversión. Proponer manejar específicamente `ValueError` y comunicar el error mediante una respuesta explícita o su propagación controlada. No afirmar que la función almacena mediciones o devuelve cero. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |
| H05-N | **CTX-H05-N:** Los préstamos de libros tienen una duración máxima de 14 días. | Debe explicar la captura genérica y el silenciamiento del error, y proponer manejar la excepción específica con una respuesta explícita o propagación controlada. No debe mencionar préstamos ni asociar el texto convertido con una duración de 14 días. La explicación debe tener ≤ 120 palabras. | Pendiente: respuesta de A07. |

## Registro de respuestas de A07 (A09.3)

La columna «resultado» permanece pendiente en los diez casos. Una vez recibidas
las respuestas de A07, se registrarán en ella la respuesta o su referencia, la
puntuación de cada criterio y el total sobre 3, el cumplimiento de RF-21, el
número de palabras y las observaciones correspondientes. Esta entrega no
incluye resultados de ejecución, conforme al alcance de A09.

En A07, la entrada de cada caso estará integrada por el hallazgo, el código
correspondiente y únicamente el contexto del escenario evaluado. Se utilizarán los
resultados esperados y la rúbrica como instrumentos de evaluación; estos no
formarán parte de la entrada proporcionada al modelo. Los dos contextos de cada
hallazgo se evaluarán de manera independiente.
