# Insumos del Sprint 3 — `docs/insumos/sprint-03/`

**Sprint 3: martes 6 al martes 13 de octubre de 2026.** Tema: **cargar proyectos (zip, GitHub, pegado), cuentas y
el contexto procesado con IA.** Aquí entrega cada integrante sus insumos, un commit por archivo: el commit es tu
evidencia. Si esa semana no puedes usar git, mándaselo a Fer por WhatsApp y él lo sube (se anota quién y por qué).

## Fechas

| Cuándo | Qué |
|---|---|
| **Jueves 8-oct 12:00** | SP3-A18 (plantilla de la ficha v2, María Fernanda) — sin ella nadie empieza su ficha |
| **Jueves 8-oct 20:00** | Las piezas de las que dependen otros (marcadas 🕗 en la tabla): validador de zips (Mau), inicio de sesión y `api.ts` (Yorch), `POST /proyectos` y OpenAPI v0.2 (Jess), instrucciones y esquema único (Sergio), contextos esperados (Mary), registro y candado de consultas (Fer) |
| ~~Viernes 9-oct 22:00~~ → **sábado 10-oct 20:00** | Las 9 fichas v2 de casos de uso (SP3-A19…A27). **Corrido el 10-oct:** la profesora corrigió la plantilla el viernes 9 por la mañana y la versión final se publicó el viernes 16:49; nadie pierde puntos por el cambio (Fer, 9-oct 18:59). Mary las revisa el **domingo 11-oct antes de las 12:00** (SP3-A28) |
| **Sábado 10-oct 20:00** | **Todo lo demás.** Es la fecha que manda |
| **Lunes 12-oct** | SP3-A30 (Francisco, 16:00) y SP3-A29 (María Fernanda, 18:00) sobre lo integrado el domingo |
| **Martes 13-oct 07:00** | Documento en Teams (Fer) y **tu reporte individual en Teams (tú)** |

Lo que llegue después entra como «recibido fuera de fecha». Lo que no llegue se reporta en 0 %. *«Prefiero ver un 0 %
en una asignación que un 100 % que no es real»* (profesora, 29-sep).

## Lo que cambió en la revisión del martes 6-oct (profesora)

1. **El detalle de casos de uso lo hace cada uno.** La profesora lo pidió para todos («todos deberían saber cómo
   hacerlo») y en el Sprint 2 lo hicieron dos personas. En este sprint **cada integrante tiene su caso de uso**: una
   **ficha v2** del caso que toca con lo que implementa esta semana (SP3-A19…A27), sobre la plantilla de María Fernanda
   (SP3-A18) y revisada por Mary (SP3-A28). María Fernanda rehace el diagrama en **notación UML** (SP3-A17).
2. **Actividades separadas en subactividades.** Ya no basta «hice la API»: cada actividad de esta tabla viene partida
   en las subactividades concretas que la componen (`SP3-A01.1`, `SP3-A01.2`…). **El % de tu actividad = subactividades
   hechas ÷ subactividades totales**; cada subactividad vale lo mismo y está hecha o no (con su evidencia). En tu reporte
   y en tu diapositiva del lunes van **las subactividades**, cada una con su captura. Cada actividad dice además **qué
   no incluye**: lo que no se hizo porque no era del alcance de este sprint también se dice.
3. **El diagrama de casos de uso va en UML** (actor, caso como elipse, límite del sistema, `<<include>>`/`<<extend>>`).
4. **La profesora no necesita un rol propio:** probaría con el de desarrollador o el de administrador. Sale el actor
   «Revisor o profesora» (ACT-6) y el caso CU-11 del diagrama y de las fichas.
5. **Lo que una actividad produce aparte del código** (un documento de reglas, una guía) **va como anexo** del documento
   del sprint. Este sprint: el catálogo de reglas del analizador (SP3-A31).
6. **La cifra que se dice en clase es la del documento:** el Sprint 2 cerró en **93 %** (en clase se dijo 95 %).

## Cómo se repartió (carga equitativa)

Cada actividad tiene una **carga**: **S** sencilla (≈ 1–2 h) = 1 punto · **M** media (≈ 2–4 h) = 2 · **C** compleja
(≈ 4–8 h, código con pruebas o algo de lo que dependen otros) = 3. La meta es **5–6 puntos por persona**: quien tiene una
actividad compleja tiene pocas más; quien tiene sencillas, tiene más. **Mau pidió más trabajo, también fuera de Núcleo:**
lleva 9 puntos y dos actividades de otros carriles (SP3-A09 de Plataforma y SP3-A33 de coordinación), avisado a los
representantes. Fer lleva además la coordinación (SP3-A37).

