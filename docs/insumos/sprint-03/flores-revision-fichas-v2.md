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
| CU-04 / SP3-A22 | `CU-04-toribio.md`; no recibida en el repositorio al corte | No evaluable: no hay ficha v2. | No evaluable como ficha. | Referencia esperada: RF-06; RN-05 y RN-08 relacionados. No se atribuyen a una ficha inexistente. | Pendiente O04. |
| CU-05 / SP3-A23 | `CU-05-santiago-illoldi.md`; `develop` | Sí en estructura: siete campos y siete pasos. | No acreditado como flujo implementado: corresponde al motor y al tablero de sprints posteriores; hay mockups. | RF-07…RF-18, RN-01, RN-04, RN-08 y RNF-02 pertinentes; falta relacionar RN-09, utilizado en el paso 5. | Con observaciones O05.1–O05.3. |
| CU-06 / SP3-A24 | `CU-06-ortiz.md`; versión corregida en `feat/documentacion/ortiz-sprint3` | Sí en estructura: autor, objetivo, siete campos y seis pasos fuera de la tabla. | Coincide con el diseño del tablero; no acreditado como implementación. Los mensajes se identifican como propuestos. | RF-25, RN-02, RN-03, RN-06, RNF-03 y RNF-08 pertinentes; añadir RN-05 para acceso. | observaciones vigentes O06.1–O06.4. |
| CU-09 / SP3-A25 | `CU-09-martinez.md`; `develop` | Sí: siete campos y ocho pasos. Los datos de planeación se separan explícitamente de la ficha. | Parcial: A08 respalda cuota y aceptación; la administración por pantalla es futura y así se declara fuera de la ficha. | RF-28, RN-04, RN-09 y RNF-05 pertinentes; distinguir cuota diaria de tope de tokens. | Con observaciones O09.1–O09.3. |
| CU-12 / SP3-A26 | `CU-12-vera.md`; `develop`; también se consultó el ajuste remoto | Sí en estructura: siete campos y nueve pasos. | Parcial: extracción y filtrado están en la rama de Sergio; aceptación y guardado de la interfaz de Mau aún se simulan. | RF-32 y relacionados pertinentes; añadir RN-05 y RN-04, utilizados por el flujo. | Con observaciones O12.1–O12.5; O12.1 ya tiene ajuste remoto. |
| CU-13 / SP3-A27 | `CU-13-santiago.md`; rama `docs/santiago-s3` | Parcial: contiene la tabla; faltan pantallas por paso y mantiene secciones que salieron del formato. | Parcial respecto a la capa de proveedor; no hay recorrido de explicación de hallazgos reales implementado en Sprint 3. | Incorrecto RF-32 como explicación; corresponde RF-21, con RF-24 relacionado. | Con observaciones O13.1–O13.4. |

## A28.2 — Observaciones y evidencia por ficha

Cada observación identifica el **apartado de la ficha**, explica **qué se encontró y por qué importa**, propone un **ajuste** y cita la **evidencia por sección o función**. La existencia de una pantalla no demuestra que todas sus acciones estén conectadas a la API. Cuando el recorrido pertenece a otro sprint, se señala como límite de la evidencia y se propone registrarlo fuera de la ficha.

### CU-01 — `CU-01-mendoza.md`

**Ficha revisada:** [CU-01-mendoza.md][cu01-ficha], rama `feat/plataforma/ficha-cu01`.

#### O01 — Sin observaciones sobre autenticación; consulta de proyectos pendiente de integración

**Apartados:** identificación, tabla de campos, RF/RN y flujo principal de registro, inicio de sesión y recuperación.

La ficha sigue la plantilla y relaciona correctamente RF-01 y RF-30. La confirmación por correo, el registro con sesión inmediata, la entrada y la recuperación coinciden con el documento del autor y el código consultado. No se encontraron observaciones de contenido en ese recorrido.

El cierre del flujo conduce a la lista de proyectos. El autor declara que esa pantalla depende de integrar A16; por ello, la autenticación está respaldada, pero el recorrido completo hasta consultar los proyectos todavía no queda acreditado.

