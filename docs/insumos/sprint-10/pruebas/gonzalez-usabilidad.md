# SP10-A32 · Pruebas de usabilidad · Diego González Hernández

Guion, tareas y cuestionario: plan SP9-A33 (`docs/insumos/sprint-09/flores-plan-usabilidad-s9.md`). Mínimo **2 personas**, máximo 3, que programen y no sean del equipo ni hayan respondido con otro integrante. **Sin nombres, correos ni teléfonos**: cada persona es un código (`gonzalez-01`, `gonzalez-02`, `gonzalez-03`). Se hace en la web desplegada; anota la fecha. Cierre: sábado 28-nov 20:00.

## Sesión gonzalez-01

Perfil (sin datos personales): ¿programa en Python? sí, nivel básico a intermedio · ¿usa GitHub? sí, de forma ocasional · ¿es del equipo? no · Fecha y hora: 28-nov, tarde · Versión: desplegada el 26-nov (versión candidata), en `sentinels-web-phi.vercel.app`

Proyecto usado: el zip de práctica de la Cafetería (SP9-A14) y su `DOCUMENTACION.md`. La persona creó su propia cuenta.

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | solo | no se anotó | Proyectos / página del proyecto | Encontró rápido cómo crear el proyecto y, dentro, la opción para subir el .zip. Dudó un segundo si el .zip se subía al crear el proyecto o ya dentro de él; al entrar al proyecto le quedó claro. |
| T2 | solo | no se anotó | Página del proyecto («Contexto de negocio») y contexto | Pegó la documentación, guardó y usó «Procesar con IA». Tardó unos segundos en confirmar si había que guardar el texto antes de procesarlo. Algunas reglas de la lista le sonaron técnicas o genéricas frente a lo que hace la cafetería, aunque entendió qué representa cada una. |
| T3 | solo | no se anotó | Tablero de hallazgos | Inició el análisis y esperó. Mientras corría no estuvo segura de si seguía avanzando o se había quedado detenido, hasta que cambió el estado y salieron los resultados. Abrir un hallazgo desde la lista fue sencillo. |
| T4 | solo | no se anotó | Detalle del hallazgo («Explicar con IA») | Explicó con sus palabras que señala el problema detectado en ese fragmento y por qué conviene corregirlo. Duda: mezcla una explicación general con términos internos de las reglas que no se entienden si no conoces el sistema. |
| T5 | solo | no se anotó | Detalle del hallazgo («Proponer alternativas») | Entendió qué líneas cambian y que el motivo tiene sentido técnico, pero le costó ver a primera vista los pros y contras de aplicar la alternativa frente a dejar el código como está. |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 5 | 4 | 4 | 4 | 4 | 3 | 4 | 3 |

Respuestas abiertas (resumidas, sin datos personales):

1. Al pegar la documentación: no tenía claro qué pasaba justo antes y después de procesarla con la IA.
2. En la documentación no es evidente si el texto ya quedó guardado ni si «Procesar con IA» usa lo guardado en el servidor. Lo escribiría «Guardar documentación y extraer reglas con IA», o mostraría un indicador de «Guardado» / «Sin guardar».
3. Nada; le pareció bien.
4. Esperaba un resumen de cómo se conectan las reglas sacadas de la documentación con los hallazgos del código, y una indicación más clara del impacto de aplicar o no una alternativa.

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- **Qué se vio:** dudó si debía guardar el texto pegado antes de «Procesar con IA» y si el botón procesa lo que está en el cuadro o lo guardado (T2, P8 = 3). **Pantalla:** página del proyecto, cuadro «Contexto de negocio», y la página del contexto. **Cómo lo cambiaría:** un indicador junto al cuadro que diga «Guardado» o «Sin guardar», y que el botón diga qué hace («Extraer reglas con IA del contexto guardado»).
- **Qué se vio:** durante el análisis no sabía si seguía avanzando (T3, P6 = 3). **Pantalla:** tablero de hallazgos, etapas del análisis. **Cómo lo cambiaría:** que la etapa «Analizando» muestre avance (por ejemplo, «archivo 3 de 8») o el tiempo transcurrido.