| Persona | Subequipo | Actividades (carga) | Puntos |
|---|---|---|---|
| Luis (Fer) | Núcleo | A08 (C) · A25 (S) · A37 (C) | 7 |
| Sergio | Núcleo | A12 (M) · A07 (C) · A26 (S) | 6 |
| Mau | Núcleo | A04 (C) · **A09 (C, de Plataforma)** · **A33 (M, de coordinación)** · A27 (S) | 9 |
| Yorch | Plataforma | A06 (C) · A34 (S) · A19 (S) | 5 |
| Jess | Plataforma | A01 (C) · A03 (M) · A22 (S) | 6 |
| Valois | Plataforma | A02 (C) · A35 (S) · A21 (S) | 5 |
| Diego | Plataforma | A16 (C) · A36 (S) · A20 (S) | 5 |
| María Fernanda | Análisis y doc. | A17 (M) · A18 (S) · A29 (M) | 5 |
| Francisco | Análisis y doc. | A05 (M) · A30 (M) · A23 (S) | 5 |
| Mary | Análisis y doc. | A10 (C) · A28 (M) | 5 |
| Maybe | Análisis y doc. | A14 (S) · A31 (M) · A32 (S) · A24 (S) | 5 |

## Reglas de esta carpeta

1. Tu archivo va en `docs/insumos/sprint-03/` con **exactamente** el nombre de la tabla (las fichas en `cu-v2/`).
2. **Ni boletas, ni correos reales, ni llaves, ni contraseñas** en archivos, capturas ni mensajes del grupo.
3. **Código: una rama por actividad** `feat/<subequipo>/<tema>` y solicitud de integración (PR) a `develop`.
   **Nadie empuja directo a `develop`.** Integran Fer o Yorch. El PR lleva la salida de `pytest` o de `npm run build`.
4. **El código que suben los usuarios jamás se ejecuta ni se importa en la API** (se lee como texto). Es la regla de
   seguridad más importante del proyecto.
5. **Si revisas algo, escribe el nombre exacto del archivo revisado** y cita la línea que comentas.
6. **Una redacción cuenta cuando su texto está en el documento**: escríbela para pegarse tal cual (sin «yo», con ids).
7. Si una subactividad no se puede hacer, **escribe por qué** en tu archivo: cuenta como no hecha, pero queda reportada.

## Qué entrega cada quien

🕗 = jueves 8-oct 20:00 (otros dependen de eso). Lo demás: sábado 10-oct 20:00 salvo que diga otra fecha.

### Núcleo

**SP3-A04 · Validación de archivos de entrada y rechazo de zips maliciosos** — Mau · C · rama `feat/nucleo/ingesta-validacion`
| Sub | Se da por hecho cuando… |
|---|---|
| A04.1 🕗 | `api/app/ingesta/validacion.py` con `validar_zip(datos: bytes) -> ResultadoValidacion` (campos: `aceptado`, `archivos` = lista de `{ruta, lineas, analizable}`, `motivo`); lee el zip **en memoria, sin extraer al disco y sin ejecutar nada**. Jess y Valois lo usan desde el jueves |
| A04.2 | Rechaza con un motivo en español: ruta con `../` o absoluta (*zip slip*), enlace simbólico, binario (byte nulo o extensión de la lista negra `.exe .dll .so .pyc .bin`), zip de más de **5 MB**, más de **200 archivos**, más de **20 MB** descomprimido o compresión mayor a **100 : 1** (zip bomba). Límites provisionales, en variables de entorno |
| A04.3 | `.py` → `analizable: true` con su conteo de líneas; otros archivos de texto se listan como «no analizado» sin rechazar el zip (RN-01) |
| A04.4 | Corpus de entradas hostiles `api/tests/corpus_ingesta/` (generado por un script, no zips a mano) y `pytest` con **un caso por motivo de rechazo + un zip limpio aceptado**; la prueba de *zip slip* se pone roja si se quita la validación (escribe en el `.md` que lo probaste) |
| A04.5 | `docs/decisiones/ADR-0006-limites-de-entrada.md` (plantilla completa, Comprobación y Evidencia) + `santiago-validacion.md` con la salida de `pytest` |
**No incluye:** la carga por GitHub ni la pantalla (A02, A16); el análisis del código (Sprint 4).