**Seguimiento:** integrar la ficha en `develop` y corroborar la apertura de la lista cuando se conecte la pantalla de proyectos. Registrar esta dependencia en la evidencia del autor.


### CU-02 — `CU-02-gonzalez.md`

**Ficha revisada:** `CU-02-gonzalez.md`, versión de `develop`.

#### O02.1 — Organizar los campos según la plantilla

**Apartados:** actor, precondiciones, postcondición, RF/RN, pantallas, flujos alternos, excepciones y «Cambios respecto a la v1».

La información existe, pero se presenta mediante listas en lugar de la tabla de siete campos que pide la plantilla. La observación se refiere a la organización del documento, no a la ausencia de todos esos datos. Además, los cambios respecto a la v1 siguen dentro de la ficha, aunque el LEEME actualizado los separa de ella.

**Ajuste recomendado:** reunir los siete campos en la tabla, conservar el flujo principal numerado fuera y trasladar los cambios de v1 al documento de evidencias o a una sección de planeación claramente separada.


#### O02.2 — Existe el componente de borrado, pero la lista de proyectos todavía no lo utiliza

**Apartados:** flujo alterno A2, confirmación de borrado y pantalla Lista de proyectos.

La ficha describe un botón para borrar, una confirmación, la petición al servidor y la desaparición de la tarjeta. La pantalla de proyectos consultada sí existe, pero sus tarjetas solo ofrecen «Cargar código / Configurar» y no incorporan el componente de borrado de Jorge. El propio documento de cuentas reconoce que esa integración está pendiente. Por eso, no se puede realizar desde esa pantalla todo el recorrido que describe A2.

El componente disponible también usa «¿Borrar este proyecto? Esta acción no se puede deshacer.» y «Borrar», textos distintos de los declarados en la ficha. Tener el componente y la ruta de la API no basta para demostrar que el usuario puede completar la acción desde la lista.

**Ajuste recomendado:** conectar el componente con las tarjetas, comprobar la eliminación y la actualización de la lista, y alinear los mensajes de la ficha con los visibles en el recorrido final. Registrar la integración pendiente en la evidencia del autor.


#### O02.3 — La pantalla puede mostrar un proyecto creado aunque el servidor haya rechazado la petición

**Apartados:** flujo principal de creación y consulta; excepciones de sesión expirada y fallo de guardado.

La ficha promete confirmar la creación, conservar el formulario si falla y redirigir cuando la sesión no sea válida. En la pantalla consultada, cualquier error al crear agrega un proyecto simulado a la lista y cierra el modal. Esto hace que el usuario vea un resultado aparente de éxito aunque el proyecto no se haya guardado en el servidor. Tampoco se corroboraron las notificaciones y respuestas de error descritas en la ficha.

En la consulta hay otra diferencia: la pantalla espera un arreglo de proyectos, pero la API devuelve un objeto que contiene `proyectos`. Si la carga falla, la pantalla muestra ejemplos. Por tanto, ver tarjetas no demuestra que correspondan a los proyectos guardados del usuario.

**Ajuste recomendado:** adaptar la lectura al formato de la API, confirmar el éxito solo tras una respuesta satisfactoria y mostrar el error conservando los datos del formulario. Distinguir la sesión expirada de otros fallos y revisar los mensajes de la ficha con ese comportamiento.


#### O02.4 — La eliminación de reportes sigue siendo un objetivo sin evidencia de implementación en este sprint

**Apartados:** postcondición del borrado, excepción de proyecto inexistente y RF/RN.

RF-02, RF-29, RN-05 y RN-07 son pertinentes. La postcondición incluye eliminar los reportes del proyecto de forma permanente, pero la evidencia de Jessica respalda la eliminación en cascada de archivos y contexto; no acredita una relación de reportes implementada. El objetivo final es válido, aunque el código consultado todavía no demuestra toda la postcondición.

