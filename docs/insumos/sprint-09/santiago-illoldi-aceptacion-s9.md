# SP9-A26 · Escenarios de aceptación del tablero completo (RF-25) y de la exportación (RF-26)

- **Actividad:** SP9-A26 · Escenarios de aceptación del tablero completo y de la exportación (carga S, 1 punto)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 19 de noviembre de 2026 · entrega: sábado 21-nov 20:00
- **Archivo:** `docs/insumos/sprint-09/santiago-illoldi-aceptacion-s9.md`
- **Fuente de los criterios:** RF-25 y RF-26 según la guía del Sprint 9: SP9-A01 (Jorge, tablero) y SP9-A02 (Jessica, exportar), y `Sentinels_Sprint-02_Documento-BORRADOR.pdf` (tabla de requerimientos: «Tablero con filtros, búsqueda y orden» = RF-25; «Exportar el reporte en PDF y JSON» = RF-26). Se escribe con el texto de los requerimientos, no con la pantalla terminada.
- **Lo usa:** la ejecución del Sprint 10 (24-nov al 1-dic), en la web desplegada, cuando Jorge y Jessica hayan integrado A01 y A02.

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A26.1 | 3 o más escenarios de RF-25 (filtros, búsqueda, conteo = lista) con el criterio citado, los datos de prueba y el resultado esperado escrito | ✓ | Sección 3, AC-S9-01 a AC-S9-04 |
| A26.2 | 3 o más escenarios de RF-26 (PDF con los mismos hallazgos que la pantalla, JSON que cumple el esquema, proyecto ajeno) con lo mismo | ✓ | Sección 4, AC-S9-05 a AC-S9-09 |

**No incluye:** ejecutar los escenarios (Sprint 10); la prueba con vitest ni el código de Jorge y Jessica; explicaciones de IA dentro del reporte; exportar varios análisis a la vez.

**Criterios citados.**

- RF-25: «el usuario filtra, busca y ordena, y los conteos siempre dicen lo mismo que la lista que ve». Criterio de aceptación: **los conteos coinciden con la lista mostrada**. Detalles de SP9-A01: filtros de eje, severidad, archivo y regla que se combinan y quedan en la dirección (`?eje=seguridad&severidad=alta`); búsqueda por texto en mensaje o archivo; orden por severidad, archivo o línea; estado vacío con «Quitar filtros».
- RF-26: «el usuario puede exportar el reporte en PDF y JSON». Criterio de aceptación: **el PDF contiene los mismos hallazgos que la pantalla y el JSON cumple un esquema publicado** (`api/app/reporte.schema.json`). Detalles de SP9-A02: ruta `GET /proyectos/{id}/analisis/{aid}/reporte`; botón «Exportar JSON» que descarga `sentinels-<proyecto>-<fecha>.json`; vista `/proyectos/[id]/reporte` con «Exportar PDF» (impresión del navegador, sin barra ni botones); otra cuenta recibe 404; exportar no gasta cuota.

**Por qué los esperados son relaciones y no una lista fija.** Los hallazgos exactos dependen de lo que el motor detecte el día de la ejecución. Por eso cada escenario fija el esperado como un número calculado de una **tabla de referencia** (sección 1) y de una fórmula escrita aquí, antes de ver la pantalla. Ejemplo de la guía para ver el cálculo: con 12 hallazgos (5 de seguridad), «Seguridad» + «alta» deja 2; la tira dice Seguridad 2 y alta 2 y la lista tiene 2 filas.

---

## 1 · Datos de prueba comunes

El proyecto de prueba es `Aceptación S9 · Tablero`, con el mismo zip para todos los escenarios. Condiciones que debe cumplir (si no, se elige otro zip y se anota):

- Al menos **12 hallazgos** en el tablero sin filtros.
- Al menos **3 ejes** distintos (por ejemplo Seguridad, Buenas prácticas y Optimización) y al menos 2 severidades distintas.
- Al menos **2 archivos con 2 hallazgos o más** cada uno.
- Al menos un hallazgo con la palabra «contraseña» o «SQL» en el mensaje, para la búsqueda de AC-S9-04.

**Tabla de referencia.** Se llena **antes** de correr cualquier escenario, copiando renglón por renglón la lista sin filtros del tablero (con captura). Todos los esperados salen de aquí y no se corrigen después.

| # | Archivo | Línea | Regla | Eje | Severidad | Mensaje (resumido) |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| … | | | | | | |

Valores que se derivan de la tabla, y se anotan una vez:

| Dato | Cómo se calcula | Valor |
|---|---|---|
| T | Total de hallazgos sin filtros | |
| N1 | Hallazgos con eje = Seguridad **y** severidad = alta | |
| N2 | Hallazgos con eje = el segundo eje con más hallazgos | |
| N3 | Hallazgos con severidad = media | |
| N4 | Hallazgos del archivo con más hallazgos **y** de su regla más frecuente | |
| N5 | Hallazgos cuyo mensaje o archivo contiene «contraseña» (sin importar mayúsculas) | |

## 2 · Condiciones comunes para la ejecución

| Elemento | Valor |
|---|---|
| Web desplegada | https://sentinels-web-phi.vercel.app (despliegue de Jorge y Jessica del Sprint 9) |
| API | https://sentinels-gaa7.onrender.com (`/health` debe responder antes de empezar) |
| Computadora | Distinta de la de quien programó A01 y A02 |
| Cuentas | Cuenta **A** (dueña del proyecto) y cuenta **B** (sin relación con A); ningún correo visible en capturas |
| Cuota | Se anota la cuota antes y después de AC-S9-08 |
| Captura | Una por escenario, con la barra de direcciones visible, sin editar, tomada **antes** de escribir el resultado: `AC-S9-xx.jpeg` en `capturas-aceptacion-s9/` |
| Resultado | Solo **Pasa**, **Falla** o **No se pudo** (con el motivo); nunca «pasa a medias» |

---

## 3 · RF-25 · Tablero completo

### AC-S9-01 · Dos filtros combinados

| Campo | Contenido |
|---|---|
| Id | AC-S9-01 |
| RF/RN | RF-25 |
| Criterio citado | RF-25: los filtros se combinan y los conteos coinciden con la lista mostrada. SP9-A01.1: «los filtros se combinan, quedan en la dirección de la página». |
| Datos de prueba | Proyecto `Aceptación S9 · Tablero`, cuenta A, tabla de referencia de la sección 1 (valores T y N1). |
| Pasos | 1. Abrir el tablero del proyecto y anotar el total (T).<br>2. Elegir el filtro de eje «Seguridad».<br>3. Sin quitarlo, elegir el filtro de severidad «alta».<br>4. Leer la dirección de la barra, el número de la tira y contar las filas de la lista. |
| Resultado esperado | La dirección contiene `eje=seguridad` y `severidad=alta`. La tira de conteo dice Seguridad = **N1** y alta = **N1**. La lista tiene exactamente **N1** filas y cada una es de eje Seguridad y severidad alta. Si N1 = 0 se cambia a otra pareja con al menos 1 hallazgo y se anota. |
| Resultado | Sin ejecutar (Sprint 10) |

### AC-S9-02 · Búsqueda sin resultados

| Campo | Contenido |
|---|---|
| Id | AC-S9-02 |
| RF/RN | RF-25 |
| Criterio citado | SP9-A01.3: «con cero resultados, estado vacío con "Quitar filtros"». RF-25: los conteos coinciden con la lista. |
| Datos de prueba | Texto de búsqueda `zzz-no-existe-9731` (no puede existir en ningún mensaje ni archivo). Filtro previo: eje «Seguridad». |
| Pasos | 1. Con el filtro de eje «Seguridad» puesto, escribir el texto de búsqueda.<br>2. Leer la lista, la tira de conteo y el mensaje.<br>3. Pulsar «Quitar filtros».<br>4. Anotar el total y la dirección. |
| Resultado esperado | Paso 2: la lista tiene **0** filas, la tira dice **0** en todos los ejes y severidades, y aparece un estado vacío con el botón «Quitar filtros» (no una lista en blanco ni un error). Paso 4: tras «Quitar filtros» el total vuelve a **T**, la búsqueda y el filtro de la dirección desaparecen y la lista tiene **T** filas. |
| Resultado | Sin ejecutar (Sprint 10) |

### AC-S9-03 · Conteo = lista en varias combinaciones

| Campo | Contenido |
|---|---|
| Id | AC-S9-03 |
| RF/RN | RF-25 |
| Criterio citado | RF-25: «los conteos siempre dicen lo mismo que la lista que ve». SP9-A01.3: «La tira de conteo cambia con los filtros y siempre coincide con la lista mostrada». |
| Datos de prueba | Tabla de referencia (valores N2, N3 y N4). Tres combinaciones: (a) solo el segundo eje con más hallazgos; (b) solo severidad «media»; (c) archivo con más hallazgos + su regla más frecuente. |
| Pasos | 1. Aplicar la combinación (a); anotar el número de la tira y contar las filas.<br>2. Quitar filtros y aplicar (b); anotar y contar.<br>3. Quitar filtros y aplicar (c); anotar y contar. |
| Resultado esperado | (a) tira = filas = **N2**. (b) tira = filas = **N3**. (c) tira = filas = **N4**. En ninguna combinación la tira muestra el número del análisis sin filtros (el resumen de la API, que no sabe de filtros). Cualquier diferencia entre tira y filas, aunque sea de 1, es **Falla**. |
| Resultado | Sin ejecutar (Sprint 10) |