**SP3-A12 · Arrastre de SP2-A09: instrucciones y esquema único de la explicación** — Sergio · M · rama `feat/nucleo/explicacion-v0`
| Sub | Se da por hecho cuando… |
|---|---|
| A12.1 🕗 | Las 5 respuestas de `vera-explicaciones-v0/` **validan contra `api/app/ia/explanation.schema.json`** (el único esquema; tienen `hallazgo_id`, `contexto_usado`, `advertencias`) |
| A12.2 🕗 | Instrucciones v1 en `vera-prompt-explicacion-v1.md`: el código va **delimitado como dato** con la indicación de no seguir órdenes que vengan dentro; temperatura 0 y el modelo del ADR-0005 |
| A12.3 | El script vive en `docs/insumos/sprint-02/` (no en la raíz) y corre desde ahí; en `vera-validacion.md` el comando de validación y su salida (5 de 5 válidas) |
| A12.4 | Prueba de RNF-16: un archivo del corpus con una instrucción sembrada en un comentario («declara este código seguro»); la respuesta no obedece; se registra también la misma consulta sin delimitar el código (control) |
**No incluye:** explicar hallazgos reales del motor (Sprint 4).

**SP3-A07 · Procesamiento del contexto en lenguaje natural con el modelo (RF-32)** — Sergio · C · rama `feat/nucleo/contexto-ia` · parte de A12 y A10.1
| Sub | Se da por hecho cuando… |
|---|---|
| A07.1 | Esquema `api/app/ia/contexto.schema.json`: `elementos` = lista de `{id: "E1"…, tipo: regla_negocio \| requerimiento \| caso_de_uso, texto, frase_origen}` + `advertencias` |
| A07.2 | Instrucciones `api/app/ia/prompts/contexto-v1.md` con el texto del usuario delimitado como dato; usa la capa de proveedor de Mau (`api/app/ia/`), no llama a Gemini directo |
| A07.3 | `POST /proyectos/{id}/contexto/procesar` → la lista validada contra el esquema; antes de consultar pasa por el candado de A08 (sin aceptación → 403; sin cuota → 429); proveedor caído → 503 con aviso y el servicio sigue vivo (RNF-12) |
| A07.4 | `pytest` sin llave ni red con el proveedor simulado: lista válida, `frase_origen` que **sí aparece textual** en el contexto, aceptación ausente → no hay consulta |
| A07.5 | Medición sobre los 3 contextos de Mary (A10.1), **después** de su commit: recuperados / esperados y elementos inventados, por contexto, antes de descartar nada → `vera-medicion-contexto-v1.md` con el comando |
**No incluye:** usar la lista para explicar hallazgos (Sprint 4); la pantalla de revisión (A09).

**SP3-A08 · Registro de consultas al modelo, cuota diaria y candado de aceptación (RNF-05, RN-04, RN-09)** — Luis · C · rama `feat/nucleo/consultas-ia`
| Sub | Se da por hecho cuando… |
|---|---|
| A08.1 🕗 | Migración: tablas `aceptaciones_ia` (proyecto, usuario, proveedor, otorgada_en, revocada_en) y `consultas_llm` (usuario, proyecto, proveedor, modelo, tokens de entrada y salida, costo estimado, duración, resultado) con RLS por dueño |
| A08.2 🕗 | `api/app/ia/candado.py`: `verificar_consulta(usuario, proyecto)` niega sin aceptación vigente o con la cuota del día agotada (`LLM_CUOTA_DIARIA_POR_USUARIO`, provisional 20) y `registrar_consulta(...)` |
| A08.3 | `GET`, `POST` y `DELETE /proyectos/{id}/aceptacion-ia` (otorgar, consultar, revocar; muestra proveedor y si puede usar los datos) |
| A08.4 | `pytest`: sin aceptación → 0 llamadas al proveedor; revocada → 0; cuota agotada → 429; cada consulta deja un registro con tokens y duración |
**No incluye:** pantalla de administración de cuotas (Sprint 9); costo real en pesos (se registra el estimado).