La excepción de proyecto inexistente también difiere: la ficha dice «No encontramos ese proyecto» y la ruta devuelve «Proyecto no encontrado.». Si se desea mostrar otro texto, debe existir una traducción explícita en la interfaz.

**Ajuste recomendado:** conservar el objetivo respaldado por RF-29/RN-07 y registrar fuera de la ficha qué falta para los reportes. Alinear el mensaje visible de la excepción con la API o con una traducción implementada.


### CU-03 — `CU-03-valois.md`

**Ficha revisada:** [CU-03-valois.md][cu03-ficha], rama `feat/plataforma/carga-github`.

#### O03.1 — Aclarar si el proyecto debe existir antes de cargar código

**Apartados:** precondiciones, inicio del flujo principal y RF/RN.

La precondición exige un proyecto existente, mientras que el inicio del flujo permite crearlo cuando no existe. Esto deja dos condiciones de entrada distintas y no permite saber dónde termina CU-02 y dónde comienza CU-03.

**Ajuste recomendado:** indicar que la creación mediante CU-02 ocurre antes de entrar a la carga, o explicar expresamente esa derivación previa. Mantener RF-03, RF-04, RF-05, RN-01 y RN-05 como relaciones pertinentes; identificar RF-02 como requisito relacionado con la creación del proyecto.


#### O03.2 — Completar los errores que puede recibir quien pega código

**Apartados:** flujo principal de código pegado y excepciones.

El flujo menciona código vacío y límite de 200 KB, pero la tabla de excepciones no explica sus mensajes ni los errores del nombre del archivo. La API también rechaza nombres sin `.py`, nombres con carpetas y caracteres no permitidos. Omitir estas situaciones hace que la ficha describa solo una parte de la validación real.

La interfaz avisa «El código no puede estar vacío», mientras la API usa «El código está vacío.». Son validaciones en puntos diferentes; la ficha debe indicar cuál mensaje ve el usuario en cada recorrido.

**Ajuste recomendado:** añadir las excepciones de pegado con su condición, mensaje visible y acción posterior, como permanecer en la pantalla para corregir el contenido o el nombre.


#### O03.3 — La pantalla existe, pero el motivo del rechazo de GitHub no llega en el formato que espera

**Apartados:** excepción de repositorio rechazado y aviso de error en la carga de GitHub.

La ficha promete mostrar el motivo exacto del rechazo. Los motivos del validador sí coinciden con los ejemplos descritos, pero la ruta los devuelve dentro de un objeto: `detail: {motivo: ...}`. El cliente de la pantalla espera que `detail` sea texto y construye el error con ese valor. Así, puede terminar mostrando `[object Object]` en lugar de una explicación comprensible.

La observación se refiere a la conexión entre API y pantalla: hay formulario de GitHub y espacio para mostrar errores, pero las dos partes usan formatos distintos. El contrato v0.2 también define `detail` como texto.

**Ajuste recomendado:** acordar un formato común. La API puede devolver el motivo como texto o el cliente puede extraer `detail.motivo`. Después, corroborar que cada rechazo muestre el mensaje español previsto por la ficha.


#### O03.4 — Definir qué sucede al cargar código por segunda vez y unificar el límite del mockup

**Apartados:** carga y guardado del código, excepciones de guardado y pantalla/mockup.

La evidencia de zip y pegado indica que se reemplaza el código anterior y que el guardado no es atómico: se elimina antes de guardar lo nuevo. La evidencia de GitHub registra un fallo al cargar dos veces el mismo repositorio. Por ello, no está acreditado que las tres formas de carga tengan la misma política de reemplazo, ni qué ocurre con el código anterior si falla el guardado.

Además, el mockup de carga muestra 10 MB, mientras la ficha y el validador usan 5 MB. Un usuario podría seguir lo que ve en la pantalla de referencia y recibir un rechazo que el diseño no anticipa.

**Ajuste recomendado:** definir el comportamiento de recarga y el aviso ante fallo para cada origen, explicando si el código previo se conserva o se reemplaza. Ajustar el mockup al límite vigente de 5 MB.