### AC-S9-04 · Búsqueda, orden y recarga

| Campo | Contenido |
|---|---|
| Id | AC-S9-04 |
| RF/RN | RF-25 |
| Criterio citado | SP9-A01.1 y A01.2: «los filtros quedan en la dirección de la página (al recargar siguen)»; «búsqueda por texto (mensaje o archivo) y orden por severidad, archivo o línea». |
| Datos de prueba | Texto de búsqueda `contraseña`; filtro de severidad «alta»; valor N5 de la tabla de referencia. |
| Pasos | 1. Escribir `contraseña` en la búsqueda y leer el número de filas.<br>2. Elegir el orden «por línea» y anotar la línea de la primera y de la última fila de un mismo archivo.<br>3. Poner además el filtro de severidad «alta» y recargar la página (F5).<br>4. Copiar la dirección, abrirla en una pestaña nueva y comparar. |
| Resultado esperado | Paso 1: **N5** filas (la búsqueda no distingue mayúsculas) y la tira coincide. Paso 2: las líneas de un mismo archivo van de menor a mayor. Paso 3: tras recargar siguen puestos el texto `contraseña`, el filtro «alta» y el orden, con el mismo número de filas. Paso 4: la pestaña nueva muestra lo mismo. |
| Resultado | Sin ejecutar (Sprint 10) |

---

## 4 · RF-26 · Exportación

### AC-S9-05 · JSON que cumple el esquema

| Campo | Contenido |
|---|---|
| Id | AC-S9-05 |
| RF/RN | RF-26 |
| Criterio citado | RF-26: «el JSON cumple un esquema publicado». SP9-A02.1 y A02.2: la ruta devuelve proyecto (id, nombre), análisis (id, fecha, versión del motor, reglas evaluadas), conteos y hallazgos conforme a `api/app/reporte.schema.json`; «Exportar JSON» descarga `sentinels-<proyecto>-<fecha>.json`. |
| Datos de prueba | Proyecto `Aceptación S9 · Tablero`, último análisis, cuenta A; T de la tabla de referencia; el archivo `api/app/reporte.schema.json` del repositorio. |
| Pasos | 1. En el tablero, sin filtros, pulsar «Exportar JSON».<br>2. Anotar el nombre del archivo descargado.<br>3. Abrir el archivo y contar los elementos de la lista `hallazgos`.<br>4. Validar el archivo contra `api/app/reporte.schema.json` con una herramienta de esquemas JSON (por ejemplo, `python -m jsonschema -i archivo.json api/app/reporte.schema.json`) y anotar los errores. |
| Resultado esperado | Paso 2: el nombre tiene la forma `sentinels-<proyecto>-<fecha>.json`. Paso 3: la lista `hallazgos` tiene **T** elementos. Además el archivo trae el nombre del proyecto, la fecha, la versión del motor, las reglas evaluadas y los conteos. Paso 4: **0 errores** de validación. |
| Resultado | Sin ejecutar (Sprint 10) |

### AC-S9-06 · PDF con los mismos hallazgos que la pantalla

| Campo | Contenido |
|---|---|
| Id | AC-S9-06 |
| RF/RN | RF-26 |
| Criterio citado | RF-26: «el PDF contiene los mismos hallazgos que la pantalla». SP9-A02.3: «"Exportar PDF" abre una vista para imprimir (`/proyectos/[id]/reporte`) con los mismos hallazgos que la pantalla, sin barra ni botones al imprimir». |
| Datos de prueba | El mismo análisis de AC-S9-05; el JSON descargado allí; T. |
| Pasos | 1. En el tablero (sin filtros) anotar el total y la regla, archivo y línea del primer y del último hallazgo de la lista.<br>2. Pulsar «Exportar PDF» y abrir la vista previa de impresión.<br>3. Elegir «Guardar como PDF» y abrir el PDF generado.<br>4. Contar las filas de hallazgos del PDF y comparar el primero y el último con el paso 1. |
| Resultado esperado | El PDF tiene **T** filas, el mismo número que la pantalla y que la lista `hallazgos` del JSON de AC-S9-05. El primero y el último (regla, archivo y línea) son los del paso 1. El PDF **no** muestra la barra de navegación ni botones («Exportar», filtros). |
| Resultado | Sin ejecutar (Sprint 10) |

### AC-S9-07 · Reporte de un proyecto ajeno