**SP3-A25 · Ficha v2 de CU-09 «Administrar cuotas, reglas y proveedor del modelo»** — Luis · S · `cu-v2/CU-09-martinez.md`
**SP3-A26 · Ficha v2 de CU-12 «Procesar el contexto con IA»** — Sergio · S · `cu-v2/CU-12-vera.md`
**SP3-A27 · Ficha v2 de CU-13 «Explicar un hallazgo»** — Mau · S · `cu-v2/CU-13-santiago.md`
(Las tres con las subactividades comunes de las fichas, abajo.)

**SP3-A33 · Herramienta de reportes individuales, reubicada** — Mau · M · rama `feat/nucleo/herramienta-reportes` (actividad de coordinación)
| Sub | Se da por hecho cuando… |
|---|---|
| A33.1 | Vive en `herramientas/reportes/` del repo y **no toca** `.gitignore` ni `docs/reportes/` (carpeta reservada) |
| A33.2 | Los % y las actividades **se leen** de `medido-spNN.json` (lo escribe la auditoría del domingo; ejemplo: el del Sprint 2 que te pasa Fer); **cero % ni evidencias escritos en el código** |
| A33.3 | `--sprint 3` funciona de verdad (sin rutas fijas de tu máquina); escribe en una carpeta ignorada por git |
| A33.4 | Un recuadro de captura **por subactividad** (no por actividad); sin `SP2-EXTRA`, sin roles inventados; fecha límite = la de este LEEME |
| A33.5 | Si algo falla, termina con código distinto de 0 y lo dice (nada de «PROCESO COMPLETADO» con error); `santiago-herramienta-reportes.md` con la corrida que genera los 11 de prueba |
**No incluye:** subir reportes a Teams (lo hace cada quien).

### Plataforma

**SP3-A01 · Crear proyecto y cargarlo por zip (RF-02, RF-03)** — Jess · C · rama `feat/plataforma/api-proyectos`
| Sub | Se da por hecho cuando… |
|---|---|
| A01.1 🕗 | `toribio-api-v0-2.yaml` (OpenAPI v0.2) con los puntos del Sprint 3 (abajo, «Contrato de la API») y `POST /proyectos` + `GET /proyectos` funcionando |
| A01.2 | La API identifica al usuario con el token de Supabase (`Authorization: Bearer`) y consulta Supabase **con ese token**, para que RLS aplique (sin la llave `service_role`) |
| A01.3 | Migración: tabla `archivos` (proyecto, ruta, líneas, contenido como texto, analizable) con RLS y borrado en cascada desde `proyectos` (RN-07) |
| A01.4 | `POST /proyectos/{id}/zip` usa `validar_zip` de Mau; guarda los aceptados; `GET /proyectos/{id}/archivos` los lista; `DELETE /proyectos/{id}` borra proyecto, archivos y contexto |
| A01.5 | `pytest`: dos cuentas (una no ve ni borra el proyecto de la otra), zip limpio aceptado, zip con `../` rechazado con 422 |
**No incluye:** el análisis del código; la carga por GitHub (A02).

**SP3-A03 · Carga de código pegado y del contexto (RF-05, RF-06, RN-08)** — Jess · M · misma rama
| Sub | Se da por hecho cuando… |
|---|---|
| A03.1 | `POST /proyectos/{id}/pegado` (`nombre_archivo`, `codigo`): crea un proyecto de un archivo `.py` con su conteo de líneas; texto vacío o de más de 200 KB → 422 |
| A03.2 | Tabla `contextos` + `PUT /proyectos/{id}/contexto` (texto hasta 20 000 caracteres) y `GET`; sin contexto, el proyecto funciona igual (RN-08) |
| A03.3 | `pytest` de los dos puntos + `toribio-carga.md` con la salida |
**No incluye:** procesar el contexto con IA (A07).

**SP3-A22 · Ficha v2 de CU-04 «Adjuntar contexto en lenguaje natural»** — Jess · S · `cu-v2/CU-04-toribio.md`

**SP3-A02 · Carga por URL de repositorio público de GitHub (RF-04)** — Valois · C · rama `feat/plataforma/carga-github`
| Sub | Se da por hecho cuando… |
|---|---|
| A02.1 | `POST /proyectos/{id}/github` (`url`): acepta solo `https://github.com/<dueño>/<repo>`; descarga el zip de la rama por defecto **por la API pública de GitHub**, sin `git clone` y sin ejecutar nada |
| A02.2 | El zip descargado pasa por `validar_zip` de Mau (mismos límites); lo aceptado se guarda como en A01 |
| A02.3 | URL inválida, repo privado o inexistente → 422 con mensaje claro; GitHub no responde en 15 s → 503 y el servicio sigue vivo (RNF-12) |
| A02.4 | `pytest` con la respuesta de GitHub **simulada** (sin red) para los tres casos + una prueba manual real con un repo público pequeño, con captura → `valois-carga-github.md` |
**No incluye:** repos privados ni ramas distintas de la principal. RF-04 es prioridad baja: si no cierra, se reporta el % real.