### CU-04 — `CU-04-toribio.md`

#### O04 — No recibida en el repositorio al corte de esta revisión

**Apartados:** ficha v2 completa, pendiente de recepción.

No se encontró la ficha v2, por lo que no es posible evaluar su plantilla, sus pasos ni sus RF/RN. 

**Seguimiento:** recibir la ficha y contrastarla con RF-06, RN-05 y RN-08, validaciones, archivos admitidos y errores. Comprobar que la confirmación aparezca solo después de un guardado satisfactorio. Hasta recibirla, la revisión documental permanece pendiente.


### CU-05 — `CU-05-santiago-illoldi.md`

**Ficha revisada:** `CU-05-santiago-illoldi.md`, versión de `develop`. Sigue la estructura de siete campos y flujo principal numerado.

#### O05.1 — El análisis completo está especificado, pero su implementación corresponde a otros sprints

**Apartados:** flujo principal de inicio de análisis, progreso, ejecución del motor y apertura del tablero.

No se encontraron en las rutas de `develop` las acciones necesarias para completar este recorrido. La trazabilidad asigna las reglas a los sprints 4, 5 y 7, y el tablero al Sprint 9. La capa de proveedor puede explicar un hallazgo que recibe, pero eso no demuestra que el motor produzca hallazgos, construya el reporte y abra el tablero.

Esta diferencia no implica exigir la implementación futura en Sprint 3. Significa que el flujo puede evaluarse como especificación, pero todavía no puede declararse que coincide con un recorrido completo programado. Las pruebas de carga y cuentas tampoco acreditan ese análisis.

**Seguimiento:** mantener la especificación y registrar fuera de la ficha, en la evidencia del autor o el commit, qué piezas están implementadas y cuáles se esperan en otros sprints.


#### O05.2 — Precisar cuándo se consulta la IA y qué cuota bloquea cada acción

**Apartados:** paso del flujo que consulta IA, alterno sin IA y RF/RN.

El flujo utiliza RN-09 para la aceptación del envío al proveedor, pero esa regla no aparece en la fila RF/RN. También se necesita distinguir el análisis estático de la consulta a IA: negar la aceptación o agotar consultas debe permitir continuar con el resultado estático; agotar la cuota de análisis afecta el inicio del análisis. No son el mismo límite.

**Ajuste recomendado:** añadir RN-09 y relacionar RF-21 y RNF-05/RNF-12 si la explicación con IA forma parte del recorrido. Explicar la condición para consultar al proveedor y la continuidad sin IA. Alinear la distinción de cuotas con la propuesta de precisión de RN-04, sin darla por aprobada.


#### O05.3 — La postcondición debe permitir un reporte sin recomendaciones de IA

**Apartados:** postcondición, alterno sin IA y puntos de derivación de alternos y excepciones en el flujo principal.

La postcondición promete hallazgos y recomendaciones en toda finalización. Sin embargo, la ficha admite analizar sin IA, de modo que no se puede garantizar una recomendación generada por el modelo en todos los recorridos. También es necesario distinguir una propuesta de código de una recomendación cuya validación realmente se haya completado.

**Ajuste recomendado:** indicar que queda disponible el reporte estático, con explicaciones o recomendaciones cuando existan y con su estado de validación. Enlazar los alternos y excepciones desde la acción donde pueden ocurrir, identificando la pantalla. La cuota agotada debe tratarse al intentar iniciar la acción, no como una condición de éxito.


### CU-06 — `CU-06-ortiz.md`

**Ficha revisada:** [CU-06-ortiz.md corregida][cu06-ficha], rama `feat/documentacion/ortiz-sprint3`.

**Correcciones reconocidas:** esta versión ya sigue la estructura de la plantilla, sustituye los errores pendientes por E1/E2 con textos concretos, define seis pasos sin numeración duplicada y agrega las reglas de severidad y validación. Las observaciones siguientes corresponden exclusivamente a la versión corregida.

#### O06.1 — Corregir dos detalles de identificación