| Campo | Contenido |
|---|---|
| Id | AC-S9-07 |
| RF/RN | RF-26 (RN de aislamiento entre cuentas) |
| Criterio citado | SP9-A02.1: «otra cuenta recibe 404 (prueba con dos cuentas)». |
| Datos de prueba | Ids del proyecto y del análisis de la cuenta A (de la dirección del tablero); sesión iniciada con la cuenta B. |
| Pasos | 1. Con la cuenta A, anotar `{id}` del proyecto y `{aid}` del análisis.<br>2. Cerrar sesión e iniciar con la cuenta B.<br>3. Abrir en el navegador `/proyectos/{id}/reporte` de A.<br>4. Pedir `GET /proyectos/{id}/analisis/{aid}/reporte` de A con la sesión de B (en las herramientas del navegador o con `curl` y el token de B). |
| Resultado esperado | Paso 3: la página **no muestra ningún hallazgo ni el nombre del proyecto de A**; muestra «no encontrado» o vuelve a la lista. Paso 4: respuesta **404** (no 200 ni 403) y el cuerpo no trae datos de A. |
| Resultado | Sin ejecutar (Sprint 10) |

### AC-S9-08 · Exportar no gasta cuota

| Campo | Contenido |
|---|---|
| Id | AC-S9-08 |
| RF/RN | RF-26 (RN-04, cuota) |
| Criterio citado | SP9-A02, «Antes de entregar»: «Exportar no llama al modelo (no gasta cuota)». |
| Datos de prueba | Cuenta A con la cuota visible; el mismo análisis. |
| Pasos | 1. Anotar la cuota de consultas de IA de la cuenta A.<br>2. Pulsar «Exportar JSON» y «Exportar PDF» (hasta la vista de impresión), una vez cada uno.<br>3. Volver a leer la cuota. |
| Resultado esperado | La cuota después es **igual** a la de antes (misma cifra de consultas usadas). Ninguna de las dos exportaciones aparece como consulta de IA. |
| Resultado | Sin ejecutar (Sprint 10) |

### AC-S9-09 · Análisis de otro proyecto

| Campo | Contenido |
|---|---|
| Id | AC-S9-09 |
| RF/RN | RF-26 |
| Criterio citado | SP9-A02.1, pruebas de la ruta: «un `aid` de otro proyecto → 404». |
| Datos de prueba | Dos proyectos de la **misma** cuenta A: `Aceptación S9 · Tablero` (id P1, análisis A1) y otro proyecto analizado (id P2, análisis A2). |
| Pasos | 1. Anotar P1, A1, P2 y A2 de las direcciones del tablero.<br>2. Con la cuenta A, pedir `GET /proyectos/P1/analisis/A2/reporte` (proyecto de uno, análisis del otro).<br>3. Pedir `GET /proyectos/P1/analisis/A1/reporte` como control. |
| Resultado esperado | Paso 2: **404** y sin hallazgos de P2 en el cuerpo. Paso 3: **200** con **T** hallazgos. |
| Resultado | Sin ejecutar (Sprint 10) |

---

## 5 · Hoja de resultados (se llena en el Sprint 10)

| Id | RF | Qué comprueba | Hora | Resultado | Observación | Responsable de corregir |
|---|---|---|---|---|---|---|
| AC-S9-01 | RF-25 | Dos filtros combinados | | | | Jorge (A01) |
| AC-S9-02 | RF-25 | Búsqueda sin resultados y «Quitar filtros» | | | | Jorge (A01) |
| AC-S9-03 | RF-25 | Conteo = lista en tres combinaciones | | | | Jorge (A01) |
| AC-S9-04 | RF-25 | Búsqueda, orden y recarga | | | | Jorge (A01) |
| AC-S9-05 | RF-26 | JSON conforme al esquema | | | | Jessica (A02) |
| AC-S9-06 | RF-26 | PDF con los mismos hallazgos | | | | Jessica (A02) |
| AC-S9-07 | RF-26 | Proyecto ajeno → 404 | | | | Jessica (A02) |
| AC-S9-08 | RF-26 | Exportar no gasta cuota | | | | Jessica (A02) |
| AC-S9-09 | RF-26 | Análisis de otro proyecto → 404 | | | | Jessica (A02) |

Total: 4 escenarios de RF-25 y 5 de RF-26.

## Qué hice, con mis palabras

Para esta actividad, escribí 9, con el criterio de los requerimientos citado en cada uno, antes de ver la pantalla terminada. Los 4 del tablero (AC-S9-01 a 04) cubren filtros combinados, búsqueda sin resultados, que el conteo coincida con la lista y que los filtros se conserven al recargar. Los 5 de la exportación (AC-S9-05 a 09) cubren el JSON contra el esquema, el PDF con los mismos hallazgos que la pantalla, el reporte de un proyecto ajeno (404), que exportar no gaste cuota y el análisis de otro proyecto, como los hallazgos reales dependen del motor, el resultado esperado se calcula de una tabla de referencia que se llena antes de correr.