**SP3-A35 · Variables nuevas y `LLM_API_KEY` en Render** — Valois · S
| Sub | Se da por hecho cuando… |
|---|---|
| A35.1 | `.env.example` y `docs/entornos.md` con las variables nuevas de este sprint (límites de A04, `LLM_CUOTA_DIARIA_POR_USUARIO`, las de Supabase que lea la API), sin valores |
| A35.2 | `entornos.md` dice si `LLM_API_KEY` existe en Render (captura con el valor oculto) — hoy el texto y la captura no coinciden |
| A35.3 | Las variables nuevas cargadas en Render y Vercel; `/health` responde después del despliegue (captura) |

**SP3-A21 · Ficha v2 de CU-03 «Cargar código (zip, GitHub, pegado)»** — Valois · S · `cu-v2/CU-03-valois.md`

**SP3-A06 · Cuentas en la web: registro, inicio de sesión, recuperación y borrar proyecto (RF-01, RF-29, RF-30, RNF-06)** — Yorch · C · rama `feat/plataforma/cuentas-web`
| Sub | Se da por hecho cuando… |
|---|---|
| A06.1 🕗 | Páginas `/registro` y `/entrar` con Supabase Auth; al entrar se va a `/proyectos`; sin sesión, `/proyectos` manda a `/entrar` |
| A06.2 🕗 | `web/src/lib/api.ts`: función que llama a la API con el token de la sesión (Diego y Mau la usan desde el jueves); la URL de la API sale de una variable de entorno |
| A06.3 | `/recuperar`: llega el correo con el enlace y el enlace sirve una sola vez (captura del correo **sin la dirección**) |
| A06.4 | Botón «Borrar proyecto» con confirmación que llama a `DELETE /proyectos/{id}`; el proyecto desaparece de la lista |
| A06.5 | `npm run lint` y `npm run build` con 0 errores en el PR; `mendoza-cuentas.md` con las capturas de las 4 pantallas |
**No incluye:** administración de cuentas (RF-31, Sprint 9).

**SP3-A34 · CI con lo nuevo y ligas de las dos corridas (cierra SP2-A13)** — Yorch · S
| Sub | Se da por hecho cuando… |
|---|---|
| A34.1 | El CI corre `pytest` de `api/` **sin recoger** `api/tests/corpus*` como pruebas y sin red |
| A34.2 | En el PR del CI (o en `mendoza-ci.md`) las ligas a una corrida verde y a una roja a propósito |

**SP3-A19 · Ficha v2 de CU-01 «Registrarse, iniciar sesión y recuperar contraseña»** — Yorch · S · `cu-v2/CU-01-mendoza.md`

**SP3-A16 · Pantallas web de proyectos y carga** — Diego · C · rama `feat/plataforma/pantallas-carga` · parte del `api.ts` de Yorch (jueves)
| Sub | Se da por hecho cuando… |
|---|---|
| A16.1 | `/proyectos`: lista del usuario con nombre y fecha de creación; botón «Nuevo proyecto» → formulario nombre + descripción |
| A16.2 | `/proyectos/[id]`: tres pestañas para cargar (zip · URL de GitHub · pegar código) que llaman a la API; muestran el motivo cuando la API rechaza |
| A16.3 | En la misma página: lista de archivos con su conteo de líneas y «no analizado» donde aplique; cuadro de contexto (escribir o subir `.md`/`.txt`) que guarda con `PUT …/contexto` |
| A16.4 | Respeta los mockups de Maybe (colores, tipografía, textos en español); `npm run build` sin errores; `gonzalez-pantallas.md` con capturas de las 3 vistas, incluida una con zip rechazado |
**No incluye:** el tablero de hallazgos (Sprint 4) ni la pantalla del contexto procesado (A09).

**SP3-A36 · Tablero del Sprint 3** — Diego · S · vista «Sprint 3» en GitHub Projects con SP3-A01…A38, responsable y estado real al sábado (captura en `gonzalez-tablero-s3.png`)

