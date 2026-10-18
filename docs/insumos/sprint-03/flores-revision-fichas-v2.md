# SP3-A28 — Revisión cruzada de las fichas v2

**Responsable:** Mariana Flores López  
**Fecha de revisión:** 11 de octubre de 2026  

## A28.1 — Resultado por ficha

Los nombres de archivo de la tabla son relativos a `docs/insumos/sprint-03/cu-v2/`. Las referencias de ramas y versiones están al final.

| Caso / actividad | Archivo revisado y disponibilidad | ¿Sigue la plantilla? | ¿El flujo coincide con lo programado? | ¿RF/RN correctos? | Resultado |
|---|---|---|---|---|---|
| CU-01 / SP3-A19 | `CU-01-mendoza.md`; rama `feat/plataforma/ficha-cu01` | Sí: autor, objetivo, siete campos y seis pasos fuera de la tabla. | Los pasos de autenticación coinciden con el documento de Jorge y su código. La consulta de la lista depende de integrar A16. | RF-01 y RF-30 correctos. | Sin observaciones de contenido de autenticación; dependencia de integración registrada en O01. |
| CU-02 / SP3-A20 | `CU-02-gonzalez.md`; `develop` | Parcial: contiene la información, pero sustituye la tabla por listas y mantiene cambios de v1 dentro de la ficha. | Parcial: creación y consulta tienen código; borrado, mensajes y manejo de fallos no coinciden con la pantalla consultada. | RF-02, RF-29, RN-05 y RN-07 correctos; falta evidencia para todas las postcondiciones declaradas. | Con observaciones O02.1–O02.4. |
| CU-03 / SP3-A21 | `CU-03-valois.md`; rama `feat/plataforma/carga-github` | Sí en estructura; requiere aclarar precondiciones y errores de pegado. | Parcial: backend de GitHub y validación coinciden; el manejo de errores entre API y pantalla requiere integración. | RF-03, RF-04, RF-05, RN-01 y RN-05 correctos. RF-02 es relacionado, de CU-02. | Con observaciones O03.1–O03.4. |
| CU-04 / SP3-A22 | `CU-04-toribio.md`; rama `docs/cu-04-toribio` | Parcial: incluye los siete campos y seis pasos, pero conserva disparador y secciones retiradas del formato. | Parcial: la API respalda lectura, reemplazo y validaciones; la pantalla no recupera el contexto ni su fecha y confirma guardado incluso ante fallo. | RF-06, RN-05 y RN-08 correctos; RN-07 relacionado con el borrado en cascada. | Revisada; observaciones O04.1–O04.4. |
| CU-05 / SP3-A23 | `CU-05-santiago-illoldi.md`; `develop` | Sí en estructura: siete campos y siete pasos. | No acreditado como flujo implementado: corresponde al motor y al tablero de sprints posteriores; hay mockups. | RF-07…RF-18, RN-01, RN-04, RN-08 y RNF-02 pertinentes; falta relacionar RN-09, utilizado en el paso 5. | Con observaciones O05.1–O05.3. |
| CU-06 / SP3-A24 | `CU-06-ortiz.md`; versión corregida en `feat/documentacion/ortiz-sprint3` | Sí en estructura: autor, objetivo, siete campos y seis pasos fuera de la tabla. | Coincide con el diseño del tablero; no acreditado como implementación. Los mensajes se identifican como propuestos. | RF-25, RN-02, RN-03, RN-06, RNF-03 y RNF-08 pertinentes; añadir RN-05 para acceso. | observaciones vigentes O06.1–O06.4. |
| CU-09 / SP3-A25 | `CU-09-martinez.md`; `develop` | Sí: siete campos y ocho pasos. Los datos de planeación se separan explícitamente de la ficha. | Parcial: A08 respalda cuota y aceptación; la administración por pantalla es futura y así se declara fuera de la ficha. | RF-28, RN-04, RN-09 y RNF-05 pertinentes; distinguir cuota diaria de tope de tokens. | Con observaciones O09.1–O09.3. |
| CU-12 / SP3-A26 | `CU-12-vera.md`; `develop`; también se consultó el ajuste remoto | Sí en estructura: siete campos y nueve pasos. | Parcial: extracción y filtrado están en la rama de Sergio; aceptación y guardado de la interfaz de Mau aún se simulan. | RF-32 y relacionados pertinentes; añadir RN-05 y RN-04, utilizados por el flujo. | Con observaciones O12.1–O12.5; O12.1 ya tiene ajuste remoto. |
| CU-13 / SP3-A27 | `CU-13-santiago.md`; rama `docs/santiago-s3` | Parcial: contiene la tabla; faltan pantallas por paso y mantiene secciones que salieron del formato. | Parcial respecto a la capa de proveedor; no hay recorrido de explicación de hallazgos reales implementado en Sprint 3. | Incorrecto RF-32 como explicación; corresponde RF-21, con RF-24 relacionado. | Con observaciones O13.1–O13.4. |

## A28.2 — Observaciones y evidencia por ficha

Cada observación identifica las **líneas de la ficha revisada**, explica **qué se encontró y por qué importa** y propone un **ajuste**. Los enlaces de «Líneas de la ficha» llevan a la ubicación exacta en la versión identificada por su SHA; las citas adicionales de CU-04 también indican las líneas de la evidencia consultada. La existencia de una pantalla no demuestra que todas sus acciones estén conectadas a la API. Cuando el recorrido pertenece a otro sprint, se señala como límite de la evidencia y se propone registrarlo fuera de la ficha.

### CU-01 — `CU-01-mendoza.md`

**Ficha revisada:** [CU-01-mendoza.md][cu01-ficha], rama `feat/plataforma/ficha-cu01`, SHA `23e3e32a6797a6b7ec5efebd5b574076ec797e9d`.

#### O01 — Sin observaciones sobre autenticación; consulta de proyectos pendiente de integración

