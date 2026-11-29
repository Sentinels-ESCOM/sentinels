# SP10-A33 · Pruebas de usabilidad · María Fernanda Olivares Morales

Guion, tareas y cuestionario: plan SP9-A33 (`docs/insumos/sprint-09/flores-plan-usabilidad-s9.md`). Mínimo **2 personas**, máximo 3, que programen y no sean del equipo ni hayan respondido con otro integrante. **Sin nombres, correos ni teléfonos**: cada persona es un código (`olivares-01`, `olivares-02`, `olivares-03`). Se hace en la web desplegada; anota la fecha. Cierre: sábado 28-nov 20:00.

## Sesión olivares-01

Perfil (sin datos personales): ¿programa en Python? Sí · ¿usa GitHub? Sí · ¿es del equipo? no · Fecha y hora: 28-nov-2026 19:28 · Versión: desplegada el jue 26-nov 22:00

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | solo | 2 min | Inicio / Proyectos | Logró crear su cuenta y subir el archivo `.py` sin inconvenientes. |
| T2 | con ayuda | 2 min | Cargar código y contexto | No entendía de qué trataba la aplicación ni el propósito de las reglas de negocio; requirió explicación breve para ubicar el contexto. |
| T3 | con ayuda | 3 min | Tablero de hallazgos | Corrió el análisis, pero se saturó con la cantidad de información mostrada y no comprendió qué significa la sección de «Reglas evaluadas». |
| T4 | no | 2 min | Tablero de hallazgos | Al no comprender la estructura del tablero ni cómo interactuar con los resultados, no llegó a solicitar la explicación con IA. |
| T5 | no | 1 min | Tablero de hallazgos | No ubicó ni ejecutó la opción de exportar reporte tras confundirse con la lectura del tablero. |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 1 | 1 | 1 | 2 | 1 | 1 |

Respuestas abiertas (resumidas, sin datos personales):

1. Lo único que pudo hacer completamente solo fue subir el archivo `.py`.
2. Se atoró en el tablero de hallazgos porque está muy lleno de información y no se entiende qué son las «Reglas evaluadas».
3. Mejoraría la pantalla poniendo más textos de ayuda y siendo mucho más claros con el usuario.
4. Comentó que al entrar ni siquiera se entiende de qué trata la aplicación (calificó la facilidad y claridad general con 1 de 5).

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- **Qué se vio:** El usuario no comprendió el propósito general de la herramienta al entrar y se sintió abrumado por la densidad visual del tablero, sin entender la función de «Reglas evaluadas».
- **En qué pantalla:** Portada / Proyectos (`/proyectos`) y Tablero de hallazgos (`/proyectos/[id]/analisis`).
- **Cómo lo cambiarías:** Agregar un subtítulo o tarjeta introductoria breve en la vista de inicio explicando qué hace Sentinels en una oración, e incluir tooltips o textos de ayuda cortos en cada bloque del tablero (especialmente en «Reglas evaluadas»).

## Sesión olivares-02

Perfil (sin datos personales): ¿programa en Python? Sí · ¿usa GitHub? Sí · ¿es del equipo? no · Fecha y hora: 28-nov-2026 19:32 · Versión: desplegada el jue 26-nov 22:00

| Tarea | Resultado (solo / con ayuda / no / bloqueada) | Tiempo aproximado | Pantalla | Qué intentó y qué ocurrió |
|---|---|---|---|---|
| T1 | solo | 2 min | Inicio / Proyectos | Creó su cuenta y subió el archivo `.py` sin problemas. |
| T2 | no | 2 min | Cargar código y contexto | No comprendió para qué sirve la aplicación ni qué se puede hacer en ella, por lo que no completó el contexto de negocio. |
| T3 | con ayuda | 3 min | Tablero de hallazgos | Ejecutó el análisis, pero encontró la interfaz demasiado saturada y no entendió para qué sirve el tablero de hallazgos ni las «Reglas evaluadas». |
| T4 | no | 2 min | Tablero de hallazgos | Al no haber explicaciones visibles en la pantalla sobre cómo inspeccionar un hallazgo, no solicitó la explicación con IA. |
| T5 | no | 1 min | Tablero de hallazgos | No logró identificar cómo exportar el reporte de resultados. |

| P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 1 | 1 | 1 | 2 | 1 | 1 |

Respuestas abiertas (resumidas, sin datos personales):

1. Pudo subir el archivo `.py` por su cuenta sin dificultad.
2. Se atoró en el tablero de hallazgos porque no entendió para qué servía ni qué significaban las «Reglas evaluadas», señalando que todo resulta confuso.
3. Percibió la interfaz demasiado saturada y con casi nula explicación hacia el usuario (calificó la facilidad/claridad con 1 de 5).
4. Sugirió incorporar un instructivo o guía rápida de usuario desde el inicio para entender para qué sirve la app y qué acciones se pueden realizar.

Área de mejora (qué se vio, en qué pantalla, cómo lo cambiarías):

- **Qué se vio:** Falta de orientación inicial (onboarding) y sobrecarga de información en la vista de resultados, lo que impide que un usuario nuevo entienda el flujo completo de análisis, explicación con IA y exportación.
- **En qué pantalla:** Inicio / Proyectos (`/proyectos`) y Tablero de hallazgos (`/proyectos/[id]/analisis`).
- **Cómo lo cambiarías:** Incorporar una guía rápida paso a paso visible en el primer uso (1. Sube tu código, 2. Agrega reglas opcionales, 3. Analiza y revisa hallazgos) y añadir descripciones breves debajo de los encabezados principales del tablero.

## Qué hice, con mis palabras

Apliqué el guion de pruebas de usabilidad sobre la versión candidata desplegada con dos participantes externos que programan en Python (`olivares-01` y `olivares-02`), registrando sus tiempos, dificultades y calificaciones sin incluir datos personales. Ambos participantes lograron subir su archivo `.py` de forma autónoma, pero coincidieron en que la interfaz carece de contexto inicial y presenta un tablero de hallazgos saturado donde no se comprende la función de las reglas evaluadas. A partir de sus observaciones documenté propuestas concretas de mejora enfocadas en incorporar una guía rápida de uso y textos explicativos en el tablero.