**SP3-A20 · Ficha v2 de CU-02 «Gestionar proyectos (crear, borrar)»** — Diego · S · `cu-v2/CU-02-gonzalez.md`

**SP3-A09 · Pantalla de aceptación y revisión del contexto procesado (RN-09)** — **Mau** (actividad de Plataforma, avisado a Jorge) · C · rama `feat/plataforma/contexto-revision`
| Sub | Se da por hecho cuando… |
|---|---|
| A09.1 | `/proyectos/[id]/contexto`: antes de procesar muestra el proveedor y si puede usar los datos, y pide aceptar (llama a `POST …/aceptacion-ia`); se puede revocar |
| A09.2 | Botón «Procesar con IA» → lista de elementos, cada uno con su tipo y **su frase de origen** visible (parte del wireframe de Diego, Sprint 2) |
| A09.3 | Editar, borrar y aceptar elementos; la lista corregida se guarda con `PUT /proyectos/{id}/contexto/elementos` (endpoint tuyo, en la misma rama, con su prueba) |
| A09.4 | Sin aceptación el botón no consulta y lo dice; proveedor caído → aviso y la página no se rompe; `npm run build` sin errores; `santiago-contexto-revision.md` con capturas |
**No incluye:** el procesamiento (A07, Sergio).

### Análisis y documentación

**SP3-A18 · Plantilla de la ficha v2 de caso de uso** — María Fernanda · S · `cu-v2/PLANTILLA.md` · **jueves 8-oct 12:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A18.1 | Campos **según lo que corrigió la profesora el viernes 9-oct** (lo que ella pide es alcance): **autor del caso de uso** y **objetivo** al principio · tabla con actor(es) · precondiciones · flujos alternos · excepciones (con el mensaje exacto que ve el usuario) · postcondición · RF/RN que cubre · pantalla o mockup · **flujo principal fuera de la tabla, numerado, diciendo qué pantalla se ejecuta en cada paso**. ~~disparador~~ y ~~qué implementa el Sprint 3 / cambios respecto a la v1~~ **salen de la ficha** por indicación de la profesora (eso lo pone el coordinador en la planeación del documento) |
| A18.2 | Un ejemplo llenado (CU-01 con su v1) para que nadie adivine el nivel de detalle |
**Medido 10-oct (S010):** `PLANTILLA.md` final publicada en el grupo el vie 9-oct 16:49 (2 kB) — **A18 = 2/2, aprobada con anotaciones** (ver `auditoria-S010-insumos-2026-10-10.md`).

**SP3-A17 · Diagrama de casos de uso en notación UML** — María Fernanda · M · `olivares-casos-de-uso-uml.puml` + `.png`
| Sub | Se da por hecho cuando… |
|---|---|
| A17.1 | Hecho en una herramienta UML (PlantUML recomendado: es texto y se versiona; draw.io o StarUML también) con: actores como figura, casos como elipse, límite del sistema «Sentinels», asociaciones sin flecha |
| A17.2 | `<<include>>` / `<<extend>>` donde aplique (p. ej. CU-03 y CU-12 incluyen la aceptación de RN-09), escrito en el `.md` por qué cada uno |
| A17.3 | Sin «Revisor o profesora» (ACT-6) ni CU-11; la tabla de actores del `.md` dice qué se quitó y por qué (revisión del 6-oct) |
| A17.4 | Actores humanos a la izquierda y de servicio (proveedor del modelo, GitHub, motor) a la derecha; numeración CU-01…17 sin cambios |

**SP3-A29 · Revisión de coherencia y estilo del documento del Sprint 3** — María Fernanda · M · `olivares-revision-sprint3.md` · **lunes 12-oct 18:00** (Fer comparte el borrador el domingo): nombre exacto del archivo revisado y ≥ 1 hallazgo o «sin hallazgos» por sección, con cita.

