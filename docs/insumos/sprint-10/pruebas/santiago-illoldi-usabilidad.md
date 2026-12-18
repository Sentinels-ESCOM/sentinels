# SP10-A34 · Pruebas de usabilidad · Francisco Javier Santiago Illoldi

Guion, tareas y cuestionario: plan SP9-A33 (`docs/insumos/sprint-09/flores-plan-usabilidad-s9.md`). Mínimo **2 personas**, máximo 3, que programen y no sean del equipo ni hayan respondido con otro integrante. **Sin nombres, correos ni teléfonos**: cada persona es un código (`santiago-illoldi-01`, `santiago-illoldi-02`, `santiago-illoldi-03`). Se hace en la web desplegada; anota la fecha. Cierre: sábado 28-nov 20:00.

## Sesión santiago-illoldi-01

Perfil (sin datos personales): ¿programa en Python? Sí · ¿usa GitHub? Sí · ¿es del equipo? No · Fecha y hora: 28 de noviembre de 2026 a las 08:34 · Versión: desplegada el 26 de noviembre de 2026

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | Solo | 5 minutos | Inicio y Proyectos | Inició en la pantalla, posteriormente creó un proyecto y cargó un archivo otorgado por el integrante de Sentinels para fines demostrativos, el archivo cargó correctamente.  |
| T2 | Solo | 6 minutos | Proyectos, reglas | Encontró la parte de procesar el contexto, adjuntó manualmente el contexto y tras ser enviado a la pantalla reglas confirmó que las reglas de negocio estaban bien identificadas. |
| T3 | Solo | 3 minutos | Proyectos y análisis | Inició el análisis del proyecto e identificó los hallazgos con su respectiva línea.  |
| T4 | Solo | 5 minutos | Análisis | Tras solicitar la explicación de la IA de dos hallazgos, verificó en el código los errores mencionados y la explicación le pareció sencilla de entender. |
| T5 | Solo | 2 minutos | Análisis | Solicitó una propuesta de alternativas y dichas propuestas le parecieron razonables y fáciles de aplicar |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |

Respuestas abiertas (resumidas, sin datos personales):

1. En la aceptación de la IA, daba vueltas innecesarias y hacía que me tardara en entender cómo funcionaba esa parte.
2. El botón de <<Analizar código>> al inicio de la creación del proyecto me parece innecesario que esté activo sin antes haber cargado un archivo. Es útil, pero no debería ir ahí
3. La sección del entorno aislado creo que sería el último paso para que sea en verdad un proyecto completo
4. Encontré todo lo que buscaba

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- El botón de analizar debería estar apagado hasta que un proyecto esté cargado, que esté en la interfaz al inicio despista 
- Al aceptar la IA me regresa a las reglas de negocio e impide que  Procese el contexto, al entrar nuevamente la aceptación se marca como "Aceptar" y puedo procesar mi contexto finalmente

## Sesión santiago-illoldi-02

Perfil (sin datos personales): ¿programa en Python? Sí · ¿usa GitHub? Sí · ¿es del equipo? No · Fecha y hora: 14:14 · Versión: desplegada el 26 de noviembre de 2026

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | Solo | 3 minutos | Inicio y Proyectos | Inició en la pantalla, posteriormente creó un proyecto y cargó un archivo de elaboración propia, cargó el archivo sin problema |
| T2 | Solo | 5 minutos | Proyectos, reglas | Encontró la parte de procesar el contexto, adjuntó el archivo con extención .md del contexto y cuando fue enviado a la pantalla reglas confirmó que las reglas de negocio estaban bien identificadas, a excepción de algunas que parecían duplicadas. |
| T3 | Solo | 5 minutos | Proyectos y análisis | Inició el análisis del proyecto e identificó los hallazgos con su respectiva línea.  |
| T4 | Solo | 4 minutos | Análisis | Después de solicitar una explicación, la IA tradó mucho, pero al final la explicación fue entendible y fácil de implementar. |
| T5 | Solo | 6 minutos | Análisis | Solicitó una propuesta de alternativas y dichas propuestas le parecieron razonables, con excepción de aquellos casos en las que no cumplía las "3 checks" |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 5 | 4 | 5 | 5 | 5 | 5 | 4 | 3 |

Respuestas abiertas (resumidas, sin datos personales):

1. Aunque en la pantalla de <<Proponer alternativas>> sí indicaba lo que estaba pasando, me generó duda la cantidad de consultas de IA, realmente esa parte estuvo cargando todo el tiempo de la prueba, entonces no sabía cuantas consultas tenía.
2. Lo mismo de mi respuesta pasada, al no saber cúantas consultas tengo, me resultó difícil saber si al pedir otra explicación fallaría, debido al tiempo que este tardaba en responder.
3. La parte de aplicar dichos cambios en ttu código y que al final tú puedas correrlo sin tener que descargarlo para poder ver si efectivamente esos cambios funcionaron.
4. La parte de ejecución de las alternativas, me gusta ver que en efecto funcione, y no solo pedirlo y confiar en lo que propone la IA.

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- La sección de las reglas de negocio fue algo confusa, aunque efectivamente identificó las reglas, hubo momentos en los que una regla parecía duplicada, pero era como una extensión de la misma regla, siento que debería dejarlo como una sola para que no genere confusiones.


## Qué hice, con mis palabras

Para estas pruebas de usabilidad de Sentinels me encargué de entrevistar a 2 personas, estas personas son programadores desde hace 5 y 3 años respectivamente, entonces su opinión es sólida y sensata, me encargué de darles las instrucciones sin caer en brindarles ayuda (a menos que lo pidieran), ya que eso rompería el propósito de esta prueba de usabilidad y también de estar anotando su progreso y posibles fallas del sistema para poder notificar al equipo.
Y finalmente le realicé una pequeña encuesta sobre qué tal le pareció el proyecto y anoté sus propuestas de mejora y comentarios.