**Apartados:** encabezado «ACTIVIDAD» y ruta de entrega.

La ruta escrita en la ficha usa `cu-o6-ortiz.md`, con letra «o», mientras el nombre real es `CU-06-ortiz.md`, con cero. Esto puede dificultar localizar el archivo o copiar la ruta. El encabezado también tiene un asterisco adicional: `***ACTIVIDAD:**`.

**Ajuste recomendado:** usar `docs/insumos/sprint-03/cu-v2/CU-06-ortiz.md` y escribir `**ACTIVIDAD:**`. Son ajustes editoriales; la tabla de la ficha corregida sí cumple la estructura.


#### O06.2 — Explicar cómo termina el recorrido sin hallazgos y dónde continúa tras un error

**Apartados:** alterno [A] sin hallazgos, excepciones E1/E2 y flujo principal de consulta del tablero y detalle.

El alterno sin hallazgos es válido, pero falta enlazarlo desde la presentación del tablero. En ese recorrido no existe un hallazgo que seleccionar, por lo que los pasos de detalle no deberían ejecutarse. Debe indicarse que los conteos quedan en cero y que el caso termina con la lista vacía.

E1 y E2 ya están enlazados desde el flujo principal y tienen mensajes, pero no indican qué puede hacer el usuario después. «Regresar a la lista» también es ambiguo: podría referirse a los proyectos o a los hallazgos.

**Ajuste recomendado:** enlazar [A] desde la presentación del tablero; indicar el destino tras cada error, por ejemplo, Lista de proyectos para E1 y permanencia en el tablero para E2, según el recorrido acordado. Precisar que la consulta del detalle ocurre en **Pantalla 3: Tablero de hallazgos** y que el regreso es a la lista de hallazgos.


#### O06.3 — Los mensajes propuestos requieren corroboración cuando se implemente el tablero

**Apartados:** mensajes del alterno y excepciones; pantalla/mockup y alcance documentado fuera de la ficha.

La ficha identifica los mensajes como «propuestos», lo que describe correctamente su estado. El recorrido coincide con el diseño del tablero, pero no se encontró evidencia de implementación del autor ni una ruta funcional del tablero en las versiones consultadas. RF-25 está previsto para Sprint 9.

No se considera defecto que una función futura aún no esté programada. La limitación es que todavía no se puede confirmar que sus mensajes y acciones coincidan con una pantalla funcional.

**Seguimiento:** registrar el alcance en la evidencia del autor o el commit, fuera de la ficha, y corroborar los mensajes visibles cuando se implemente el tablero.


#### O06.4 — Relacionar la autorización de acceso y el origen de la información del detalle

**Apartados:** precondiciones, RF/RN y presentación de explicación, diff y validación.

RF-25, RN-02, RN-03, RN-06, RNF-03 y RNF-08 son pertinentes. Falta RN-05: tener una sesión no autoriza a consultar cualquier proyecto, y la precondición debe restringir el acceso a los proyectos autorizados.

La expresión «cuando corresponda» es adecuada para explicación, diff y validación porque esos datos no existen necesariamente en todos los hallazgos. Conviene relacionar sus casos de origen para que el tablero no parezca generarlos por sí mismo ni confunda la explicación de IA con el detector estático.

**Ajuste recomendado:** añadir RN-05 y relacionar RF-24 y CU-13/CU-14/CU-16. Mantener la presentación condicional y la identificación del origen [IA] y del estado de validación.


### CU-09 — `CU-09-martinez.md`

**Ficha revisada:** `CU-09-martinez.md`, versión de `develop`. Sigue la tabla de siete campos y separa expresamente la planeación de la ficha.

#### O09.1 — El efecto de configurar cero depende del parámetro que se modifique

**Apartados:** alterno B y selección de parámetros en el flujo principal.