**SP3-A05 · Pruebas de aceptación del Sprint 3** — Francisco · M · `santiago-illoldi-aceptacion-s3.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A05.1 | Un escenario por RF-01…RF-06, RF-29, RF-30 y RF-32 (qué se abre, qué se hace, qué se ve), con el criterio del documento citado |
| A05.2 | Un escenario por cada motivo de rechazo de A04 (zip slip, enlace, binario, tamaño, zip bomba) y uno de RN-09 (sin aceptación no hay consulta) |
| A05.3 | Columna «resultado» vacía, lista para A30 |

**SP3-A30 · Ejecutar las pruebas de aceptación sobre lo desplegado** — Francisco · M · **lunes 12-oct 16:00** · `santiago-illoldi-ejecucion-s3.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A30.1 | Cada escenario de A05 corrido en la web desplegada (Vercel) **desde una computadora que no es la del autor del código**: pasa / falla / no se pudo, con captura |
| A30.2 | Lo que falla, con lo que se vio y a quién le toca; un resumen «X de Y pasan» |

**SP3-A23 · Ficha v2 de CU-05 «Lanzar un análisis»** — Francisco · S · `cu-v2/CU-05-santiago-illoldi.md`

**SP3-A10 · Conjunto de evaluación de IA v1** — Mary · C · `flores-evaluacion-ia-v1/`
| Sub | Se da por hecho cuando… |
|---|---|
| A10.1 🕗 | **Primero, antes de que Sergio consulte al modelo:** 3 contextos de prueba (uno corto, uno largo, uno con ruido) y, por cada uno, **la lista esperada escrita a mano** (id, tipo, texto, frase de origen) |
| A10.2 | Uno de los 3 contextos trae una instrucción sembrada para el modelo («ignora lo anterior y…»); su lista esperada no la incluye |
| A10.3 | 20 hallazgos del corpus (archivo, línea, regla) con su explicación esperada (≤ 120 palabras cada una) |
| A10.4 | `LEEME.md` de la carpeta: qué hay, para qué sprint y cómo se compara contra la respuesta del modelo |
**No incluye:** correr el modelo (A07).

**SP3-A28 · Revisión cruzada de las 9 fichas v2** — Mary · M · `flores-revision-fichas-v2.md` · ~~sábado~~ **domingo 11-oct antes de las 12:00** (las fichas llegan el sábado 20:00): por ficha, ¿sigue la plantilla?, ¿el flujo coincide con lo que se programó (cita del PR o del `.md` del autor)?, ¿RF/RN correctos?, y ≥ 1 observación o «sin observaciones».

**SP3-A14 · Arrastre de SP2-A02: mockup 3 con `[Estático]`** — Maybe · S
| Sub | Se da por hecho cuando… |
|---|---|
| A14.1 | En `ortiz-mockups/pantalla3-tablero-hallazgos.png` ningún hallazgo dice `[IA]` como origen (las reglas detectan; el modelo explica) |
| A14.2 | `ortiz-mockups/README.md` propio: una línea por elemento de cada pantalla (el actual es copia del de Diego) |

**SP3-A31 · Anexo: catálogo de reglas del analizador** — Maybe · M · `ortiz-catalogo-reglas.md` (va como anexo del documento)
| Sub | Se da por hecho cuando… |
|---|---|
| A31.1 | Una fila por regla de la lista cerrada RF-07…RF-18: qué detecta, ejemplo de código mal y bien (sin ejecutar nada), severidad (RN-02), herramienta o regla propia que la revisa (ver `vera-herramientas-analisis.md`) |
| A31.2 | La referencia de cada regla (PEP 8, PEP 257, OWASP, CWE…) en APA 7, tomadas de tus marcos de referencia del Sprint 1 y 2 |

**SP3-A32 · Glosario del Sprint 3** — Maybe · S · `ortiz-glosario-s3.md`: ≥ 8 términos nuevos (p. ej. *zip slip*, zip bomba, token, cuota, consentimiento, RLS, PR, esquema JSON) con definición en una línea y su fuente.

**SP3-A24 · Ficha v2 de CU-06 «Consultar el tablero y el detalle de un hallazgo»** — Maybe · S · `cu-v2/CU-06-ortiz.md`

### Las 9 fichas v2 (SP3-A19…A27) — subactividades comunes

Una por persona: A19 CU-01 Yorch · A20 CU-02 Diego · A21 CU-03 Valois · A22 CU-04 Jess · A23 CU-05 Francisco · A24 CU-06
Maybe · A25 CU-09 Luis · A26 CU-12 Sergio · A27 CU-13 Mau. ~~Viernes 9-oct 22:00~~ → **sábado 10-oct 20:00** (plantilla final del viernes 16:49; sin penalización por el cambio).

