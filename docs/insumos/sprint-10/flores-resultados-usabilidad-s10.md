# SP10-A10 · Informe de resultados de usabilidad

**Responsable de la consolidación:** Mariana Flores López  
**Plan aplicado:** [SP9-A33 · Plan de pruebas de usabilidad](../sprint-09/flores-plan-usabilidad-s9.md)  
**Corte de revisión:** 29 de noviembre de 2026  
**Estado:** corte del 29 de noviembre a las 03:00 p.m., con 17 participantes válidos. Faltan resultados de Martínez, Toribio y Vera, además de las aclaraciones señaladas al final.

## 1. Fuentes y reglas de consolidación

Este informe se basa en las siguientes fichas de pruebas:
[Flores](pruebas/flores-usabilidad.md),[González](https://github.com/luisfernandomtzg/sentinels/blob/fed904f275902547823cce0a0896e1f56cf45dc4/docs/insumos/sprint-10/pruebas/gonzalez-usabilidad.md), [Ortiz](https://github.com/luisfernandomtzg/sentinels/blob/8bc0e09367bdc27f9a15e2681b49c634e58ba6e4/docs/insumos/sprint-10/pruebas/ortiz-usabilidad.md), [Olivares](https://github.com/luisfernandomtzg/sentinels/blob/27486b86586834ce102d13cc38d409ef244012d6/docs/insumos/sprint-10/pruebas/olivares-usabilidad.md), [Valois](https://github.com/luisfernandomtzg/sentinels/blob/ded17e07c3c00783387a4e879528c80a7b5081c5/docs/insumos/sprint-10/pruebas/valois-usabilidad.md), [Mendoza](https://github.com/luisfernandomtzg/sentinels/blob/976a5f9b639d8f044424c18cc959102659e0ba79/docs/insumos/sprint-10/pruebas/mendoza-usabilidad.md), [Santiago Illoldi](https://github.com/luisfernandomtzg/sentinels/blob/c3b457401cf87cfd44b661dd13fd2972e786a59e/docs/insumos/sprint-10/pruebas/santiago-illoldi-usabilidad.md) y [Santiago de Luis](https://github.com/luisfernandomtzg/sentinels/blob/df04b8eeea167de771fd9ee75e18fb4f44f3906f/docs/insumos/sprint-10/pruebas/santiago-usabilidad.md).

El éxito de cada tarea se calculó con todas las personas que la intentaron. «Solo» significa que la completaron sin ayuda. «Con ayuda» y «no» también cuentan como intentos; una falla técnica que impide continuar se informa aparte.

En las escalas, cada serie de puntajes se contó una sola vez. En `mendoza-01` participaron dos personas al mismo tiempo, pero la hoja les asigna una sola serie; `mendoza-02` corresponde a una tercera persona. Por eso hay **17 participantes y 16 series de puntajes**.
Las hojas indican que las personas programan en Python, usan GitHub y no pertenecen al equipo. 

## 2. A10.1 · Sesiones y participantes por integrante

| Integrante | Personas válidas documentadas | Registros de sesión/cuestionario | Situación de la fuente |
|---|---:|---:|---|
| Luis Fernando Martínez | 0 | 0 | Hoja local vacía; su rama de pruebas no agrega sesiones de usabilidad. |
| Sergio Vera | 0 | 0 | Hoja local vacía; no se localizó otra entrega de usabilidad en las ramas revisadas. |
| Mauricio Santiago de Luis | 2 | 2 | Dos sesiones individuales del 27 de noviembre, en rama remota. |
| Jorge Mendoza | 3 | 2 | `mendoza-01`: dos personas simultáneas; `mendoza-02`: una tercera persona distinta.|
| Alma Jessica Toribio | 0 | 0 | Hoja local vacía; no se localizó otra entrega de usabilidad en las ramas revisadas. |
| Juan José Valois | 2 | 2 | Dos personas observadas juntas el 27 de noviembre; códigos originales `usuario-01` y `usuario-02`, aquí identificados como `valois/usuario-01` y `valois/usuario-02`. |
| Diego González | 2 | 2 | Dos sesiones del 28 de noviembre «por la tarde». |
| María Fernanda Olivares | 2 | 2 | Dos registros del 28 de noviembre a las 19:28 y 19:32. |
| Francisco Javier Santiago Illoldi | 2 | 2 | Dos sesiones; la primera a las 08:34 del 28 y la segunda a las 14:14. |
| Mariana Flores | 2 | 2 | Dos sesiones del 27 y 28 de noviembre. |
| Hannia Ortiz | 2 | 2 | Dos sesiones del 25 y 27 de noviembre; la primera probó una versión desplegada el 25, distinta de la versión candidata del 26. |
| **Total de este corte** | **17** | **16** |  Una serie de puntajes de Mendoza representa a dos personas y se cuenta una sola vez en las escalas. |

El plan esperaba **entre 22 y 33 personas**. Hay resultados de 17, así que faltan **5** para llegar al mínimo. Las hojas vacías indican que no se entregaron resultados en esas fuentes; no prueban que sus integrantes no hayan hecho sesiones. Solo se cuentan pruebas realizadas antes del sábado 28 a las 20:00.

## 3. A10.2 · Resultado de las cinco tareas

| Tarea del plan | Solo / intentadas | Éxito autónomo | Con ayuda | No completada | Bloqueada por falla |
|---|---:|---:|---:|---:|---:|
| T1. Crear o abrir proyecto y cargar código | 17 / 17 | 100 % | 0 | 0 | 0 |
| T2. Procesar y revisar el contexto | 12 / 17 | 70,6 % | 4 | 1 | 0 |
| T3. Analizar y abrir un hallazgo | 15 / 17 | 88,2 % | 2 | 0 | 0 |
| T4. Entender la explicación de IA | 14 / 17 | 82,4 % | 1 | 2 | 0 |
| T5. Consultar una alternativa de corrección | 12 / 15 | 80 % | 3 | 0 | 0 |
| **Total de intentos comparables** | **70 / 83** | **84,3 %** | **10** | **3** | **0** |

En las dos fichas de **Olivares**, la fila T5 habla de **exportar un reporte**. La T5 del plan pedía **consultar una alternativa de corrección**. Por eso esas dos filas se excluyeron del cálculo de T5. En ambas fichas T3 aparece «con ayuda», aunque las notas no confirman que se haya abierto un hallazgo. Se conservó el resultado anotado con esta limitación.

En `flores-01`, GitHub llegó a su límite de peticiones. La persona siguió por ZIP y terminó T1 sin ayuda, así que T1 cuenta como «solo». Ninguna tarea de este corte quedó registrada como bloqueada por una falla técnica.

### Cuestionario de ocho escalas

Cada pregunta tiene **16 respuestas registradas**. Las dos personas de `mendoza-01` compartieron una calificación, que se cuenta una sola vez. La tabla muestra el promedio, la mediana y cuántas respuestas fueron 1 o 2. Como hay 16 puntajes por pregunta, la mediana se obtiene de los dos valores centrales. Nadie marcó «No aplica». Estas calificaciones expresan opiniones; los resultados observados de las tareas están en la tabla anterior.

| Pregunta del plan | Respuestas | Media | Mediana | Puntajes 1 o 2 |
|---|---:|---:|---:|---:|
| P1. Facilidad para encontrar dónde cargar el proyecto | 16 | 4,13 | 5 | 2 |
| P2. Facilidad para iniciar el análisis | 16 | 4,31 | 5 | 2 |
| P3. Facilidad para encontrar y abrir un hallazgo | 16 | 3,75 | 4 | 2 |
| P4. Facilidad para encontrar una alternativa | 16 | 3,63 | 4 | 2 |
| P5. Navegación entre proyecto, resultados y hallazgos | 16 | 3,69 | 4 | 2 |
| P6. Claridad de mensajes de espera y finalización | 16 | 3,88 | 4 | 3 |
| P7. Claridad de la explicación de IA | 16 | 4,00 | 4 | 2 |
| P8. Claridad de elementos y tipos del contexto | 16 | 3,50 | 3,5 | 2 |

`olivares-01` y `olivares-02` dieron 1 en P1, P3, P4, P5, P7 y P8, y 2 en P2 y P6. Sus respuestas P4 y P7 reflejan una impresión general, porque las fichas no registran que hayan consultado alternativas ni solicitado la explicación de IA. P8 también se interpreta: las notas no confirman que ambas personas revisaran la lista de elementos del contexto.

## 4. A10.3 · Áreas de mejora sustentadas por las hojas

La siguiente tabla reúne las dificultades descritas en las tareas y respuestas abiertas. La columna «Personas afectadas» indica cuántas de las **17 personas** mencionaron o mostraron cada problema. Una persona puede aparecer en varias filas. En `mendoza-01`, las notas se atribuyen a las dos personas de esa sesión. Las prioridades consideran cuántas personas tuvieron el problema y si les impidió avanzar. Los cambios de la tabla son propuestas; todavía no se presentan como realizados.

| ID | Evidencia anónima | Pantalla o paso | Personas afectadas / 17 | Cómo cambiarlo | Prioridad y motivo |
|---|---|---|---:|---|---|
| **M-01** | `flores-02`, `ortiz-02` y `valois/usuario-01` necesitaron ayuda para ubicar el procesamiento; `gonzalez-01` y `gonzalez-02` dudaron si había que guardar el texto antes de procesarlo. | Proyecto, cuadro de contexto y revisión del contexto | **5 / 17** | Mostrar «Sin guardar» / «Guardado», aclarar el orden «guardar → procesar → revisar» y dar nombre directo a la acción de IA junto al texto. | **Alta:** T2 fue autónoma en 12/17 intentos; tres de estas cinco personas requirieron indicación. |
| **M-02** | `olivares-01` y `olivares-02` no entendieron al inicio el propósito de la aplicación ni «Reglas evaluadas» en el tablero; ambas personas necesitaron ayuda en T3 y no llegaron a la explicación de IA en T4. | Inicio/Proyectos y tablero de hallazgos | **2 / 17** | Añadir una guía breve del recorrido y ayudas de una línea en el tablero, en especial junto a «Reglas evaluadas» y la acción para abrir un hallazgo. | **Alta:** aunque son dos personas, la dificultad detuvo tareas posteriores. |
| **M-03** | `flores-01`, `valois/usuario-02` y `santiago-01` necesitaron ayuda en T5; `gonzalez-01` y `gonzalez-02` no vieron con claridad por qué convenía una alternativa; `ortiz-01` dudó si las recomendaciones se aplicaban solas; `santiago-illoldi-02` cuestionó las «3 checks»; las dos personas de `mendoza-01` y la de `mendoza-02` pidieron distinguir mejor la propuesta del hallazgo o el cambio de código. | Detalle del hallazgo y alternativas | **10 / 17** | Dar mayor visibilidad a «Proponer alternativas» y etiquetar propuesta, justificación y estado de validación; explicar que no se aplica automáticamente. | **Alta:** T5 fue autónoma en 12/15 intentos comparables y el significado de la propuesta afectó la confianza. |
| **M-04** | `gonzalez-01`, `gonzalez-02`, `santiago-02`, las dos personas de `mendoza-01` y la de `mendoza-02` no vieron claramente el avance durante el análisis; `valois/usuario-01` pidió pasos más visibles entre carga, contexto y análisis. | Proyecto y estado de análisis | **7 / 17** | Indicar etapa actual y, cuando exista el dato, archivos procesados; si no se puede medir porcentaje, comunicar que el análisis continúa. | **Media:** no impidió terminar T3, pero produjo incertidumbre durante la espera. |
| **M-05** | `gonzalez-01`, `gonzalez-02`, las dos personas de `mendoza-01` y la de `mendoza-02` encontraron los tipos del contexto poco claros; `santiago-illoldi-02` vio reglas que parecían duplicadas. | Lista de elementos del contexto procesado | **6 / 17** | Explicar cada tipo con un ejemplo y facilitar revisión, unión o descarte de elementos antes de usarlos en el análisis. | **Media:** completaron T2, pero dudaron del significado o utilidad del resultado. |
| **M-06** | `flores-01` encontró un límite de peticiones de GitHub y cambió a ZIP. | Carga desde GitHub | **1 / 17** | Explicar la causa y ofrecer ZIP como salida visible. | **Media:** se pudo continuar, pero la ruta elegida inicialmente falló. |
| **M-07** | `santiago-illoldi-01` describió vueltas al aceptar el uso de IA y regresar al contexto. | Aceptación de IA y procesamiento del contexto | **1 / 17** | Conservar el destino y la acción pendiente después de aceptar; mostrar que la aceptación quedó vigente. | **Media:** el recorrido exigió pasos innecesarios, aunque T2 se completó. |
| **M-08** | Las dos personas de `mendoza-01` y la de `mendoza-02` encontraron confusos códigos de regla como `S608`; `gonzalez-01` y `gonzalez-02` también señalaron referencias internas en la explicación. | Lista y detalle de hallazgos | **5 / 17** | Mostrar un nombre breve y comprensible junto al identificador técnico y explicar la regla en el contexto del archivo. | **Media:** completaron T3 y T4, pero la lectura exigió conocimiento previo del sistema. |

## 5. A10.4 · Tres prioridades para entregar y seguimiento

Los responsables son propuestas según trabajos anteriores: Diego en reglas de negocio (SP6-A21), Juan José en el tablero (SP6-A15) y Jorge en las alternativas (SP7-A16).

| Prioridad | Área y propuesta concreta | Responsable propuesto |  Revisión del 30-nov 22:00 |
|---|---|---|---|
| 1 | **M-03:** visibilidad y significado de alternativas | Jorge Mendoza; confirmar con Plataforma | Pendiente: anotar cambio, evidencia o trabajo futuro |
| 2 | **M-01:** estado guardado y orden visible para procesar contexto | Diego González; confirmar con Plataforma | Pendiente: anotar cambio, evidencia o trabajo futuro |
| 3 | **M-02:** orientación inicial y ayuda en «Reglas evaluadas» | Juan José Valois para tablero; confirmar con Plataforma el inicio |  Pendiente: anotar cambio, evidencia o trabajo futuro |

## 6. Datos que faltan para el cierre definitivo


1. Incorporar las sesiones de Martínez, Toribio y Vera si están registradas en otra fuente. Las hojas revisadas siguen vacías.
2. M-01, M-02 y M-03, después de la revisión del lunes 30 de noviembre a las 22:00, indicar qué se corrigió con evidencia y qué queda como trabajo futuro. Un resultado «después» requiere una nueva prueba.