El alterno afirma que con cero nadie podrá usar IA y que podrá continuar el análisis estático. Sin embargo, el flujo permite cambiar cuota de análisis, cuota de consultas y tope de tokens, además de tamaño. Cero consultas o tokens puede impedir IA; cero análisis impide iniciar análisis. Sin identificar el parámetro, el alterno promete una continuidad que puede contradecir la configuración.

**Ajuste recomendado:** limitar B al parámetro correspondiente y describir su efecto. Distinguir la cuota diaria de consultas del tope de tokens y de la cuota de análisis.


#### O09.2 — La cuota agotada del desarrollador no es una excepción del administrador al configurar

**Apartados:** excepción E3 y efectos de la configuración en CU-12/CU-13.

E3 describe a un desarrollador que ya agotó su cuota al intentar usar IA. Esa situación ocurre al consultar o procesar, no durante el recorrido del administrador para guardar parámetros. Colocarla como excepción de CU-09 mezcla dos actores y dos acciones distintas.

Además, su mensaje no coincide con «Llegaste al límite de hoy; intenta mañana.», usado por el contrato y la ruta de procesamiento de contexto.

**Ajuste recomendado:** registrar ese efecto fuera de la ficha de configuración o en las fichas CU-12/CU-13. Alinear allí el mensaje visible con la implementación; si la interfaz amplía el texto, corroborar esa traducción.


#### O09.3 — El soporte de cuotas existe; la pantalla administrativa sigue siendo futura

**Apartados:** alcance de Sprint 3 separado de la ficha, flujo de administración y RF/RN.

La ficha ya declara fuera de su tabla que Sprint 3 no incluye administración por pantalla. Esa separación es correcta. A08 y sus pruebas respaldan aceptación, cuota y registro, pero no demuestran una pantalla que guarde umbrales, aplique cambios sin afectar consultas en curso o muestre conteos de aceptaciones.

RF-28, RN-04, RN-09 y RNF-05 son pertinentes, aunque la separación de dos cuotas aparece como propuesta de precisión, no como una aprobación que pueda presumirse.

**Seguimiento:** conservar la distinción entre soporte actual y administración futura, y resolver la propuesta de cuotas con los documentos del proyecto antes de afirmar que esa configuración ya está implementada.


### CU-12 — `CU-12-vera.md`

**Ficha revisada:** `CU-12-vera.md`, versión de `develop`; también se consultó el ajuste de `docs/vera-s3-ajuste-cu12`. Sigue la estructura de la plantilla.

#### O12.1 — La comparación de frases ya tiene una corrección remota pendiente de integrar

**Apartados:** flujo principal de comprobación de la frase de origen.

La ficha de `develop` dice que se ignoran espacios, mayúsculas y acentos. El procesador solo normaliza espacios; sus pruebas rechazan un cambio de mayúscula. Esto importa porque una frase que la ficha daría por válida puede ser descartada por el programa.

La versión de la rama `docs/vera-s3-ajuste-cu12` ya precisa «sin distinguir espacios repetidos». La diferencia permanece en `develop`, pero está corregida en esa versión remota.

**Ajuste recomendado:** integrar la corrección existente y mantener el criterio literal del prompt. No se requiere volver a corregir la versión remota que ya coincide.


#### O12.2 — La pantalla de revisión existe, pero aceptación, procesamiento y guardado todavía están simulados

**Apartados:** aceptación del envío a IA, procesamiento del contexto, postcondición de elementos guardados y regreso a la carga.

La interfaz permite revisar, editar y aceptar elementos, pero las acciones de aceptación y revocación solo cambian el estado local y tienen pendientes sus llamadas a la API. El procesamiento muestra elementos simulados; el guardado espera un tiempo y muestra el resultado sin enviar una petición. Por eso, completar la pantalla no acredita que se haya registrado la aceptación, consultado al proveedor o guardado la lista en el proyecto.

El endpoint provisional de elementos almacena en memoria y no verifica la propiedad del proyecto. Una sesión autenticada no basta para cumplir RN-05: también debe comprobarse que el usuario puede acceder a ese proyecto. Tampoco se corroboró el regreso a la pantalla de carga descrito en la ficha.