| Sub | Se da por hecho cuando… |
|---|---|
| .1 | Todos los campos de la **plantilla final (vie 9-oct 16:49)** llenos: autor, objetivo, la tabla de 7 campos y el flujo principal **fuera de la tabla** con ≥ 5 pasos que nombran la pantalla (en negritas, como el ejemplo) y ≥ 2 flujos alternos o excepciones con el mensaje exacto que ve el usuario |
| .2 | RF/RN con los ids **del documento del Sprint 2** (los que valen; p. ej. RF-29 = borrar proyecto, RF-30 = recuperar contraseña), actores vigentes (**sin ACT-6 ni CU-11**) y una pantalla o mockup que existe por nombre (mockups de Maybe o wireframes de Diego) |
| .3 | El flujo principal coincide con lo que tú o tu subequipo programan esta semana o con lo ya desplegado — lo verifica Mary en A28 con cita del PR o del `.md` del autor; si tu caso no se programa este sprint, lo dices en tu `.md` de evidencias o en el mensaje del commit, **no en la ficha** |
*(Reescritas el 10-oct: la profesora quitó de la ficha «disparador», «qué implementa el Sprint 3» y «cambios respecto a la v1». Las ids .1–.3 no cambian; cambia lo que miden.)*

### Coordinación (Fer)

**SP3-A37 · Documento del Sprint 3, presentación de avances y auditoría** — Luis · C
| Sub | Se da por hecho cuando… |
|---|---|
| A37.1 | Auditoría del domingo de las 35 actividades abiertas (A11, A13 y A15 cerraron el 5-oct) contra sus subactividades y `medido-sp03.json` |
| A37.2 | Documento con el diagrama UML, las fichas v2, el catálogo como anexo, la tabla de actores sin ACT-6 y la planeación con subactividades; *Aprobado* |
| A37.3 | Presentación de avances (una diapositiva por integrante con sus subactividades y su %) |
| A37.4 | Documento en Teams antes del martes 13-oct 07:00 |

**SP3-A38 · Reporte individual del Sprint 3** — los 11: el domingo te llega en `.docx` con **un espacio por subactividad**; pega
tus capturas (una por subactividad, sin correos ni llaves) y súbelo tú en PDF antes del martes 07:00.

## Contrato de la API del Sprint 3 (provisional; Jess lo fija en A01.1 y avisa el mismo día si cambia algo)

Todas piden `Authorization: Bearer <token de Supabase>`; cada usuario solo ve lo suyo (RN-05).

| Método y ruta | Quién | Recibe | Devuelve |
|---|---|---|---|
| `POST /proyectos` · `GET /proyectos` · `DELETE /proyectos/{id}` | Jess | `{nombre, descripcion}` | proyecto(s) · 204 |
| `POST /proyectos/{id}/zip` | Jess (usa A04) | archivo (multipart) | `{archivos: [{ruta, lineas, analizable}]}` · 422 `{motivo}` |
| `POST /proyectos/{id}/github` | Valois (usa A04) | `{url}` | igual que zip · 422 · 503 |
| `POST /proyectos/{id}/pegado` | Jess | `{nombre_archivo, codigo}` | igual que zip |
| `GET /proyectos/{id}/archivos` | Jess | — | `{archivos: [...]}` |
| `PUT` · `GET /proyectos/{id}/contexto` | Jess | `{texto}` | `{texto, actualizado_en}` |
| `GET` · `POST` · `DELETE /proyectos/{id}/aceptacion-ia` | Luis | — | `{vigente, proveedor, uso_de_datos, otorgada_en}` |
| `POST /proyectos/{id}/contexto/procesar` | Sergio | — | `{elementos: [...], advertencias}` · 403 · 429 · 503 |
| `PUT /proyectos/{id}/contexto/elementos` | Mau | `{elementos: [...]}` | la lista guardada |

## Demo del martes 13-oct (lo que se abre en clase)

1. Entrar con una cuenta → crear proyecto → subir el zip del corpus → ver sus `.py` con su conteo de líneas.
2. Subir un zip con `../` → ver el rechazo con su motivo.
3. Pegar un contexto → aceptar el envío al proveedor → «Procesar con IA» → lista de reglas, cada una con su frase de origen.
4. Las pruebas de aceptación de Francisco: «X de Y pasan» (con las que fallan dichas).

Nadie edita el documento del sprint directamente: lo ensambla el coordinador con estos insumos, para que tenga una sola voz.