## Sesión gonzalez-02

Perfil (sin datos personales): ¿programa en Python? sí, nivel básico a intermedio · ¿usa GitHub? sí, de forma regular · ¿es del equipo? no · Fecha y hora: 28-nov, tarde · Versión: desplegada el 26-nov (versión candidata), en `sentinels-web-phi.vercel.app`

Proyecto usado: el zip de práctica de la Cafetería (SP9-A14) y su `DOCUMENTACION.md`. La persona creó su propia cuenta.

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | solo | ~2 min | Proyectos / página del proyecto | Creó el proyecto y subió el .zip. Dudó si el .zip se elegía al crear el proyecto o ya dentro, y revisó que el archivo hubiera entrado completo antes de avanzar. |
| T2 | solo | ~3 min | Página del proyecto («Contexto de negocio») y contexto | Pegó la documentación, usó «Procesar con IA» y revisó la lista. Dudó si primero había que guardar el texto y luego procesarlo, o si las dos cosas pasaban juntas. Algunos puntos de la lista le parecieron amplios frente a lo que leyó en el .md. |
| T3 | solo | ~2–3 min | Tablero de hallazgos | Inició el análisis y estuvo atenta a las señales de avance para saber si seguía corriendo o ya había terminado. Abrir un hallazgo fue directo. |
| T4 | solo | no se anotó | Detalle del hallazgo («Explicar con IA») | Explicó que le dice qué está mal o qué conviene mejorar y qué riesgo representa. Duda: usa términos o referencias internas sin explicarlas ahí, y suena más a nota técnica del sistema que a explicación del código. |
| T5 | solo | no se anotó | Detalle del hallazgo («Proponer alternativas») | Entendió la idea general del cambio, pero le gustaría ver por qué esa opción conviene más que otra cuando hay varias. |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 4 | 4 | 4 | 3 | 4 | 3 | 4 | 3 |

Respuestas abiertas (resumidas, sin datos personales):

1. Al pegar la documentación y pasar al análisis: no le quedó claro el orden exacto de los pasos ni qué se tomaba como guardado o listo.
2. «Procesar con IA» en la documentación; lo pondría «Extraer reglas de la documentación con IA», para distinguirlo de analizar el código.
3. Indicadores más claros de cada paso (qué ya quedó guardado, qué está en curso y qué sigue) y una lista de la documentación más legible.
4. Ver cómo se relaciona cada regla de la documentación con los hallazgos del código, y una forma más rápida de volver a la vista anterior sin perder el hilo.

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- **Qué se vio:** no supo el orden de los pasos entre pegar la documentación, procesarla y analizar, ni qué ya estaba guardado (T2, P8 = 3). **Pantalla:** página del proyecto y página del contexto. **Cómo lo cambiaría:** renombrar el botón a «Extraer reglas de la documentación con IA» y poner en la página del proyecto una lista de pasos con su estado (código subido, contexto guardado, reglas extraídas, análisis).
- **Qué se vio:** al comparar alternativas no ve por qué una conviene más que otra (T5, P4 = 3). **Pantalla:** detalle del hallazgo, «Proponer alternativas». **Cómo lo cambiaría:** una línea por alternativa con su ventaja y su costo frente a dejar el código igual.

## Sesión gonzalez-03 (opcional)

No se hizo: se hicieron las 2 sesiones mínimas.

## Qué hice, con mis palabras

Hice 2 sesiones con personas que programan y no son del equipo, con el proyecto de la Cafetería. Las dos hicieron las 5 tareas solas. Donde más dudaron fue al pegar la documentación: no sabían si ya estaba guardada antes de «Procesar con IA». También les costó saber si el análisis seguía avanzando.