**Ajuste recomendado:** conectar las acciones con sus rutas reales, persistir la lista ligada al proyecto y verificar autorización por proyecto. Mostrar éxito solo tras la respuesta satisfactoria y completar el regreso previsto. Registrar la simulación actual en la evidencia del autor.


#### O12.3 — Acordar los mensajes que realmente verá el usuario en cada excepción

**Apartados:** excepciones por falta de aceptación, cuota agotada, contexto no guardado y respuesta inválida o fallo del proveedor.

Los mensajes de la ficha, la API y la interfaz no coinciden. La ruta usa «Para usar la IA primero acepta el envío al proveedor.», «Llegaste al límite de hoy; intenta mañana.», «Primero guarda el contexto del proyecto.» y «El modelo devolvió una respuesta que no se pudo usar; intenta de nuevo más tarde.». Para un fallo externo utiliza el mensaje común del contrato. La pantalla simulada tiene otros avisos.

Esto no demuestra que deba mostrarse siempre el texto interno de la API, pero sí que todavía falta acordar o implementar su traducción. La ficha debe documentar el mensaje visible del recorrido integrado.

**Ajuste recomendado:** definir para cada excepción su condición, texto visible y acción posterior. Corroborar esos textos cuando se conecte la pantalla, antes de presentarlos como implementados.


#### O12.4 — Distinguir la cuota diaria del límite de tokens por consulta o por análisis

**Apartados:** RF/RN, precondiciones, excepción E2 y control previo a consultar IA.

La fila de requisitos omite RN-05, utilizado por el acceso al proyecto, y RN-04, relacionado con la cuota diaria. El flujo también combina cuota de consultas con tope de consumo. La ruta verifica la cuota diaria y el procesador limita la salida por consulta; eso no demuestra que use el presupuesto compartido de tokens por análisis de `ExplanationService`.

Son controles distintos: uno cuenta consultas y otro limita consumo. Afirmar que todos están cubiertos puede hacer que se dé por implementado un bloqueo que no está acreditado en este recorrido.

**Ajuste recomendado:** añadir RN-04 y RN-05, precisar cuál límite se verifica en cada acción y registrar fuera de la ficha qué falta para el presupuesto por análisis. No atribuir a RF-32 el control de `LLM_MAX_TOKENS_POR_ANALISIS` sin evidencia de integración.

#### O12.5 — El resultado visible debe distinguir elementos aceptados y descartados

**Apartados:** presentación del resultado filtrado, etiqueta [IA], conteo de descartados y pantalla de revisión.

La ficha promete etiqueta [IA] y número de elementos descartados. La API devuelve advertencias individuales, pero no un campo específico de conteo. La interfaz muestra cuántos elementos fueron aceptados por el usuario; no muestra el conteo de descartados del procesador ni una etiqueta individual [IA]. Aceptados y descartados representan momentos y decisiones diferentes, por lo que un conteo no sustituye al otro.

**Ajuste recomendado:** definir cómo se obtiene y muestra el número de descartados y cómo se identifica el origen IA. Indicar que la revisión y edición ocurren en **Revisión del contexto procesado**. Para las acciones internas, mencionar la pantalla donde permanece el usuario, sin inventar una pantalla por cada operación.


### CU-13 — `CU-13-santiago.md`

**Ficha revisada:** [CU-13-santiago.md][cu13-ficha], rama `docs/santiago-s3`.

#### O13.1 — Corregir el requisito de explicación y completar los participantes de apoyo

**Apartados:** RF/RN y actor(es).

La ficha asigna RF-32 a la explicación con IA, pero RF-32 corresponde al procesamiento del contexto. La explicación se relaciona con RF-21; RF-24 ayuda a identificar su origen y estado. Usar el requisito equivocado rompe la trazabilidad entre la función descrita y lo que se debe comprobar.

La fila de actores solo menciona al Desarrollador, aunque el recorrido consulta al proveedor y el UML relaciona CU-13 con Motor y Proveedor.

