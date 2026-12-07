# SP10-A29 · Pruebas de usabilidad · Jorge Samuel Mendoza Domínguez

Guion, tareas y cuestionario: plan SP9-A33 (`docs/insumos/sprint-09/flores-plan-usabilidad-s9.md`). A29.2 requiere **dos sesiones (o tres)** con personas que programen y no sean del equipo. **Sin nombres, correos ni teléfonos**: se usan los códigos anónimos `mendoza-01` y `mendoza-02`. Se prueba en la web desplegada. Cierre: sábado 28-nov 20:00.

## Datos de las sesiones

| Código | Fecha y hora | Versión probada | Perfil sin datos personales |
|---|---|---|---|
| mendoza-01 | 28/11/26 12:30 pm | Sin SHA disponible: el LEEME no identifica la versión; probado en https://sentinels-web-phi.vercel.app el 29-nov | Sesión simultánea con dos participantes, cada uno en su computadora; ambos externos al equipo y programan. Programan en Python: sí; usan GitHub: sí |
| mendoza-02 | 28/11/26 1:00 pm | Sin SHA disponible: el LEEME no identifica la versión; probado en https://sentinels-web-phi.vercel.app el 29-nov | Una persona, sesión individual; externa al equipo y programa. Programa en Python: sí; usa GitHub: sí |

## Resultados por tarea

### Sesión mendoza-01

