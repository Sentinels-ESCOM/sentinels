# SP10-A23 · Fichas de los casos de uso al día con la versión final

- **Actividad:** SP10-A23 · Fichas de los casos de uso al día con la versión final (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Archivo:** `docs/insumos/sprint-10/santiago-illoldi-fichas-s10.md`
- **Entrega:** sábado 28-nov 20:00 (vencida); se entrega antes del martes 1-dic 14:00
- **Fuente:** `ortiz-casos-uso-s8.md` (fichas v2 del Sprint 8), la tabla de la sección 1 de `santiago-illoldi-plan-funcionalidad-s9.md` y las hojas de funcionalidad del Sprint 10 (`docs/insumos/sprint-10/pruebas/<apellido>-funcionalidad.md`), que registran lo que hizo la **versión candidata** desplegada el jueves 26-nov a las 22:00.
- **Versión probada:** pie de la web: 0.1.0 · fecha y hora en que revisé las pantallas marcadas «☐ Verifiqué»: 30 de noviembre de 2026 a 10:00 · computadora: Francisco HP Victus

> **De dónde sale cada cambio.** Lo que dice la columna «Ahora» no lo inventé: es lo que escribió quien corrió esa trayectoria (se cita su apellido y el id, por ejemplo «Ortiz T01.4»). Lo que ninguna hoja cubre queda marcado **☐ Verifiqué** y se llena abriendo la pantalla desplegada (Vercel, nunca localhost). Esta actividad **no cambia el sistema**: si la pantalla falló, la ficha no se toca y se espera lo que decida Luis Fernando.

## Estado de las subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A23.1 | Los tres archivos del Sprint 9 movidos de la raíz a `docs/insumos/sprint-09/` con `git mv` | Hecho | Commit `f4a28c0` (rama `docs/fichas-s10`) |
| A23.2 | Cada ficha que A32.1 marcó «cambió» corregida con lo que hace la versión candidata, y lo que pasa con CU-11 dicho | En curso: correcciones escritas (sección 2); faltan las casillas «☐ Verifiqué» y la respuesta de Luis sobre CU-11 | Secciones 2 y 2.3 |
| A23.3 | CU-07 y CU-08 escritas contra lo desplegado, y CU-10 marcado fuera de alcance con su motivo | En curso: escritas (secciones 3, 4 y 5); falta la ruta de la ficha original de CU-10 | Secciones 3, 4 y 5 |

**No incluye:** cambiar el sistema para que coincida con una ficha.

## 1 · Los tres archivos del Sprint 9 (A23.1)

Ya están movidos con `git mv` en el commit `f4a28c0` de la rama `docs/fichas-s10` (revisado en GitHub web). Nada más que hacer aquí.

## 2 · Fichas marcadas «cambió» (A23.2)

### 2.1 · Resumen: qué pasó con cada caso de uso

«Coincide» = lo probado salió igual que la ficha v2. «Cambió» = la pantalla hace lo mismo con otro texto, otra ruta u otra forma; la ficha se corrige abajo. «Falla» no se corrige en la ficha: es del sistema.

| Id | Caso de uso | Contra lo desplegado | Fuente (hoja · trayectorias) | Ficha corregida |
|---|---|---|---|---|
| CU-01 | Registrarse, iniciar sesión y recuperar contraseña | **Cambió** (destino tras entrar y dos mensajes). Recuperar contraseña, enlaces usados/inválidos y aislamiento **coinciden** | Ortiz · T01.1 a T01.8 | ☑ en 2.2 |
| CU-02 | Gestionar proyectos | **Cambió** (cinco mensajes). Crear, cancelar y borrar con confirmación **coinciden** | Mendoza · T02.1 a T02.8 | ☑ en 2.2 |
| CU-03 | Cargar código | **Sin evidencia**: nadie corrió T03.1 a T03.13 («Nadie las corrió»). La ficha v2 no se toca | — | ☐ Verifiqué (ver 2.4) |
| CU-04 | Adjuntar contexto | **Cambió** solo en el mensaje sin servicio. Guardar, subir archivo, editar, sin contexto y 20 000 caracteres **coinciden**. T04.6 (caracteres no permitidos) es **Falla** del sistema | Olivares · T04.1 a T04.8 | ☑ en 2.2 |
| CU-05 | Lanzar un análisis | **Cambió**: no existe cuota de análisis, texto de «sin archivos» y sin botón para subir código. T05.3 (aviso «sin contexto») es **Falla** del sistema | González · T05.1 a T05.7 | ☑ en 2.2 |
| CU-06 | Consultar el tablero y el detalle | **Cambió** (sin hallazgos, reporte no disponible, detalle no disponible). T06.8, T06.10 y T06.11 son **Falla** del motor | Valois · T06.1 a T06.11 | ☑ en 2.2 |
| CU-07 | Exportar el reporte | **Cambió** (dos botones). Ficha nueva en la sección 3 | Martínez · T07.1 a T07.6 | ☑ sección 3 |
| CU-08 | Comparar dos análisis | **Coincide** (las 4 trayectorias pasan); se escribe contra lo desplegado en la sección 4 | Mauricio · T08.1 a T08.4 | ☑ sección 4 |
| CU-09 | Administrar cuotas, reglas y proveedor | **Cambió** (T09.2, T09.4, T09.5, T09.7 y la cuota única). T09.1 y T09.3 son **Falla** | Santiago Illoldi · T09.1 a T09.9 | ☑ en 2.2 |
| CU-10 | Administrar cuentas | **Fuera de alcance de v1.0** | Martínez · T10.1 a T10.3 | ☑ sección 5 |
| CU-11 | (no está en el documento del Sprint 8) | Pendiente de Luis | — | ☐ ver 2.3 |
| CU-12 | Procesar el contexto con IA | **Cambió** (tipo de elemento fijo, mensaje «sin contexto», mensaje «sin aceptación»). Procesar, sin elementos inventados y límite de consultas **coinciden** | Flores · T12.1 a T12.6 | ☑ en 2.2 |
| CU-13 | Explicar un hallazgo | **Sin evidencia** de la hoja de CU-13 (nadie la corrió). Mensaje de límite: ver 2.4 | — | ☐ Verifiqué (ver 2.4) |
| CU-14 | Proponer alternativas | **Coincide** (espera «hasta un minuto», 2 alternativas «sin validar», «no medido»). El 503 con «Reintentar» no se puede provocar desde la web | Mauricio · T14.1 a T14.7 | ☑ sin cambios |
| CU-15 | Generar pruebas | **Cambió**: no hay opción para generar pruebas | González · T15.1, T15.2 | ☑ en 2.2 (Luis decide) |
| CU-16 | Validar una alternativa | **Sin evidencia** de la hoja de CU-16 (nadie la corrió). Lo que sí se vio en CU-14 (T14.4): «no se pudo validar en entorno aislado» | — | ☐ Verifiqué (ver 2.4) |
| CU-17 | Resumir y priorizar el diagnóstico | **Coincide** (espera con «Puede tardar hasta un minuto», tarjeta con modelo, versión, tokens y hallazgos, aviso sin aceptación) | Flores · T17.1 a T17.4 | ☑ sin cambios (nota en 2.2) |

### 2.2 · Lo que cambió, ficha por ficha

Cada tabla dice qué decía la ficha v2, qué hace hoy la pantalla y de qué trayectoria sale. Se corrige solo lo que quedó **Cambió la ficha**.

#### CU-01 · Registrarse, iniciar sesión y recuperar contraseña

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Fuente |
|---|---|---|---|
| Registro y confirmación (paso final) | Después de confirmar el correo se llega a `/proyectos` | Se llega a **`/inicio`** (panel con proyectos recientes y la cuenta activa) | Ortiz T01.1 |
| Alterna [A2] Iniciar sesión | Entra a `/proyectos` | Entra a **`/inicio`** | Ortiz T01.2 |
| Excepción [E1] Credenciales incorrectas | «Correo o contraseña incorrectos, intenta de nuevo.» | «El correo o la contraseña no son correctos» (no entra) | Ortiz T01.4 |
| Excepción [E2] Contraseña débil | «La contraseña no cumple los requisitos mínimos de seguridad.» | «La contraseña es muy débil. Elige una más larga y con letras y números» (la cuenta no se crea) | Ortiz T01.5 |

Sin cambios (coinciden con la ficha): recuperar contraseña (T01.3), enlace de recuperación ya usado (T01.6), enlace de confirmación inválido (T01.7: redirige a `/entrar`) y aislamiento entre cuentas (T01.8: «Este proyecto no existe o no es tuyo»).

#### CU-02 · Gestionar proyectos

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Fuente |
|---|---|---|---|
| Excepción [E1] Nombre vacío | «El nombre del proyecto es obligatorio» | El navegador marca el campo con «Completa este campo» y no envía nada | Mendoza T02.4 |
| Excepción [E2] Sesión expirada | Redirige a `/entrar` con «Tu sesión ha expirado; por favor inicia sesión nuevamente» | Dice «Se requiere una sesión para llamar a la API.» (si redirige a `/entrar` no se verificó) | Mendoza T02.5 · ☐ Verifiqué |
| Excepción [E3] Proyecto no encontrado | «No encontramos ese proyecto» | «No se encontró el proyecto o no tienes permiso para borrarlo.» | Mendoza T02.6 |
| Excepción [E4] Sin servicio | «El servicio no respondió; por favor intenta más tarde» | «No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.» | Mendoza T02.7 |
| Criterio de RF-29 · Otra cuenta no puede borrar | 404 con «No encontramos ese proyecto» | 404 con «Este proyecto no existe o no es tuyo»; el proyecto de A sigue existiendo | Mendoza T02.8 |

Sin cambios: crear (T02.1), cancelar sin `POST /proyectos` (T02.2) y borrar con confirmación con `DELETE /proyectos/{id}` (T02.3).

#### CU-04 · Adjuntar contexto

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Fuente |
|---|---|---|---|
| Excepción [E5] Sin servicio | «El servicio externo no respondió; lo demás sigue funcionando.» | «⚠ No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.» | Olivares T04.8 |

Mensajes que sí coinciden: «✓ Contexto guardado» (T04.1 a T04.3) y «⚠ El contexto supera los 20 000 caracteres.» (T04.5). Un proyecto sin contexto funciona igual (T04.4).
**No se corrige** (es del sistema): E2 «caracteres no permitidos». Con `<script>alert(1)</script>` el contexto se guardó sin rechazo (Olivares T04.6, Falla; la repite el lunes 30-nov). T04.7 (proyecto ajeno) quedó «No se pudo» por un enlace de confirmación vencido.

#### CU-05 · Lanzar un análisis

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Fuente |
|---|---|---|---|
| Nombre del botón y progreso | «Iniciar Análisis»; se ve el progreso en la misma pantalla | Botón **«Analizar código»**; etapas «Subiendo», «Revisando el archivo», «Analizando N archivos», «Listo»; al terminar abre el Tablero de hallazgos | González T05.1 |
| Postcondición · cuota de análisis | La cuota diaria de análisis baja en una unidad | **No existe cuota de análisis.** Analizar no gasta nada; la única cuota es la de consultas de IA («Consultas de IA hoy: 19 de 20» antes y después) | González T05.2 |
| Excepción [E1] Cuota agotada | «Llegaste a tu cuota diaria de análisis. Podrás lanzar otro mañana.» | **Ya no existe**: no hay cuota de análisis, así que no se puede agotar | González T05.5 |
| Alterna [A2] Servidor despertando | «Comprobando el proyecto» | Además dice «El servidor estaba en reposo y está despertando. Puede tardar hasta un minuto; no cierres la página.» y debajo «Comprobando el proyecto…» | González T05.4 |
| Excepción [E2] Sin archivos analizables | «Este proyecto no tiene archivos Python que analizar. Sube código antes de lanzar un análisis.» | «Lo que enviaste no se puede analizar: El proyecto no tiene archivos de Python para analizar.» y debajo «Este proyecto todavía no se ha analizado. Sube el código en la página del proyecto y presiona «Analizar código»». **No hay botón ni enlace para subir código desde esa pantalla** | González T05.6 |
| Excepción [E3] Error de conexión | Informa que no fue posible completar la solicitud | «No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.» con el botón «Reintentar»; el proyecto y su análisis anterior siguen | González T05.7 |

**No se corrige** (es del sistema): alterna [A1] «sin contexto». La ficha dice que el reporte avisa «Este proyecto no tiene contexto; el análisis se hizo solo con el código»; ese texto no aparece en ninguna parte del tablero (González T05.3, Falla).

#### CU-06 · Consultar el tablero y el detalle de un hallazgo

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Fuente |
|---|---|---|---|
| Alterna [A] Sin hallazgos | «Este análisis no tiene hallazgos registrados.» | La lista dice «Ningún hallazgo coincide con los filtros y la búsqueda.» con el botón «Quitar filtros» | Valois T06.3 |
| Excepción [E1] Reporte no disponible | «No se pudo cargar el reporte de este proyecto. Intenta consultarlo de nuevo.» | «No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.» con «Reintentar» | Valois T06.4 |
| Excepción [E2] Detalle no disponible | «No se pudo cargar el detalle de este hallazgo. Intenta seleccionarlo de nuevo.» | **No aparece**: el detalle viene junto con la lista y no se vuelve a pedir a la API; los hallazgos se abren aunque la API esté bloqueada | Valois T06.5 |
| Detalle (paso 5) | Explicación, diff y validación en el detalle | El detalle muestra severidad, regla, RF, instrumento, versión del motor, estado y mensaje, y los botones «Proponer alternativas» y «Explicar con IA»; la explicación y el diff se piden con esos botones | Valois T06.2 |
| Filtros | (nuevos de SP9-A01) | Filtros por severidad y eje, búsqueda, y «Quitar filtros» | Valois T06.1, T06.3 |

**No se corrige** (es del motor): T06.8 (`eval("2 + 3")` de `fijo()` sin hallazgo), T06.10 (`PyYAML==5.3` sin CVE) y T06.11 (22 falsos positivos de código muerto sobre pruebas pytest). Van a Mauricio.

#### CU-09 · Administrar cuotas, reglas y proveedor (borrador desde las capturas de T09.1 a T09.9, 27-nov)

T09.1 y T09.3 quedaron **Falla**: la ficha no se toca y se espera a lo que decida Luis Fernando (arreglar el sistema o sacarlo de v1.0).

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Fuente |
|---|---|---|---|
| Cuotas (paso 2, RF-28, RN-04) | Cuota de consultas y de análisis por día **por usuario** | Hay **una sola** cuota, «Consultas por día» (entero de 0 a 1000), y la pantalla dice «Aplica a todas las cuentas». No hay cuota de análisis por día ni cuota por cuenta | T09.7, nota de cuotas |
| Flujo alterno [A] Cancelar | El administrador selecciona «Cancelar» (paso 3) | No hay «Cancelar» en el formulario. Al pulsar «Guardar cambios» sale «¿Guardar la configuración?», con el cambio (por ejemplo 20 → 21), «Cancelar» y «Sí, guardar». Con «Cancelar» el valor queda como estaba | T09.2 |
| Flujo alterno [C] y paso 6 | Muestra cuántas aceptaciones dejan de valer y pide confirmar | El diálogo «¿Guardar la configuración?» aparece con cualquier cambio. Con otro proveedor dice «Cada persona tendrá que aceptar otra vez…», sin decir cuántas aceptaciones dejan de valer. A la persona se le pide la aceptación con la información del nuevo proveedor | T09.4 |
| Excepción [E1] | «La cuota debe ser un número entero mayor o igual a 0.» | «La cuota debe ser un número entero de 0 a 1000.» (con `-1000` y con `2.5`) | T09.5 |
| Excepción [E3] | «Llegaste al límite de consultas a la IA de hoy; el análisis estático sigue disponible. El límite se renueva a las 00:00, hora del centro de México.» | «Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.» Con el límite en 1 seguía diciendo 20 | T09.7 |

Pendiente de ver en pantalla: el mensaje del paso 8 («Configuración guardada. Se aplica a partir del siguiente análisis.»). No lo vi en la captura; no se corrige hasta verlo (☐ Verifiqué: lo reviso en la re-prueba del lunes 30-nov, T09.1).

#### CU-12 · Procesar el contexto con IA

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Fuente |
|---|---|---|---|
| Paso «Revisar y guardar» | Se puede corregir el tipo de cada elemento, eliminarlo y aceptar | **No se puede cambiar el tipo**: la etiqueta es fija; «Editar» solo cambia el texto. Eliminar y guardar sí funcionan y la lista revisada se conserva al recargar | Flores T12.2 · Luis decide si se pide la opción o se corrige la ficha |
| Alterna [A] Sin contexto | «Este proyecto no tiene contexto; no hay nada que procesar» | «Primero guarda el contexto del proyecto». Aun así deja analizar el proyecto sin contexto | Flores T12.3 |
| Excepción [E1] Sin aceptación | «Para usar la IA primero acepta el envío al proveedor. La aceptación es por proyecto…» | «Para procesar el contexto primero acepta que se envíe al proveedor del modelo.» No consulta al modelo; la pantalla explica por separado que la aceptación es por proyecto | Flores T12.5 |

Sin cambios: procesar con IA (T12.1: 19 de 19 bien, 10 de 10 esperados), ningún elemento sin respaldo (T12.4) y consultas agotadas (T12.6, probado en las 4 acciones de IA).

#### CU-15 · Generar pruebas

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Fuente |
|---|---|---|---|
| Paso principal | Una opción genera pruebas pytest marcadas [IA] y las ejecuta sobre el original | **No hay opción ni resultado para generar pruebas.** Las únicas acciones de IA en el detalle son «Proponer alternativas» y «Explicar con IA» (igual que lo observado en el Sprint 8) | González T15.1 |

La ficha se deja escrita con lo que hace la pantalla hoy. Si Luis decide pedir la opción en vez de corregir la ficha, esta fila se revierte. T15.2 (sin aceptación) quedó «No se pudo» porque depende de que exista la opción.

#### CU-14 y CU-17 (sin cambios)

CU-14: espera «Proponiendo y probando alternativas… puede tardar hasta un minuto»; 2 diffs con explicación [IA], ambos «sin validar»; «no se pudo validar en entorno aislado» sin etiquetas falsas; «no medido» (Mauricio T14.1 a T14.7). CU-17: espera «Puede tardar hasta un minuto. Mientras tanto puedes seguir revisando lo que detectó el motor», 5 prioridades con identificadores, tarjeta con modelo, versión, tokens y hallazgos, y sin aceptación «Para usar la IA en este proyecto, primero revisa qué se envía al proveedor y acéptalo…» (Flores T17.1 a T17.4). Las fichas v2 quedan igual; solo se cambia el texto de espera de CU-17 de «Resumiendo» a «Puede tardar hasta un minuto…» si la ficha lo citaba.

### 2.3 · CU-11

CU-11 no aparece en el documento del Sprint 8 y el identificador está reservado. Lo que pasa con él: ______ (**☐ Verifiqué** con Luis Fernando: «¿CU-11 se descartó o falta? ¿Hay algo en la web que le corresponda?»). Respuesta de Luis y fecha: ______.

### 2.4 · Lo que falta ver en pantalla (☐ Verifiqué)

Nadie corrió CU-03, CU-13 ni CU-16, así que sus fichas v2 no se pueden dar por «coincide». Para cada una, abre la pantalla y anota una de estas dos cosas: «coincide con la ficha v2» o el texto que se ve.

| Caso de uso | Qué mirar | Lo que vi (fecha y hora) |
|---|---|---|
| CU-03 | Con una cuenta de prueba: cargar el zip de HOTEL (8 `.py`) y «Conectar GitHub» (¿deja elegir otra cuenta de GitHub?); texto de «URL inválida» y «repositorio inexistente» | No deja escoger otra cuenta de Github, el Acceso al repositorio únicamente permanece desactivado hasta que se borra el repositorio actual y se selecciona uno nuevo, más sin embargo una vez que guardemos y marque el texto <<Okay, Sentinels ESCOM was updated for the @paquito123santiago-prog account.>> y regresar a la web de sentinels no aparece ni conectado a Github ni el repositorio descargado. (30 de noviembre de 2026 a 11:00)|
| CU-13 | «Explicar con IA» sobre un hallazgo: texto de espera («Generando explicación») y, con el límite agotado, el mensaje (¿es el mismo «Usaste las N consultas de IA de hoy…» de CU-09?) | El texto es el mismo, <<Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.>> (30 de noviembre de 2026 a 11:03)|
| CU-16 | Una alternativa de «Proponer alternativas»: el texto que dice cuando no hay entorno aislado (la ficha espera «El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo») | El texto es el mismo, <<El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo.>> (30 de noviembre de 2026 a 11:05) |
| CU-01 | Que al iniciar sesión lleva a `/inicio` (Ortiz lo vio dos veces; basta confirmar una) | Al iniciar sesión sí me lleva a /inicio (30 de noviembre de 2026 a 11:07) |
| CU-09 paso 8 | Que al guardar con «Sí, guardar» aparece un mensaje de confirmación y su texto | Al guardar con  <<Guardar cambios>> aparece un mensaje de confirmación con su texto y los campos afectados. (30 de noviembre de 2026 a 11:10) |

## 3 · CU-07 · Exportar el reporte (RF-26) (A23.3)

Escrita contra lo desplegado: Martínez T07.1 a T07.6 (27-nov, versión candidata).

| Campo | Contenido |
|---|---|
| Actor | Usuario con sesión, dueño del proyecto |
| Precondición | El proyecto tiene un análisis terminado y el reporte está abierto en el tablero |
| Postcondición | El usuario tiene el reporte en JSON o en PDF; **no se gasta cuota** (la cuota de consultas de IA queda igual: 20 de 20 antes y después) |
| Trayectoria principal | 1. El usuario abre el reporte del análisis. 2. Pulsa **«Exportar JSON»**: se descarga `sentinels-<proyecto>-<fecha>.json` con todos los hallazgos del análisis. 3. O pulsa **«Exportar PDF»**: se abre la vista de impresión con «Imprimir / Guardar como PDF», sin barra ni botones (regla de impresión que los oculta), y guarda el PDF. |
| Alternativas | A1. El JSON cumple `api/app/reporte.schema.json` (0 errores; con un hallazgo sin regla o con una severidad inventada, el validador marca los 2 errores). A2. El PDF trae las mismas filas que la pantalla: la primera y la última coinciden con el tablero (55 filas en el análisis de HOTEL-COPIA). |
| Excepciones | E1. Otra cuenta pide el reporte de un proyecto ajeno: la página dice «Este proyecto no existe o no es tuyo», sin datos, y la API responde 404 `no_encontrado`. E2. Un análisis que no es de ese proyecto: la API responde 404 «Análisis no encontrado.» (desde su propio proyecto responde 200). |
| Reglas y requerimientos | RF-26; criterio: el PDF tiene los mismos hallazgos que la pantalla y el JSON cumple el esquema |
| Lo que dice hoy la pantalla | Dos botones, «Exportar JSON» y «Exportar PDF», **en lugar de un selector de formato** (la ficha v2 decía «elige el formato: PDF o JSON») · nombre del archivo `sentinels-<proyecto>-<fecha>.json` · mensaje de error: «Este proyecto no existe o no es tuyo» / «Análisis no encontrado.» |

## 4 · CU-08 · Comparar dos análisis (RF-27) (A23.3)

Escrita contra lo desplegado: Mauricio T08.1 a T08.4 (27-nov, versión candidata).

| Campo | Contenido |
|---|---|
| Actor | Usuario con sesión, dueño del proyecto |
| Precondición | El proyecto tiene al menos dos análisis |
| Postcondición | El usuario ve qué hallazgos se resolvieron, cuáles son nuevos y cuáles persisten |
| Trayectoria principal | 1. Abre el historial de análisis del proyecto. 2. Pulsa **«Comparar análisis»** con dos análisis del mismo proyecto. 3. Ve los hallazgos **resueltos**, **nuevos** y **persistentes**. Ejemplo comprobado: se borra la línea 3 de `cancelaciones.py` (el `import os` sin uso) y se vuelve a analizar; la comparación muestra **1 resuelto** (`cancelaciones.py:3`), **0 nuevos** y **54 persistentes**; resueltos + persistentes = 55, el total del análisis anterior. |
| Alternativas | A1. Sin cambios entre los dos análisis: todos los hallazgos aparecen como persistentes. |
| Excepciones | E1. Con un solo análisis, dice «Necesitas al menos dos análisis para comparar el historial» y no falla. E2. Con otra cuenta, la API responde 404 «No encontrado» y la web dice «Este proyecto no existe o no es tuyo»; no se ve ningún análisis del dueño. |
| Reglas y requerimientos | RF-27 |
| Lo que dice hoy la pantalla | Botón «Comparar análisis» · tres grupos: resueltos, nuevos, persistentes · mensaje con un solo análisis: «Necesitas al menos dos análisis para comparar el historial» · mensaje con otra cuenta: «Este proyecto no existe o no es tuyo» |

## 5 · CU-10 · Administrar cuentas: fuera de alcance (A23.3)

**Estado: fuera de alcance de v1.0.**

**Motivo:** la guía del Sprint 10, sección 1.2 («Lo que no entra»), deja fuera «bloquear o eliminar cuentas (RF-31)». Lo comprobado en la versión candidata (Martínez T10.1 a T10.3, 27-nov): con una cuenta administradora, `/admin` solo trae «Cuota de consultas de IA», «Reglas activas» y «Modelo de IA»; no se pueden buscar, bloquear ni eliminar cuentas; `/admin/cuentas` y `/admin/usuarios` responden 404; y una cuenta normal que abre `/admin` ve «Sin permiso · Solo una cuenta administradora puede ver y cambiar la configuración».

La ficha original se conserva en `docs/insumos/sprint-08/ortiz-casos-uso-s8.md` sin cambios y no se prueba. Las trayectorias T10.1 a T10.3 quedaron «Cambió la ficha» en la hoja de Martínez (con dueño Francisco, A23.3); aquí queda dicho por qué: no hay nada que corregir porque el caso de uso no está en la versión. **☐ Verifiqué** con Luis Fernando si T10.1 a T10.3 se excluyen del cálculo de A09: hoy cuentan como 0 % de CU-10 y no hay denominador aparte.

## Qué hice, con mis palabras

Realicé primero el mover mis tres archivos del Sprint 9 a la raiz docs/insumos/sprint-09, después realicé cada ficha de la actividad A32.1 en la que cada ficha que fue marcada como <<Cambió la ficha>> fue corregida con lo que en realidad hace la versión desplegada, esto fue tanto con mis observaciones realizadas en la actividad SP10-A34 como con las observaciones realizadas por mis compañeros en sus respectivos casos de uso, realizar las correciones de los CU-07 y CU-08 contra los desplegado y marcar el CU-10 marcado fuera de alcance con su respectivo motivo.