**Ajuste recomendado:** sustituir RF-32 por RF-21 y relacionar RF-24. Conservar RN-09/RNF-12, añadir RNF-05 para consumo y RN-08 para contexto opcional, y precisar RN-04 según la propuesta de cuotas. Incorporar los participantes de apoyo coherentes con el diagrama.


#### O13.2 — Validar la respuesta antes de mostrarla y conservar el contexto de negocio relevante

**Apartados:** envío al proveedor, recepción de la explicación y excepción de respuesta inválida.

El flujo pasa de recibir a mostrar la explicación sin detallar la validación del esquema, la identidad del hallazgo, el máximo de 120 palabras ni las referencias al contexto. Esos controles están previstos en los contratos y en la v1. Omitirlos puede hacer parecer aceptable una respuesta que corresponde a otro hallazgo o incumple el formato.

El envío solo menciona código y regla; falta el contexto de negocio revisado cuando sea relevante. Sin él, la explicación puede perder la relación con las reglas de negocio que originaron el hallazgo.

**Ajuste recomendado:** incorporar la validación antes de mostrar, enviar el contexto pertinente y definir el rechazo de respuestas inválidas. Mantener visible el hallazgo estático si la IA falla o su respuesta se descarta.


#### O13.3 — Identificar las pantallas y separar la planeación de la ficha

**Apartados:** flujo principal, alcance de Sprint 3 y cambios respecto a la v1.

La tabla de siete campos sí corresponde a la plantilla. Falta indicar en los pasos dónde permanece el usuario y desde qué acción se activan A1/A2 y E1/E2/E3. Las secciones de alcance y cambios de v1 también siguen dentro de la ficha, aunque el formato actualizado las separa.

La afirmación «La v1 se conserva» necesita revisarse porque la validación y el contexto señalados en O13.2 ya no están explícitos en el flujo.

**Ajuste recomendado:** identificar **Pantalla 3: Tablero de hallazgos** y **detalle del hallazgo**, enlazar alternos y excepciones y trasladar la planeación a la evidencia del autor o a una sección separada. Describir los cambios de v1 de acuerdo con el contenido final.


#### O13.4 — Cerrar el panel no demuestra que se cancele una consulta ya enviada

**Apartados:** alterno A2 de cierre, mensajes de excepciones y alcance de implementación.

La capa de proveedor existe, pero no se corroboró el recorrido completo en una pantalla funcional de explicación de hallazgos reales. La ficha declara que esa integración será en Sprint 4. Sus mensajes deben tratarse como especificados hasta comprobarlos; el de cuota, además, difiere del contrato. El contrato de explicación también señala pendiente el ajuste de aceptación por proyecto.

Cerrar un panel interrumpe la visualización, pero no acredita que se detenga la petición al proveedor ni que se libere cuota. Si ya se envió, puede haber consumo aunque el usuario deje de ver el resultado.

**Ajuste recomendado:** precisar qué cancela A2. Si solo cierra la vista, conservar registro y consumo cuando la petición ya fue enviada. Registrar el alcance futuro fuera de la ficha y comprobar mensajes y aceptación por proyecto al integrar el recorrido.


## Estado de la revisión

| Subactividad | Evidencia | Estado al corte |
|---|---|---|
| A28.1 | Tabla de nueve casos y contraste de plantilla, implementación y RF/RN con fuentes | Ocho fichas revisadas; CU-04 pendiente de recepción. No se declara revisada una ficha inexistente. |
| A28.2 | Observaciones O01, O02, O03, O04, O05, O06, O09, O12 y O13, con el nombre exacto del archivo | Registro realizado para los nueve casos; CU-04 conserva una observación de ausencia. |

Las correcciones sugeridas corresponden a los autores de las fichas y a los responsables de su implementación. Este archivo no modifica las fichas. Para cerrar la revisión de las nueve, falta recibir CU-04, revisar su contenido y confirmar las versiones que se integren después del corte. No se asigna un porcentaje global de aprobación de fichas: disponibilidad, formato y funcionamiento son resultados distintos.