| Tarea | Resultado (solo / con ayuda / no completada / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | Solo | ~2 min (incluye registro) | Inicio / Crear proyecto | Ambos participantes tuvieron que crear una cuenta primero. Encontraron el área de carga de ZIP, pero dudaron si incluir archivos de documentación (.txt/.md) dentro del ZIP rompería la restricción Solo Python. |
| T2 | Solo | ~2 min | Detalle de proyecto / Contexto | Ambos pegaron el texto de documentación y presionaron Procesar con IA. Obtuvieron la lista, pero les costó distinguir la diferencia práctica entre los tipos asignados, por ejemplo, regla de negocio y requerimiento. |
| T3 | Solo | ~1.5 min | Resultados de análisis | Iniciaron el análisis. Durante la espera no tuvieron claro si avanzaba ni cuánto faltaba. Al terminar, abrieron un hallazgo e identificaron archivo, línea y gravedad sin problemas. |
| T4 | Solo | ~1 min | Detalle del hallazgo | Comprendieron el riesgo principal explicado por la IA, inyección SQL o mala práctica, aunque les resultaron confusos los identificadores técnicos de las reglas, como S608. |
| T5 | Solo | ~1 min | Detalle del hallazgo (propuesta IA) | Encontraron la alternativa de corrección, entendieron el cambio propuesto y validaron la justificación. Notaron que tuvieron que prestar atención para diferenciar visualmente el hallazgo original de la propuesta de IA. |

### Sesión mendoza-02

| Tarea | Resultado (solo / con ayuda / no completada / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | Solo | ~1.5 min | Landing / Crear proyecto | La persona se registró por obligación para acceder. Cuestionó tener que subir un ZIP manualmente teniendo GitHub. Cargó el archivo y verificó su presencia sin indicaciones. |
| T2 | Solo | ~2 min | Proyecto / Documentación | La persona pegó el texto y ejecutó Procesar con IA. Identificó elementos y tipos, pero cuestionó la utilidad y precisión de las categorías porque no tenía una opción clara para validar o corregir cómo la IA interpretó las reglas. |
| T3 | Solo | ~1.5 min | Análisis / Lista de hallazgos | La persona ejecutó el análisis y criticó la falta de estados intermedios durante la espera. Al finalizar, abrió un hallazgo y ubicó archivo, línea y código de regla sin problemas. |
| T4 | Solo | ~1 min | Detalle del hallazgo | La persona comprendió la explicación técnica, pero señaló que la IA da una definición teórica en lugar de aterrizarla al contexto real del archivo. También criticó depender de bordes continuos o discontinuos para distinguir el origen. |
| T5 | Solo | ~1 min | Detalle del hallazgo (corrección) | La persona ubicó la alternativa de corrección y entendió el cambio y su justificación. Señaló ambigüedad en la sintaxis propuesta respecto al motor de base de datos específico del proyecto. |

## Cuestionario P1–P8

Los comentarios se resumen por sesión; mendoza-01 corresponde a los puntajes unificados de dos participantes.

### Sesión mendoza-01

| Pregunta | Puntaje | Comentario resumido |
|---|---:|---|
| P1 | 4 | Les resultó fácil, pero el registro previo y la duda sobre archivos de documentación en el ZIP generaron fricción. |
| P2 | 5 | El botón les pareció directo y muy fácil. |
| P3 | 4 | La relación entre archivo, línea y gravedad les ayudó a ubicar los hallazgos. |
| P4 | 4 | Les resultó fácil una vez dentro del hallazgo; necesitaron acostumbrarse a la distinción visual con trazo discontinuo. |
| P5 | 4 | Les pareció clara en general y con un flujo lineal. |
| P6 | 3 | Consideraron que faltaba retroalimentación del progreso por etapas mientras corrían las herramientas. |
| P7 | 4 | Les pareció clara en el concepto general, aunque algo técnica en las claves de regla. |
| P8 | 3 | Entendieron la lista, pero no qué significaba cada tipo ni cómo impactaba en el código. |

### Sesión mendoza-02

| Pregunta | Puntaje | Comentario resumido |
|---|---:|---|
| P1 | 4 | Le pareció rápido, pero el registro previo sin modo demo y el ZIP en lugar de un flujo directo con repositorio añadían fricción. |
| P2 | 5 | Le pareció directo. |
| P3 | 4 | Encontró rápido los hallazgos por archivo y línea; los códigos de regla sin traducir estorbaban en la lectura inicial. |
| P4 | 3 | Encontró la información, pero le pareció poco intuitivo distinguir el bloque original de la sugerencia por el borde discontinuo. |
| P5 | 4 | Le pareció una estructura lógica y directa, sin menús redundantes. |
| P6 | 2 | La pantalla de carga sin desglose de etapas le hizo pensar que la aplicación se había quedado colgada. |
| P7 | 3 | Consideró la explicación técnicamente válida, pero demasiado genérica y sin aterrizar el impacto al código del usuario. |
| P8 | 3 | Observó que la extracción funcionó, pero las etiquetas de tipo carecían de definición operativa y no quedaba claro cómo afectaban el resultado. |

### Promedios por pregunta

Promedios sobre **n = 2 registros de sesión**; mendoza-01 es un puntaje consolidado, no dos registros individuales.

| Pregunta | Promedio |
|---|---:|
| P1 | 4.0 |
| P2 | 5.0 |
| P3 | 4.0 |
| P4 | 3.5 |
| P5 | 4.0 |
| P6 | 2.5 |
| P7 | 3.5 |
| P8 | 3.0 |

## Respuestas abiertas resumidas

### Sesión mendoza-01

1. Los participantes tuvieron dos momentos de duda: antes de subir el ZIP, por la restricción Solo Python y la documentación en texto, y durante el análisis, porque solo vieron un estado de espera genérico, sin saber qué herramienta corría ni cuánto tardaría.
2. Consideraron que códigos como S608 no explicaban por sí solos la regla y que no entendieron los tipos de la documentación. Propusieron mostrar la categoría junto al código y agregar un tooltip o subtítulo que explicara cada tipo.
3. Propusieron agregar una barra de progreso por pasos durante el análisis y aclarar desde la carga de ZIP que se podían incluir archivos .md o .txt.
4. Esperaban un proyecto demo precargado y encontraron enlaces Cómo se usa (próximamente) y Privacidad (próximamente) en la página de inicio.

### Sesión mendoza-02

1. La persona participante señaló que durante el análisis la interfaz mostraba un estado genérico de espera, sin indicar qué motor trabajaba; según la persona participante, podían ser Ruff, Bandit, Semgrep o la IA. También indicó que no le quedó claro para qué servía la clasificación por tipos tras procesar la documentación.
2. La persona participante consideró confuso diferenciar reglas estáticas y sugerencias de IA mediante bordes continuos y discontinuos. Propuso etiquetas explícitas para indicar el origen y un título humano junto a códigos como S608.
3. La persona participante propuso mostrar el análisis en tiempo real por pasos, permitir editar o descartar los elementos extraídos antes de analizar y agregar un botón para copiar el código corregido con una nota sobre dependencias asumidas.
4. La persona participante buscó una vista de comparación tipo diff, con rojo y verde como en Git, para distinguir las líneas que se eliminan y se agregan en la alternativa de corrección.

## Áreas de mejora (A29.3)

Las prioridades de esta tabla son **propuestas del equipo**. Cada acción de «Cómo cambiarlo» es **propuesta mía**, no un cambio implementado ni una decisión ya aprobada. A29.3 requiere al menos un área por sesión con evidencia de qué se vio, en qué pantalla y cómo se cambiaría.

| ID | Qué se observó, con evidencia anónima | Pantalla o paso | Sesiones y personas afectadas | Cómo cambiarlo (propuesta mía) | Prioridad y motivo (propuesta del equipo) |
|---|---|---|---|---|---|
| AM-1 | En T3 no tuvieron claro si el análisis avanzaba ni cuánto faltaba; P6 fue 3 y 2. Ambas sesiones reportaron falta de progreso por etapas. | Resultados de análisis; Análisis / Lista de hallazgos (T3) | 2 sesiones; 3 participantes: 2 en mendoza-01 y 1 en mendoza-02 | Mostrar progreso por pasos durante el análisis. | Alta: P6 es el puntaje más bajo y el problema apareció en cada análisis. |
| AM-2 | En T2 obtuvieron la lista, pero no comprendieron bien los tipos; P8 fue 3 en ambas sesiones. En mendoza-02 también se cuestionó no poder validar o corregir la interpretación. | Detalle de proyecto / Contexto; Proyecto / Documentación (T2) | 2 sesiones; 3 participantes: 2 en mendoza-01 y 1 en mendoza-02 | Agregar un tooltip con la definición de cada tipo y permitir editar o descartar elementos antes de analizar. | Alta: P8 fue 3 en ambas sesiones y la clasificación fue una fricción común. |
| AM-3 | Códigos como S608 resultaron confusos o sin título humano; P3 fue 4 en ambas sesiones y P7 fue 4 y 3. | Lista de hallazgos (T3); Detalle del hallazgo (T4) | 2 sesiones; 3 participantes: 2 en mendoza-01 y 1 en mendoza-02 | Mostrar la categoría junto al código de regla. | Media: pudieron leer la explicación, pero los códigos estorbaron en la lectura inicial. |
| AM-4 | La distinción del hallazgo original y la sugerencia de IA mediante borde discontinuo requirió atención o resultó poco intuitiva; P4 fue 4 y 3. | Detalle del hallazgo / propuesta de IA o corrección (T5) | 2 sesiones; 3 participantes: 2 en mendoza-01 y 1 en mendoza-02 | Usar etiquetas explícitas para diferenciar el hallazgo y la propuesta de IA. | Media: P4 bajó a 3 en la sesión individual. |
| AM-5 | En mendoza-02, la persona participante consideró que la explicación era teórica y genérica, sin contexto del archivo; P7 fue 3. | Detalle del hallazgo (T4) | 1 sesión; 1 participante, mendoza-02 | Contextualizar la explicación al archivo. | Media: lo señaló principalmente la sesión individual. |
| AM-6 | En mendoza-02, la persona participante buscó una vista diff y un botón para copiar el código corregido; también señaló ambigüedad de sintaxis respecto al motor de base de datos del proyecto. La persona entendió la corrección sin ayuda. | Detalle del hallazgo / corrección (T5) | 1 sesión; 1 participante, mendoza-02 | Agregar una vista diff y un botón para copiar el código corregido. | Baja: la persona entendió la propuesta sin ayuda. |
| AM-7 | En ambas sesiones se mencionó fricción por el registro y la carga de ZIP; mendoza-01 dudó sobre incluir .md/.txt y mendoza-02 cuestionó no tener un flujo directo con repositorio. P1 fue 4 en ambas; T1 fue Solo. | Inicio / Crear proyecto (T1) | 2 sesiones; 3 participantes: 2 en mendoza-01 y 1 en mendoza-02 | Aclarar los archivos aceptados y ofrecer un modo demo. | Baja: ambas sesiones completaron T1 sin ayuda. |

## Limitaciones

- mendoza-01 fue una sesión simultánea con dos participantes, cada uno en su computadora; las notas y puntajes se unificaron, por lo que pudo haber influencia mutua.
- Las sesiones se realizaron después del cierre del 28-nov 20:00, con autorización de Luis para continuar.
- La instrucción de T2 del plan SP9-A33 estaba truncada en ¿De? y se usó una paráfrasis de su criterio de éxito.
- No hay SHA de la versión probada; el LEEME no proporciona uno.

## Qué hice, con mis palabras

Hice dos sesiones con dos amigos, para que utilizaran mi aplicación, sin intervención mía con el objetivo de encontrar problemas, hallazgos o áreas de mejora en la aplicación.