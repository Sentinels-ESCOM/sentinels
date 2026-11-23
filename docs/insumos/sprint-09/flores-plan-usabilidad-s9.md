# SP9-A33 · Plan de pruebas de usabilidad de Sentinels

**Responsable del plan:** Mariana Flores López  
**Preparación:** Sprint 9  
**Aplicación prevista:** Sprint 10  
**Propósito:** observar cómo usan Sentinels personas que programan y, sobre todo, y ver nuestras areas de oportunidad.

Para elaborar esta encuentra se retoma las preguntas sobre navegación, carga, hallazgos y estados de la encuesta del Sprint 8 (`docs/insumos/sprint-08/ortiz-encuesta-s8.md`) y las tareas de ejemplo indicadas para SP9-A33. Si la profesora comparte ejemplos adicionales de la clase, se revisarán antes de aplicar el formulario.

## A33.1 · Quién puede probar y cómo conseguir participantes

Puede participar cualquier persona ajena al equipo de Sentinels que tengan conocimientos o experiencia programando en Python y utilicen GitHub. No necesita conocer Sentinels: precisamente interesa ver si entiende la interfaz por primera vez. Aquellas personas que nunca ha programado no cuenta para la muestra, porque no es el público al que se dirige nuestro producto y tendría dificultades para interpretar los hallazgos del código ni el lenguaje ocupado. Tampoco cuenta un integrante del equipo, porque ya conoce las pantallas y sus decisiones de diseño.

Cada integrante invitará a dos personas que cumplan el perfil; si consigue una tercera dentro del plazo, también podrá incluirla. Puede contactar compañeros de otra materia, egresados o conocidos que programen. Antes de iniciar, preguntará únicamente si la persona ha programado y si ya participó con otro integrante. Una persona responde una sola vez para evitar duplicados. 

**Meta mínima:** 11 integrantes × 2 personas = **22 encuestas**.  
**Meta máxima:** 11 integrantes × 3 personas = **33 encuestas**.

## A33.2 · Sesión y encuesta

La persona recibirá la dirección de la web desplegada, deberan preguntarle si tiene algun proyecto escrito unicamente en python y si cuentan con alguna documentación, de no ser así se le podrá proporcionar un proyecto ZIP de práctica que se pueda compartir, ademas deberá crear una cuenta o si se permité compartir una cuenta. Se le pedirá que piense en voz alta, sin explicarle dónde están los botones. El observador registrará si completó cada tarea por sí sola, con ayuda o si no pudo completarla. Un error del servicio que impida continuar se anotará como «bloqueada por falla» y no se confundirá con una dificultad de uso. 

| Tarea | Instrucción para la persona | Criterio de éxito observable |
|---|---|---|
| T1. Crear o abrir un proyecto | «Encuentra dónde puedes agregar un proyecto y carga tu zip». | Llega a la pantalla del proyecto y confirma que el archivo quedó cargado, sin indicaciones del observador. |
| T2. Revisar el análisis de la documentación (en el caso de tener)| «Usa el texto de ladocumentación de tu proyecto y busca la opción “Procesar con IA”. Revisa la lista que produjo Sentinels: ¿De?». | La persona encuentra la opción para procesar el contexto, obtiene la lista de elementos y puede identificar al menos un elemento y el tipo que le asignó Sentinels. Si la función no está disponible, se registra «no disponible». |
| T3. Analizar y ubicar un resultado | «Inicia el análisis y dime cuándo terminó; después abre un hallazgo». | Inicia el análisis, distingue el estado de espera del resultado terminado y abre un hallazgo con archivo y línea visibles. |
| T4. Entender la explicación de IA | «Lee la explicación de IA del hallazgo que abriste. ¿Te resulta entendible? Cuéntame con tus palabras qué significa y qué parte te causa dudas». | La persona puede explicar la idea principal de la explicación sin ayuda. El observador anota qué términos o partes no entendió; si no aparece una explicación de IA, registra «no disponible». |
| T5. Consultar una propuesta de corrección | «Abre una alternativa de corrección que muestre Sentinels. ¿Entiendes qué cambio propone y sí esta justificado? No necesitas modificar el código». | La persona encuentra la propuesta y puede decir qué cambiaría y le hace sentido la justificación de la corrección. Si el hallazgo no ofrece alternativas, se registra «no disponible» y se anota el motivo. |


Después de las tareas se aplica este cuestionario. En las preguntas 1 a 4, **1 = muy difícil**, **2 = difícil**, **3 = ni fácil ni difícil**, **4 = fácil**, **5 = muy fácil**. En las preguntas 5 a 8, **1 = nada claro o intuitivo** y **5 = muy claro o intuitivo**, con 2, 3 y 4 como grados intermedios. «No aplica» se permite cuando la función no estuvo disponible; no entra en los promedios.

| # | Pregunta | Respuesta |
|---|---|---|
| 1 | ¿Qué tan fácil fue encontrar dónde cargar el proyecto? | 1–5 / No aplica |
| 2 | ¿Qué tan fácil fue iniciar el análisis? | 1–5 / No aplica |
| 3 | ¿Qué tan fácil fue encontrar y abrir un hallazgo? | 1–5 / No aplica |
| 4 | ¿Qué tan fácil fue encontrar una alternativa de corrección? | 1–5 / No aplica |
| 5 | ¿Qué tan intuitiva te pareció la navegación entre proyecto, resultados y hallazgos? | 1–5 / No aplica |
| 6 | ¿Qué tan claros fueron los mensajes mientras el sistema cargaba, analizaba o terminaba? | 1–5 / No aplica |
| 7 | ¿Qué tan entendible te resultó la explicación de IA del hallazgo? | 1–5 / No aplica |
| 8 | ¿Qué tan clara te resultó la lista de elementos y tipos obtenida del análisis de la documentación? | 1–5 / No aplica |