**Líneas de la ficha:** [3–5](https://github.com/luisfernandomtzg/sentinels/blob/23e3e32a6797a6b7ec5efebd5b574076ec797e9d/docs/insumos/sprint-03/cu-v2/CU-01-mendoza.md#L3-L5), [9–15](https://github.com/luisfernandomtzg/sentinels/blob/23e3e32a6797a6b7ec5efebd5b574076ec797e9d/docs/insumos/sprint-03/cu-v2/CU-01-mendoza.md#L9-L15), [19–24](https://github.com/luisfernandomtzg/sentinels/blob/23e3e32a6797a6b7ec5efebd5b574076ec797e9d/docs/insumos/sprint-03/cu-v2/CU-01-mendoza.md#L19-L24).

La ficha sigue la plantilla y relaciona correctamente RF-01 y RF-30. La confirmación por correo, el registro con sesión inmediata, la entrada y la recuperación coinciden con el documento del autor y el código consultado. No se encontraron observaciones de contenido en ese recorrido.

El cierre del flujo conduce a la lista de proyectos. El autor declara que esa pantalla depende de integrar A16; por ello, la autenticación está respaldada, pero el recorrido completo hasta consultar los proyectos todavía no queda acreditado.

**Seguimiento:** integrar la ficha en `develop` y corroborar la apertura de la lista cuando se conecte la pantalla de proyectos. Registrar esta dependencia en la evidencia del autor.


### CU-02 — `CU-02-gonzalez.md`

**Ficha revisada:** [CU-02-gonzalez.md][cu02-ficha], versión de `develop`, SHA `d8e4076d72c5baba34ba40eb7f80c45707b8311e`.

#### O02.1 — Organizar los campos según la plantilla

**Líneas de la ficha:** [11–21](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L11-L21), [37–73](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L37-L73), [77–81](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L77-L81).

La información existe, pero se presenta mediante listas en lugar de la tabla de siete campos que pide la plantilla. La observación se refiere a la organización del documento, no a la ausencia de todos esos datos. Además, los cambios respecto a la v1 siguen dentro de la ficha, aunque el LEEME actualizado los separa de ella.

**Ajuste recomendado:** reunir los siete campos en la tabla, conservar el flujo principal numerado fuera y trasladar los cambios de v1 al documento de evidencias o a una sección de planeación claramente separada.


#### O02.2 — Existe el componente de borrado, pero la lista de proyectos todavía no lo utiliza

**Líneas de la ficha:** [43–49](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L43-L49).

La ficha describe un botón para borrar, una confirmación, la petición al servidor y la desaparición de la tarjeta. La pantalla de proyectos consultada sí existe, pero sus tarjetas solo ofrecen «Cargar código / Configurar» y no incorporan el componente de borrado de Jorge. El propio documento de cuentas reconoce que esa integración está pendiente. Por eso, no se puede realizar desde esa pantalla todo el recorrido que describe A2.

El componente disponible también usa «¿Borrar este proyecto? Esta acción no se puede deshacer.» y «Borrar», textos distintos de los declarados en la ficha. Tener el componente y la ruta de la API no basta para demostrar que el usuario puede completar la acción desde la lista.

**Ajuste recomendado:** conectar el componente con las tarjetas, comprobar la eliminación y la actualización de la lista, y alinear los mensajes de la ficha con los visibles en el recorrido final. Registrar la integración pendiente en la evidencia del autor.


#### O02.3 — La pantalla puede mostrar un proyecto creado aunque el servidor haya rechazado la petición

**Líneas de la ficha:** [28–33](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L28-L33), [63–65](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L63-L65), [71–73](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L71-L73).

La ficha promete confirmar la creación, conservar el formulario si falla y redirigir cuando la sesión no sea válida. En la pantalla consultada, cualquier error al crear agrega un proyecto simulado a la lista y cierra el modal. Esto hace que el usuario vea un resultado aparente de éxito aunque el proyecto no se haya guardado en el servidor. Tampoco se corroboraron las notificaciones y respuestas de error descritas en la ficha.

En la consulta hay otra diferencia: la pantalla espera un arreglo de proyectos, pero la API devuelve un objeto que contiene `proyectos`. Si la carga falla, la pantalla muestra ejemplos. Por tanto, ver tarjetas no demuestra que correspondan a los proyectos guardados del usuario.

**Ajuste recomendado:** adaptar la lectura al formato de la API, confirmar el éxito solo tras una respuesta satisfactoria y mostrar el error conservando los datos del formulario. Distinguir la sesión expirada de otros fallos y revisar los mensajes de la ficha con ese comportamiento.


#### O02.4 — La eliminación de reportes sigue siendo un objetivo sin evidencia de implementación en este sprint

**Líneas de la ficha:** [17–18](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L17-L18), [67–69](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md#L67-L69).

RF-02, RF-29, RN-05 y RN-07 son pertinentes. La postcondición incluye eliminar los reportes del proyecto de forma permanente, pero la evidencia de Jessica respalda la eliminación en cascada de archivos y contexto; no acredita una relación de reportes implementada. El objetivo final es válido, aunque el código consultado todavía no demuestra toda la postcondición.

La excepción de proyecto inexistente también difiere: la ficha dice «No encontramos ese proyecto» y la ruta devuelve «Proyecto no encontrado.». Si se desea mostrar otro texto, debe existir una traducción explícita en la interfaz.

**Ajuste recomendado:** conservar el objetivo respaldado por RF-29/RN-07 y registrar fuera de la ficha qué falta para los reportes. Alinear el mensaje visible de la excepción con la API o con una traducción implementada.


### CU-03 — `CU-03-valois.md`

**Ficha revisada:** [CU-03-valois.md][cu03-ficha], rama `feat/plataforma/carga-github`, SHA `1b3e7248299d6cbb00c00572429f0a2f3944610a`.

#### O03.1 — Aclarar si el proyecto debe existir antes de cargar código

**Líneas de la ficha:** [13](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L13), [17](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L17), [22](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L22).

La precondición exige un proyecto existente, mientras que el inicio del flujo permite crearlo cuando no existe. Esto deja dos condiciones de entrada distintas y no permite saber dónde termina CU-02 y dónde comienza CU-03.

**Ajuste recomendado:** indicar que la creación mediante CU-02 ocurre antes de entrar a la carga, o explicar expresamente esa derivación previa. Mantener RF-03, RF-04, RF-05, RN-01 y RN-05 como relaciones pertinentes; identificar RF-02 como requisito relacionado con la creación del proyecto.


#### O03.2 — Completar los errores que puede recibir quien pega código

**Líneas de la ficha:** [14–15](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L14-L15), [25](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L25).

El flujo menciona código vacío y límite de 200 KB, pero la tabla de excepciones no explica sus mensajes ni los errores del nombre del archivo. La API también rechaza nombres sin `.py`, nombres con carpetas y caracteres no permitidos. Omitir estas situaciones hace que la ficha describa solo una parte de la validación real.

La interfaz avisa «El código no puede estar vacío», mientras la API usa «El código está vacío.». Son validaciones en puntos diferentes; la ficha debe indicar cuál mensaje ve el usuario en cada recorrido.

**Ajuste recomendado:** añadir las excepciones de pegado con su condición, mensaje visible y acción posterior, como permanecer en la pantalla para corregir el contenido o el nombre.


#### O03.3 — La pantalla existe, pero el motivo del rechazo de GitHub no llega en el formato que espera

**Líneas de la ficha:** [15](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L15).

La ficha promete mostrar el motivo exacto del rechazo. Los motivos del validador sí coinciden con los ejemplos descritos, pero la ruta los devuelve dentro de un objeto: `detail: {motivo: ...}`. El cliente de la pantalla espera que `detail` sea texto y construye el error con ese valor. Así, puede terminar mostrando `[object Object]` en lugar de una explicación comprensible.

La observación se refiere a la conexión entre API y pantalla: hay formulario de GitHub y espacio para mostrar errores, pero las dos partes usan formatos distintos. El contrato v0.2 también define `detail` como texto.

**Ajuste recomendado:** acordar un formato común. La API puede devolver el motivo como texto o el cliente puede extraer `detail.motivo`. Después, corroborar que cada rechazo muestre el mensaje español previsto por la ficha.


#### O03.4 — Definir qué sucede al cargar código por segunda vez y unificar el límite del mockup

**Líneas de la ficha:** [15–16](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L15-L16), [18](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L18), [25–27](https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md#L25-L27).

La evidencia de zip y pegado indica que se reemplaza el código anterior y que el guardado no es atómico: se elimina antes de guardar lo nuevo. La evidencia de GitHub registra un fallo al cargar dos veces el mismo repositorio. Por ello, no está acreditado que las tres formas de carga tengan la misma política de reemplazo, ni qué ocurre con el código anterior si falla el guardado.

Además, el mockup de carga muestra 10 MB, mientras la ficha y el validador usan 5 MB. Un usuario podría seguir lo que ve en la pantalla de referencia y recibir un rechazo que el diseño no anticipa.

**Ajuste recomendado:** definir el comportamiento de recarga y el aviso ante fallo para cada origen, explicando si el código previo se conserva o se reemplaza. Ajustar el mockup al límite vigente de 5 MB.


### CU-04 — `CU-04-toribio.md`

**Ficha revisada:** [CU-04-toribio.md][cu04-ficha], rama `docs/cu-04-toribio`, SHA `b3278670fca243b57b8fa459ed1b9ba01432189b`. Esta revisión sustituye el registro anterior de ficha no recibida.

**Contraste de requisitos:** sin observaciones sobre RF-06, RN-05 y RN-08: corresponden al contexto opcional de un proyecto autorizado. RN-07 es pertinente como relación con el borrado del proyecto; la migración elimina su contexto en cascada. La API permite leer, guardar y reemplazar un único contexto, devuelve texto vacío cuando no existe y valida los 20 000 caracteres y los bytes nulos. Los mensajes de E1 a E5 coinciden con las rutas y dependencias consultadas. Las diferencias siguientes corresponden al formato, la continuidad y la integración de la pantalla.

#### O04.1 — Retirar los campos que ya no forman parte de la ficha final

**Líneas de la ficha:** [10](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L10), [25–40](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L25-L40).

La ficha incluye autor, objetivo, los siete campos requeridos y seis pasos numerados fuera de la tabla. Sin embargo, agrega la fila «Disparador» y mantiene las dos secciones de planeación dentro de la ficha. El LEEME actualizado indica expresamente que estos datos salen del formato final. El contenido de planeación es útil, pero su ubicación no cumple la versión vigente de la plantilla.

**Ajuste recomendado:** retirar la fila de disparador y trasladar el alcance y los cambios de v1 al documento de evidencias o a la planeación separada. Conservar la tabla de siete campos y el flujo principal.

**Evidencia:** [PLANTILLA.md](../../../cu-v2/PLANTILLA.md), líneas 3–20; [LEEME.md](LEEME.md), líneas 217 y 280–283; [ficha CU-04][cu04-ficha], líneas 10 y 25–40.

#### O04.2 — La API recupera el contexto, pero la pantalla todavía muestra texto de ejemplo

**Líneas de la ficha:** [11](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L11), [13](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L13), [19](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L19), [23](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L23).

La ficha dice que al abrir el proyecto se recupera su contexto, se deja vacío si no existe y se muestra la fecha de actualización. La API sí permite ese recorrido mediante `GET /proyectos/{id}/contexto`, pero la pantalla consultada solo carga los archivos del proyecto: el cuadro de contexto empieza con un texto de ejemplo y no realiza esa lectura. Tampoco muestra `actualizado_en` ni utiliza la respuesta de guardado para actualizar la fecha.

Por ello, la pantalla existe y permite escribir, pero no demuestra que se esté editando el contexto previamente guardado del proyecto. Un usuario podría guardar el texto de ejemplo y reemplazar información anterior que nunca se le mostró.

**Ajuste recomendado:** recuperar el contexto del proyecto al abrir la página, usar el texto vacío solo cuando la API confirme que no hay contexto y mostrar su fecha. Después del guardado, actualizar los datos con la respuesta del servidor. Registrar la integración pendiente en la evidencia del autor.

**Evidencia:** [ruta de contexto][cu04-api], líneas 18–46; [pantalla de carga][cu04-pantalla], líneas 39–59 y 160–176; [pruebas de contexto][cu04-pruebas], líneas 8–12 y 22–42.

#### O04.3 — La pantalla confirma éxito aunque la API rechace el contexto

**Líneas de la ficha:** [12](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L12), [21–23](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L21-L23).

Los mensajes de las excepciones están respaldados por la API, pero la pantalla no los muestra al guardar contexto. Su función `handleGuardarContexto` activa «Contexto guardado» tanto si la petición termina bien como si falla. Así, un rechazo por tamaño, sesión o servicio externo puede aparecer al usuario como un guardado satisfactorio, aunque el servidor no haya confirmado el cambio.

El botón disponible también se llama «Guardar contexto», mientras el flujo de la ficha lo identifica como «Guardar». Conviene usar el nombre visible exacto para localizar la acción.

**Ajuste recomendado:** mostrar éxito únicamente tras una respuesta satisfactoria; si hay un error, mostrar el aviso correspondiente y conservar el texto introducido para corregirlo o reintentar. Alinear el nombre del botón. Distinguir en la evidencia los mensajes implementados en la API de su presentación pendiente en la pantalla.

**Evidencia:** [pantalla de carga][cu04-pantalla], líneas 160–176 y 409–419; [ruta de contexto][cu04-api], líneas 38–41; [autenticación][cu04-auth], líneas 13–14 y 23–35; [autorización del proyecto][cu04-deps], líneas 16–19; [contrato v0.2](toribio-api-v0-2.yaml), líneas 507–514.

#### O04.4 — Enlazar los alternos e indicar cómo termina el recorrido sin contexto

**Líneas de la ficha:** [11](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L11), [13](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L13), [18–23](https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md#L18-L23).

Los tres alternos son coherentes con el objetivo, pero el flujo principal no señala desde qué acción se activan. A1 indica volver al guardado después de leer un archivo; A2 depende de recuperar el contexto previo; A3 permite continuar sin adjuntarlo. En A3 no debería darse por cumplida la postcondición de un nuevo contexto guardado ni ejecutarse automáticamente una petición que reemplace el contexto existente por texto vacío.

Además, las pantallas se nombran en la apertura, pero conviene indicar que la escritura, validación y confirmación continúan en la misma página del proyecto, como pide el formato. Esto no requiere crear pantallas adicionales.

**Ajuste recomendado:** enlazar A1 desde la entrada de texto, A2 desde la consulta inicial y A3 antes de guardar. Precisar que A3 termina sin cambiar el contexto existente y permite continuar con el análisis estático. Expresar la postcondición según haya guardado, omisión o error, e identificar **Pantalla 2: Subir código y contexto** en las acciones correspondientes.

**Evidencia:** [ficha CU-04][cu04-ficha], líneas 11, 13 y 18–23; [casos v1](../sprint-02/olivares-casos-de-uso.md), líneas 45–54; [reglas y actores](../sprint-01/flores-reglas-actores.md), línea 19; [mockups](../sprint-02/ortiz-mockups/README.md), líneas 27–37.

**Límite de la verificación:** el contraste se realizó sobre documentación, código y pruebas existentes. No se ejecutaron pruebas ni se verificó la aplicación desplegada. [toribio-carga.md][cu04-evidencia], líneas 45–70 y 75–78, publica resultados con Supabase simulado y reconoce pendientes las pruebas manuales con cuentas reales y la aplicación de migraciones en PRUEBAS del equipo.


### CU-05 — `CU-05-santiago-illoldi.md`

**Ficha revisada:** [CU-05-santiago-illoldi.md][cu05-ficha], versión de `develop`, SHA `d8e4076d72c5baba34ba40eb7f80c45707b8311e`. Sigue la estructura de siete campos y flujo principal numerado.

#### O05.1 — El análisis completo está especificado, pero su implementación corresponde a otros sprints

**Líneas de la ficha:** [22–28](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-05-santiago-illoldi.md#L22-L28).

No se encontraron en las rutas de `develop` las acciones necesarias para completar este recorrido. La trazabilidad asigna las reglas a los sprints 4, 5 y 7, y el tablero al Sprint 9. La capa de proveedor puede explicar un hallazgo que recibe, pero eso no demuestra que el motor produzca hallazgos, construya el reporte y abra el tablero.

Esta diferencia no implica exigir la implementación futura en Sprint 3. Significa que el flujo puede evaluarse como especificación, pero todavía no puede declararse que coincide con un recorrido completo programado. Las pruebas de carga y cuentas tampoco acreditan ese análisis.

**Seguimiento:** mantener la especificación y registrar fuera de la ficha, en la evidencia del autor o el commit, qué piezas están implementadas y cuáles se esperan en otros sprints.


#### O05.2 — Precisar cuándo se consulta la IA y qué cuota bloquea cada acción

**Líneas de la ficha:** [18](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-05-santiago-illoldi.md#L18), [26](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-05-santiago-illoldi.md#L26).

El flujo utiliza RN-09 para la aceptación del envío al proveedor, pero esa regla no aparece en la fila RF/RN. También se necesita distinguir el análisis estático de la consulta a IA: negar la aceptación o agotar consultas debe permitir continuar con el resultado estático; agotar la cuota de análisis afecta el inicio del análisis. No son el mismo límite.

**Ajuste recomendado:** añadir RN-09 y relacionar RF-21 y RNF-05/RNF-12 si la explicación con IA forma parte del recorrido. Explicar la condición para consultar al proveedor y la continuidad sin IA. Alinear la distinción de cuotas con la propuesta de precisión de RN-04, sin darla por aprobada.


#### O05.3 — La postcondición debe permitir un reporte sin recomendaciones de IA

**Líneas de la ficha:** [15–17](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-05-santiago-illoldi.md#L15-L17), [22–28](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-05-santiago-illoldi.md#L22-L28).

La postcondición promete hallazgos y recomendaciones en toda finalización. Sin embargo, la ficha admite analizar sin IA, de modo que no se puede garantizar una recomendación generada por el modelo en todos los recorridos. También es necesario distinguir una propuesta de código de una recomendación cuya validación realmente se haya completado.

**Ajuste recomendado:** indicar que queda disponible el reporte estático, con explicaciones o recomendaciones cuando existan y con su estado de validación. Enlazar los alternos y excepciones desde la acción donde pueden ocurrir, identificando la pantalla. La cuota agotada debe tratarse al intentar iniciar la acción, no como una condición de éxito.


### CU-06 — `CU-06-ortiz.md`

**Ficha revisada:** [CU-06-ortiz.md corregida][cu06-ficha], rama `feat/documentacion/ortiz-sprint3`, SHA `4bf3e7a8c1ce428f4525ed95083456fe5c538746`.

**Correcciones reconocidas:** esta versión ya sigue la estructura de la plantilla, sustituye los errores pendientes por E1/E2 con textos concretos, define seis pasos sin numeración duplicada y agrega las reglas de severidad y validación. Las observaciones siguientes corresponden exclusivamente a la versión corregida.

#### O06.1 — Corregir dos detalles de identificación

**Líneas de la ficha:** [1](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L1), [4](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L4).

La ruta escrita en la ficha usa `cu-o6-ortiz.md`, con letra «o», mientras el nombre real es `CU-06-ortiz.md`, con cero. Esto puede dificultar localizar el archivo o copiar la ruta. El encabezado también tiene un asterisco adicional: `***ACTIVIDAD:**`.

**Ajuste recomendado:** usar `docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md` y escribir `**ACTIVIDAD:**`. Son ajustes editoriales; la tabla de la ficha corregida sí cumple la estructura.


#### O06.2 — Explicar cómo termina el recorrido sin hallazgos y dónde continúa tras un error

**Líneas de la ficha:** [13–14](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L13-L14), [22–26](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L22-L26).

El alterno sin hallazgos es válido, pero falta enlazarlo desde la presentación del tablero. En ese recorrido no existe un hallazgo que seleccionar, por lo que los pasos de detalle no deberían ejecutarse. Debe indicarse que los conteos quedan en cero y que el caso termina con la lista vacía.

E1 y E2 ya están enlazados desde el flujo principal y tienen mensajes, pero no indican qué puede hacer el usuario después. «Regresar a la lista» también es ambiguo: podría referirse a los proyectos o a los hallazgos.

**Ajuste recomendado:** enlazar [A] desde la presentación del tablero; indicar el destino tras cada error, por ejemplo, Lista de proyectos para E1 y permanencia en el tablero para E2, según el recorrido acordado. Precisar que la consulta del detalle ocurre en **Pantalla 3: Tablero de hallazgos** y que el regreso es a la lista de hallazgos.


#### O06.3 — Los mensajes propuestos requieren corroboración cuando se implemente el tablero

**Líneas de la ficha:** [13–14](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L13-L14), [17](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L17).

La ficha identifica los mensajes como «propuestos», lo que describe correctamente su estado. El recorrido coincide con el diseño del tablero, pero no se encontró evidencia de implementación del autor ni una ruta funcional del tablero en las versiones consultadas. RF-25 está previsto para Sprint 9.

No se considera defecto que una función futura aún no esté programada. La limitación es que todavía no se puede confirmar que sus mensajes y acciones coincidan con una pantalla funcional.

**Seguimiento:** registrar el alcance en la evidencia del autor o el commit, fuera de la ficha, y corroborar los mensajes visibles cuando se implemente el tablero.


#### O06.4 — Relacionar la autorización de acceso y el origen de la información del detalle

**Líneas de la ficha:** [12](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L12), [16](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L16), [25](https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md#L25).

RF-25, RN-02, RN-03, RN-06, RNF-03 y RNF-08 son pertinentes. Falta RN-05: tener una sesión no autoriza a consultar cualquier proyecto, y la precondición debe restringir el acceso a los proyectos autorizados.

La expresión «cuando corresponda» es adecuada para explicación, diff y validación porque esos datos no existen necesariamente en todos los hallazgos. Conviene relacionar sus casos de origen para que el tablero no parezca generarlos por sí mismo ni confunda la explicación de IA con el detector estático.

**Ajuste recomendado:** añadir RN-05 y relacionar RF-24 y CU-13/CU-14/CU-16. Mantener la presentación condicional y la identificación del origen [IA] y del estado de validación.


### CU-09 — `CU-09-martinez.md`

**Ficha revisada:** [CU-09-martinez.md][cu09-ficha], versión de `develop`, SHA `d8e4076d72c5baba34ba40eb7f80c45707b8311e`. Sigue la tabla de siete campos y separa expresamente la planeación de la ficha.

#### O09.1 — El efecto de configurar cero depende del parámetro que se modifique

**Líneas de la ficha:** [13](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-09-martinez.md#L13), [21](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-09-martinez.md#L21), [24](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-09-martinez.md#L24).

El alterno afirma que con cero nadie podrá usar IA y que podrá continuar el análisis estático. Sin embargo, el flujo permite cambiar cuota de análisis, cuota de consultas y tope de tokens, además de tamaño. Cero consultas o tokens puede impedir IA; cero análisis impide iniciar análisis. Sin identificar el parámetro, el alterno promete una continuidad que puede contradecir la configuración.

**Ajuste recomendado:** limitar B al parámetro correspondiente y describir su efecto. Distinguir la cuota diaria de consultas del tope de tokens y de la cuota de análisis.


#### O09.2 — La cuota agotada del desarrollador no es una excepción del administrador al configurar

**Líneas de la ficha:** [14](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-09-martinez.md#L14).

E3 describe a un desarrollador que ya agotó su cuota al intentar usar IA. Esa situación ocurre al consultar o procesar, no durante el recorrido del administrador para guardar parámetros. Colocarla como excepción de CU-09 mezcla dos actores y dos acciones distintas.

Además, su mensaje no coincide con «Llegaste al límite de hoy; intenta mañana.», usado por el contrato y la ruta de procesamiento de contexto.

**Ajuste recomendado:** registrar ese efecto fuera de la ficha de configuración o en las fichas CU-12/CU-13. Alinear allí el mensaje visible con la implementación; si la interfaz amplía el texto, corroborar esa traducción.


#### O09.3 — El soporte de cuotas existe; la pantalla administrativa sigue siendo futura

**Líneas de la ficha:** [15–17](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-09-martinez.md#L15-L17), [20–27](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-09-martinez.md#L20-L27), [31–33](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-09-martinez.md#L31-L33).

La ficha ya declara fuera de su tabla que Sprint 3 no incluye administración por pantalla. Esa separación es correcta. A08 y sus pruebas respaldan aceptación, cuota y registro, pero no demuestran una pantalla que guarde umbrales, aplique cambios sin afectar consultas en curso o muestre conteos de aceptaciones.

RF-28, RN-04, RN-09 y RNF-05 son pertinentes, aunque la separación de dos cuotas aparece como propuesta de precisión, no como una aprobación que pueda presumirse.

**Seguimiento:** conservar la distinción entre soporte actual y administración futura, y resolver la propuesta de cuotas con los documentos del proyecto antes de afirmar que esa configuración ya está implementada.


### CU-12 — `CU-12-vera.md`

**Ficha revisada:** [CU-12-vera.md][cu12-ficha], versión de `develop`, SHA `d8e4076d72c5baba34ba40eb7f80c45707b8311e`; también se consultó el [ajuste de `docs/vera-s3-ajuste-cu12`][cu12-ajuste], SHA `954e2ccacde1756e1991eafed3ad233324f66439`. Sigue la estructura de la plantilla.

#### O12.1 — La comparación de frases ya tiene una corrección remota pendiente de integrar

**Líneas de la ficha:** [22](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L22).

La ficha de `develop` dice que se ignoran espacios, mayúsculas y acentos. El procesador solo normaliza espacios; sus pruebas rechazan un cambio de mayúscula. Esto importa porque una frase que la ficha daría por válida puede ser descartada por el programa.

La versión de la rama `docs/vera-s3-ajuste-cu12` ya precisa «sin distinguir espacios repetidos». La diferencia permanece en `develop`, pero está corregida en esa versión remota.

**Ajuste recomendado:** integrar la corrección existente y mantener el criterio literal del prompt. No se requiere volver a corregir la versión remota que ya coincide.


#### O12.2 — La pantalla de revisión existe, pero aceptación, procesamiento y guardado todavía están simulados

**Líneas de la ficha:** [12](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L12), [18](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L18), [20–21](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L20-L21), [24–25](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L24-L25).

La interfaz permite revisar, editar y aceptar elementos, pero las acciones de aceptación y revocación solo cambian el estado local y tienen pendientes sus llamadas a la API. El procesamiento muestra elementos simulados; el guardado espera un tiempo y muestra el resultado sin enviar una petición. Por eso, completar la pantalla no acredita que se haya registrado la aceptación, consultado al proveedor o guardado la lista en el proyecto.

El endpoint provisional de elementos almacena en memoria y no verifica la propiedad del proyecto. Una sesión autenticada no basta para cumplir RN-05: también debe comprobarse que el usuario puede acceder a ese proyecto. Tampoco se corroboró el regreso a la pantalla de carga descrito en la ficha.

**Ajuste recomendado:** conectar las acciones con sus rutas reales, persistir la lista ligada al proyecto y verificar autorización por proyecto. Mostrar éxito solo tras la respuesta satisfactoria y completar el regreso previsto. Registrar la simulación actual en la evidencia del autor.


#### O12.3 — Acordar los mensajes que realmente verá el usuario en cada excepción

**Líneas de la ficha:** [10–11](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L10-L11).

Los mensajes de la ficha, la API y la interfaz no coinciden. La ruta usa «Para usar la IA primero acepta el envío al proveedor.», «Llegaste al límite de hoy; intenta mañana.», «Primero guarda el contexto del proyecto.» y «El modelo devolvió una respuesta que no se pudo usar; intenta de nuevo más tarde.». Para un fallo externo utiliza el mensaje común del contrato. La pantalla simulada tiene otros avisos.

Esto no demuestra que deba mostrarse siempre el texto interno de la API, pero sí que todavía falta acordar o implementar su traducción. La ficha debe documentar el mensaje visible del recorrido integrado.

**Ajuste recomendado:** definir para cada excepción su condición, texto visible y acción posterior. Corroborar esos textos cuando se conecte la pantalla, antes de presentarlos como implementados.


#### O12.4 — Distinguir la cuota diaria del límite de tokens por consulta o por análisis

**Líneas de la ficha:** [9](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L9), [11](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L11), [13](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L13), [19](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L19).

La fila de requisitos omite RN-05, utilizado por el acceso al proyecto, y RN-04, relacionado con la cuota diaria. El flujo también combina cuota de consultas con tope de consumo. La ruta verifica la cuota diaria y el procesador limita la salida por consulta; eso no demuestra que use el presupuesto compartido de tokens por análisis de `ExplanationService`.

Son controles distintos: uno cuenta consultas y otro limita consumo. Afirmar que todos están cubiertos puede hacer que se dé por implementado un bloqueo que no está acreditado en este recorrido.

**Ajuste recomendado:** añadir RN-04 y RN-05, precisar cuál límite se verifica en cada acción y registrar fuera de la ficha qué falta para el presupuesto por análisis. No atribuir a RF-32 el control de `LLM_MAX_TOKENS_POR_ANALISIS` sin evidencia de integración.

#### O12.5 — El resultado visible debe distinguir elementos aceptados y descartados

**Líneas de la ficha:** [10](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L10), [14](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L14), [23–25](https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md#L23-L25).

La ficha promete etiqueta [IA] y número de elementos descartados. La API devuelve advertencias individuales, pero no un campo específico de conteo. La interfaz muestra cuántos elementos fueron aceptados por el usuario; no muestra el conteo de descartados del procesador ni una etiqueta individual [IA]. Aceptados y descartados representan momentos y decisiones diferentes, por lo que un conteo no sustituye al otro.

**Ajuste recomendado:** definir cómo se obtiene y muestra el número de descartados y cómo se identifica el origen IA. Indicar que la revisión y edición ocurren en **Revisión del contexto procesado**. Para las acciones internas, mencionar la pantalla donde permanece el usuario, sin inventar una pantalla por cada operación.


### CU-13 — `CU-13-santiago.md`

**Ficha revisada:** [CU-13-santiago.md][cu13-ficha], rama `docs/santiago-s3`, SHA `2d2e102ea37da95543199f066f98c74aa5381d8d`.

#### O13.1 — Corregir el requisito de explicación y completar los participantes de apoyo

**Líneas de la ficha:** [9](https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md#L9), [14](https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md#L14).

La ficha asigna RF-32 a la explicación con IA, pero RF-32 corresponde al procesamiento del contexto. La explicación se relaciona con RF-21; RF-24 ayuda a identificar su origen y estado. Usar el requisito equivocado rompe la trazabilidad entre la función descrita y lo que se debe comprobar.

La fila de actores solo menciona al Desarrollador, aunque el recorrido consulta al proveedor y el UML relaciona CU-13 con Motor y Proveedor.

**Ajuste recomendado:** sustituir RF-32 por RF-21 y relacionar RF-24. Conservar RN-09/RNF-12, añadir RNF-05 para consumo y RN-08 para contexto opcional, y precisar RN-04 según la propuesta de cuotas. Incorporar los participantes de apoyo coherentes con el diagrama.


#### O13.2 — Validar la respuesta antes de mostrarla y conservar el contexto de negocio relevante

**Líneas de la ficha:** [12–13](https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md#L12-L13), [22–23](https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md#L22-L23).

El flujo pasa de recibir a mostrar la explicación sin detallar la validación del esquema, la identidad del hallazgo, el máximo de 120 palabras ni las referencias al contexto. Esos controles están previstos en los contratos y en la v1. Omitirlos puede hacer parecer aceptable una respuesta que corresponde a otro hallazgo o incumple el formato.

El envío solo menciona código y regla; falta el contexto de negocio revisado cuando sea relevante. Sin él, la explicación puede perder la relación con las reglas de negocio que originaron el hallazgo.

**Ajuste recomendado:** incorporar la validación antes de mostrar, enviar el contexto pertinente y definir el rechazo de respuestas inválidas. Mantener visible el hallazgo estático si la IA falla o su respuesta se descarta.


#### O13.3 — Identificar las pantallas y separar la planeación de la ficha

**Líneas de la ficha:** [11–12](https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md#L11-L12), [18–29](https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md#L18-L29).

La tabla de siete campos sí corresponde a la plantilla. Falta indicar en los pasos dónde permanece el usuario y desde qué acción se activan A1/A2 y E1/E2/E3. Las secciones de alcance y cambios de v1 también siguen dentro de la ficha, aunque el formato actualizado las separa.

La afirmación «La v1 se conserva» necesita revisarse porque la validación y el contexto señalados en O13.2 ya no están explícitos en el flujo.

**Ajuste recomendado:** identificar **Pantalla 3: Tablero de hallazgos** y **detalle del hallazgo**, enlazar alternos y excepciones y trasladar la planeación a la evidencia del autor o a una sección separada. Describir los cambios de v1 de acuerdo con el contenido final.


#### O13.4 — Cerrar el panel no demuestra que se cancele una consulta ya enviada

**Líneas de la ficha:** [11–12](https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md#L11-L12), [25–26](https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md#L25-L26).

La capa de proveedor existe, pero no se corroboró el recorrido completo en una pantalla funcional de explicación de hallazgos reales. La ficha declara que esa integración será en Sprint 4. Sus mensajes deben tratarse como especificados hasta comprobarlos; el de cuota, además, difiere del contrato. El contrato de explicación también señala pendiente el ajuste de aceptación por proyecto.

Cerrar un panel interrumpe la visualización, pero no acredita que se detenga la petición al proveedor ni que se libere cuota. Si ya se envió, puede haber consumo aunque el usuario deje de ver el resultado.

**Ajuste recomendado:** precisar qué cancela A2. Si solo cierra la vista, conservar registro y consumo cuando la petición ya fue enviada. Registrar el alcance futuro fuera de la ficha y comprobar mensajes y aceptación por proyecto al integrar el recorrido.


## Estado de la revisión

| Subactividad | Evidencia | Estado al corte |
|---|---|---|
| A28.1 | Tabla de nueve casos y contraste de plantilla, implementación y RF/RN con fuentes | Nueve fichas revisadas; CU-04 incorporada desde `docs/cu-04-toribio` en `b327867`. |
| A28.2 | Observaciones O01, O02, O03, O04, O05, O06, O09, O12 y O13, con el nombre exacto del archivo | Observaciones o «sin observaciones» registrados para las nueve fichas, con referencias a las líneas de las versiones revisadas. |

Las correcciones sugeridas corresponden a los autores de las fichas y a los responsables de su implementación. Este archivo no modifica las fichas. La revisión documental de las nueve queda registrada para las versiones indicadas; las correcciones e integraciones posteriores requieren corroboración sobre su nueva versión. No se asigna un porcentaje global de aprobación de fichas: disponibilidad, formato y funcionamiento son resultados distintos.

## Versiones de las fichas revisadas

El SHA identifica el commit desde el que se leyó cada archivo. Los enlaces están fijados a esa versión, por lo que conservan el contenido revisado aunque después cambie la rama. CU-04 se añade en esta actualización; las otras ocho conservan el corte de la revisión anterior. Las referencias de las observaciones indican líneas de esas versiones y enlazan directamente a ellas en GitHub.

| Ficha | Rama consultada | SHA revisado |
|---|---|---|
| [CU-01-mendoza.md][cu01-ficha] | `feat/plataforma/ficha-cu01` | `23e3e32a6797a6b7ec5efebd5b574076ec797e9d` |
| [CU-02-gonzalez.md][cu02-ficha] | `develop` | `d8e4076d72c5baba34ba40eb7f80c45707b8311e` |
| [CU-03-valois.md][cu03-ficha] | `feat/plataforma/carga-github` | `1b3e7248299d6cbb00c00572429f0a2f3944610a` |
| [CU-04-toribio.md][cu04-ficha] | `docs/cu-04-toribio` | `b3278670fca243b57b8fa459ed1b9ba01432189b` |
| [CU-05-santiago-illoldi.md][cu05-ficha] | `develop` | `d8e4076d72c5baba34ba40eb7f80c45707b8311e` |
| [CU-06-ortiz.md][cu06-ficha] | `feat/documentacion/ortiz-sprint3` | `4bf3e7a8c1ce428f4525ed95083456fe5c538746` |
| [CU-09-martinez.md][cu09-ficha] | `develop` | `d8e4076d72c5baba34ba40eb7f80c45707b8311e` |
| [CU-12-vera.md][cu12-ficha] | `develop` | `d8e4076d72c5baba34ba40eb7f80c45707b8311e` |
| [CU-12-vera.md, ajuste adicional][cu12-ajuste] | `docs/vera-s3-ajuste-cu12` | `954e2ccacde1756e1991eafed3ad233324f66439` |
| [CU-13-santiago.md][cu13-ficha] | `docs/santiago-s3` | `2d2e102ea37da95543199f066f98c74aa5381d8d` |

### Fuentes de implementación contrastadas para CU-04

| Fuente | Rama consultada | SHA revisado |
|---|---|---|
| [toribio-carga.md][cu04-evidencia], rutas, dependencias, pruebas y migración de contexto | `feat/plataforma/api-carga-contexto` | `e3d0c4afcb5228957cbd3ab39eb691ba57c67999` |
| [Pantalla de carga y contexto][cu04-pantalla] | `feat/plataforma/pantallas-carga` | `679552ad49922a99d9c2f37632d39253d7ebef18` |
| Plantilla, LEEME, contrato, requisitos, reglas, CU-04 v1 y referencias de mockups | `develop` | `d8e4076d72c5baba34ba40eb7f80c45707b8311e` |

[cu01-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/23e3e32a6797a6b7ec5efebd5b574076ec797e9d/docs/insumos/sprint-03/cu-v2/CU-01-mendoza.md
[cu02-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-02-gonzalez.md
[cu03-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/1b3e7248299d6cbb00c00572429f0a2f3944610a/docs/insumos/sprint-03/cu-v2/CU-03-valois.md
[cu04-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/b3278670fca243b57b8fa459ed1b9ba01432189b/docs/insumos/sprint-03/cu-v2/CU-04-toribio.md
[cu05-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-05-santiago-illoldi.md
[cu06-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/4bf3e7a8c1ce428f4525ed95083456fe5c538746/docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md
[cu09-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-09-martinez.md
[cu12-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/d8e4076d72c5baba34ba40eb7f80c45707b8311e/docs/insumos/sprint-03/cu-v2/CU-12-vera.md
[cu12-ajuste]: https://github.com/luisfernandomtzg/sentinels/blob/954e2ccacde1756e1991eafed3ad233324f66439/docs/insumos/sprint-03/cu-v2/CU-12-vera.md
[cu13-ficha]: https://github.com/luisfernandomtzg/sentinels/blob/2d2e102ea37da95543199f066f98c74aa5381d8d/docs/insumos/sprint-03/cu-v2/CU-13-santiago.md
[cu04-api]: https://github.com/luisfernandomtzg/sentinels/blob/e3d0c4afcb5228957cbd3ab39eb691ba57c67999/api/app/rutas/contexto.py
[cu04-pantalla]: https://github.com/luisfernandomtzg/sentinels/blob/679552ad49922a99d9c2f37632d39253d7ebef18/web/src/app/proyectos/%5Bid%5D/page.tsx
[cu04-pruebas]: https://github.com/luisfernandomtzg/sentinels/blob/e3d0c4afcb5228957cbd3ab39eb691ba57c67999/api/tests/test_contexto.py
[cu04-auth]: https://github.com/luisfernandomtzg/sentinels/blob/e3d0c4afcb5228957cbd3ab39eb691ba57c67999/api/app/auth.py
[cu04-deps]: https://github.com/luisfernandomtzg/sentinels/blob/e3d0c4afcb5228957cbd3ab39eb691ba57c67999/api/app/deps.py
[cu04-evidencia]: https://github.com/luisfernandomtzg/sentinels/blob/e3d0c4afcb5228957cbd3ab39eb691ba57c67999/docs/insumos/sprint-03/toribio-carga.md