Preguntas abiertas, con espacio para respuestas en el formulario:

1. ¿En qué momento no te quedó claro qué debías hacer o qué estaba haciendo Sentinels? ¿Qué viste en pantalla?
2. ¿Qué texto, botón, dato del hallazgo o mensaje te resultó confuso? ¿Cómo lo escribirías tú?
3. ¿Qué cambiarías o agregarías para que Sentinels fuera más fácil de utilizar?
4. ¿Hubo algo que esperabas encontrar y no encontraste? Describe dónde lo buscaste.

## A33.3 · Registro, resumen e informe de mejoras

Se preparará un formulario con las ocho escalas y las cuatro preguntas abiertas. El observador llenará una tabla aparte para las cinco tareas. El formulario debe permitir respuestas sin recopilar automáticamente correos y para identificar su cuestionario con la tabla de tareas; en el formulario se debé el Código anónimo: nombre del entrevistador y un ID (ejemplo MARIANA-01, id corresponde a la persona N encuestada). No se subirán al repositorio las respuestas textuales que identifiquen a una persona; si una respuesta incluye datos personales, se quitarán antes de compartir un resumen.

**Una fila por participante y tarea en la tabla de observación:**

| Código anónimo | Integrante | Fecha | Tarea | Resultado (solo / ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|---|---|---|
| ______-01 | ______ | ______ | T1 | ______ | ______ | ______ | ______ |

**Una fila por participante en el resumen del formulario:**

| Código anónimo | P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 | Tema principal de las respuestas abiertas |
|---|---|---|---|---|---|---|---|---|---|
| ______-01 | __ | __ | __ | __ | __ | __ | __ | __ | ______ |

Cuando terminen todas las sesiones de la encuesta, se contará cuántas personas participantes cumplieron el perfil: saben programar, no forman parte del equipo y no respondieron antes con otro integrante. Ese será el total de participantes válidos. Para cada tarea se contará cuántas personas la completaron solas, con ayuda, no la completaron o quedaron bloqueadas por una falla. El porcentaje de éxito autónomo será `completaron solos ÷ participantes que pudieron intentar la tarea × 100`; se informará también el número de sesiones en las que una falla de Sentinels impidió continuar una tarea. Para cada pregunta de escala se informarán el número de respuestas válidas, su promedio y cuántas fueron 1 o 2. «No aplica» no se suma ni se trata como una mala calificación. Las respuestas abiertas y las notas se agruparán por pantalla y tema; se contará cuántas personas mencionaron cada dificultad. Las mejoras se priorizarán por frecuencia y por cuánto impiden completar una tarea, conservando ejemplos anónimos de lo observado.

**Plantilla del informe de áreas de mejora (llenar en Sprint 10):**

| Id | Qué se observó, con evidencia anónima | En qué pantalla o paso | Personas afectadas / sesiones válidas | Cómo lo cambiaríamos | Prioridad y motivo |
|---|---|---|---|---|---|
| M-01 | ______ | ______ | __ / __ | ______ | ______ |
| M-02 | ______ | ______ | __ / __ | ______ | ______ |
| M-03 | ______ | ______ | __ / __ | ______ | ______ |

Totales del futuro informe: **____ participantes válidos**, **____ tareas completadas sin ayuda de ____ intentadas**, **____ áreas de mejora identificadas**. Antes de proponer una corrección se distinguirá si la dificultad vino de la interfaz, de un mensaje poco claro o de una falla técnica del despliegue.

## A33.4 · Calendario de aplicación en Sprint 10

Las fechas de esta tabla son **límites de trabajo propuestos** dentro de ese sprint; el equipo deberá ajustarlas si se publica un cierre diferente. Cada integrante aplica las sesiones antes de su límite y entrega la tabla y el formulario para consolidar el informe.

| Integrante | Personas mínimas | Tercera persona opcional | Fecha límite propuesta para sus sesiones |
|---|---:|---:|---|
| Luis | 2 | 1 | 26-nov-2026, 20:00 |
| Sergio | 2 | 1 | 26-nov-2026, 20:00 |
| Mau | 2 | 1 | 26-nov-2026, 20:00 |
| Jorge | 2 | 1 | 26-nov-2026, 20:00 |
| Jessica | 2 | 1 | 26-nov-2026, 20:00 |
| Juan José | 2 | 1 | 27-nov-2026, 20:00 |
| Diego | 2 | 1 | 27-nov-2026, 20:00 |
| María Fernanda | 2 | 1 | 27-nov-2026, 20:00 |
| Francisco | 2 | 1 | 27-nov-2026, 20:00 |
| Mariana | 2 | 1 | 27-nov-2026, 20:00 |
| Hannia | 2 | 1 | 27-nov-2026, 20:00 |
| **Total** | **22** | **hasta 11 más** | **Consolidación propuesta: 28-nov-2026, 20:00** |


