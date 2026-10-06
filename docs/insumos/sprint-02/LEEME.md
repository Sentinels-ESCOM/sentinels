# Insumos del Sprint 2 — `docs/insumos/sprint-02/`

**Aquí entrega cada integrante sus insumos del Sprint 2**, un commit por archivo: el commit es tu
evidencia. Si esa semana no puedes usar git, mándaselo a Fer por WhatsApp y él lo sube (se anota quién
y por qué).

**Fecha límite: sábado 3 de octubre, 20:00.** Excepciones: **SP2-A07 y SP2-A12, jueves 1 de octubre a las
20:00** (sin ellos no hay qué desplegar el sábado); **las explicaciones esperadas de SP2-A21, también el
jueves 1-oct 20:00** (tienen que existir antes de que el modelo conteste); SP2-A18 tiene su propia fecha (abajo). Lo que llegue
después entra como «recibido fuera de fecha» y la revisión del domingo puede no cubrirlo. Lo que no
llegue se reporta en 0 %. La maestra lo dijo el 29-sep: *«prefiero ver un 0 % en una asignación que un
100 % que no es real»*. Si no llegas al 100 %, entrega lo que tengas y escribe qué falta y por qué.

## Lo que cambió en este sprint

La maestra pidió dos cosas en la revisión del 29-sep: **(1)** que la parte de IA empiece **desde este
sprint** (antes empezaba en el Sprint 6) y **(2)** que los requerimientos de IA digan exactamente qué
hace la IA y cómo se mide. La lista cerrada de reglas (RF-07 a RF-18) quedó **aprobada tal cual**. La
especificación nueva está en la sección «Capa de inteligencia artificial y validación» del borrador del
documento del Sprint 2 (Fer lo comparte en PDF): léela antes de empezar si tu actividad es de IA.

**Qué es la IA en Sentinels:** un modelo de lenguaje de un proveedor externo (por ahora **Gemini Flash,
capa gratuita**), consultado por API desde `api/`. No entrenamos un modelo. El modelo **no decide si hay
un defecto** (eso lo hacen las reglas); explica, propone cambios, genera pruebas y resume, y todo lo que
devuelve es JSON que se valida antes de mostrarse.

## Reglas de esta carpeta (lo que aprendimos en el Sprint 1)

1. **Revisa la ruta antes del commit:** tu archivo va en `docs/insumos/sprint-02/`, no en una carpeta
   `docs/insumos/` repetida adentro.
2. **Ni boletas ni datos personales** en ningún archivo del repo. **Ni llaves ni contraseñas:** la llave
   del modelo de IA (`LLM_API_KEY`) vive solo en tu `.env` local (que git ignora) o en las variables del
   servidor; nunca en un commit, una captura ni un mensaje del grupo.
3. **La llave del modelo esta semana:** Mau y Sergio usan cada uno una llave **gratuita propia** de Google AI
   Studio (sin tarjeta, sin activar pago) y **solo con el código sintético del corpus**, nunca con código de
   otra persona. La llave del servidor la crea Valois con Fer (SP2-A14). Nadie activa un plan de pago.
4. **Una rama por actividad de código** (`feat/<subequipo>/<tema>`), con solicitud de integración a
   `develop`. Integran Fer o Yorch.
5. **Si revisas algo, escribe el nombre exacto del archivo que revisaste** (nombre y fecha u hora).
6. **Una redacción cuenta cuando su texto está en el documento**: escríbela para que se pueda pegar tal
   cual (en español, sin «yo», con los ids de los requerimientos).

## Qué entrega cada quien

Usa **exactamente** este nombre de archivo. La última columna es lo que se revisa.

| Id | Quién | Archivo o lugar | Se da por hecho cuando… |
|---|---|---|---|
| SP2-A01 | María Fernanda | `olivares-casos-de-uso.md` (diagrama en Mermaid o imagen en `olivares-casos-de-uso/`) | **un solo diagrama** con los 6 actores y los 17 casos CU-01…CU-17 de la lista de abajo (el proveedor del modelo participa en CU-12…CU-17); **una ficha por caso** de CU-01…CU-11: actor, precondición, flujo principal, flujos alternos, postcondición y RF que cubre |
| SP2-A17 | Mary | `flores-casos-de-uso-ia.md` | fichas de CU-12…CU-17 con el mismo formato que A01, y en cada una: qué recibe y qué devuelve el modelo (tabla de pasos de la sección de IA) y qué pasa si el modelo no responde (RNF-12) |
| SP2-A02 | Maybe | carpeta `ortiz-mockups/` | 3 pantallas en media fidelidad (lista de proyectos, subir código y contexto, tablero de hallazgos) a partir de los wireframes de Diego, con color, tipografía y textos reales en español; una línea por elemento |
| SP2-A22 | Maybe | `ortiz-marco-ia.md` | ≥ 6 referencias en APA 7 sobre modelos de lenguaje, agentes, alucinación, inyección de instrucciones (p. ej. OWASP Top 10 para aplicaciones con LLM) y evaluación de modelos; tabla concepto → fuente → RF/RNF |
| SP2-A03 | Sergio | `docs/decisiones/ADR-0002-despliegue.md` y `ADR-0003-entorno-aislado.md` (en `docs/decisiones/`) | plantilla `ADR-0000` completa, con **Comprobación** y **Evidencia**; parten de `sprint-01/valois-despliegue.md` y `sprint-01/santiago-sandbox.md` |
| SP2-A09 | Sergio | `vera-prompt-explicacion-v0.md`, `vera-esquema-explicacion.json` y carpeta `vera-explicaciones-v0/` | instrucciones v0 con el código delimitado como dato; esquema JSON (ver «Esquema provisional»); una respuesta del modelo por cada uno de los 5 archivos con defecto del `corpus-v0` (el hallazgo de entrada es el de la corrida de ruff/bandit del 27-sep o uno escrito a mano con archivo, línea y regla), validada contra el esquema, con el comando y su resultado. **Las respuestas se suben después del commit de Mary con las explicaciones esperadas (jueves)** |
| SP2-A08 | Mau | rama `feat/nucleo/ia-proveedor`, código en `api/app/ia/` + `santiago-ia-proveedor.md` | interfaz de proveedor con un proveedor **simulado** y uno de **Gemini**; la respuesta se valida contra el esquema; con tope de tokens 0 no consulta y avisa; con el proveedor simulado sin responder (tiempo agotado) devuelve un aviso sin romperse (RNF-12); `pytest` verde **sin llave y sin red**; en el `.md`, la salida de pytest y una consulta real (sin la llave) |
| SP2-A10 | Mau | `docs/decisiones/ADR-0005-proveedor-llm.md` | proveedor, modelo y tope por análisis decididos, con una prueba comparativa: ≥ 2 modelos gratuitos × 5 hallazgos del corpus (formato válido sí/no, tiempo), temperatura 0; los límites de la capa gratuita (peticiones por minuto y por día) y cuántas consultas gasta un análisis; incluye el resultado de la encuesta del equipo |
| SP2-A12 | Jess | rama `feat/plataforma/api-esqueleto`, código en `api/` + `toribio-api-v0-1.yaml` | **jueves 1-oct 20:00**: FastAPI (Python 3.12) con `GET /health` → 200; `pytest` verde; `requirements.txt` y comandos en `api/LEEME.md`; OpenAPI v0.1 con los puntos de la capa de IA (procesar contexto, explicación de un hallazgo) |
| SP2-A05 | **Yorch** (reasignada el 2-oct desde Jess, a petición suya) | archivo SQL en `supabase/migrations/` + `mendoza-auth.md` | en Supabase PRUEBAS: registro con correo y contraseña, tabla `proyectos` con RLS por dueño; prueba con dos cuentas (una no ve los proyectos de la otra), captura **sin correos reales** |
| SP2-A04 | Valois | `valois-despliegue-s2.md` | la web (Vercel) y `/health` del servicio responden por **HTTPS**; una petición por HTTP se redirige; cuenta de Vercel con el Gmail del equipo (la contraseña, solo a Fer); capturas |
| SP2-A14 | Valois | `docs/entornos.md` y `.env.example` (en la raíz) | nombres de todas las variables (incluidas `LLM_API_KEY`, `LLM_PROVEEDOR`, `LLM_MODELO`, `LLM_MAX_TOKENS_POR_ANALISIS`) **sin valores**; la llave del modelo cargada solo en el servidor desplegado; búsqueda de secretos en el repo con 0 resultados y un caso de control que sí se detecta |
| SP2-A07 | Yorch | rama `feat/plataforma/web-scaffold`, código en `web/` | **jueves 1-oct 20:00**: Next.js 15 + TypeScript + Tailwind v4 + ESLint; página de inicio con el nombre del proyecto; salida de `npm run lint` y `npm run build` con 0 errores en la solicitud de integración |
| SP2-A13 | Yorch | `.github/workflows/ci.yml` | en cada solicitud a `develop` corren lint y build de `web/` y `pytest` de `api/`, **sin recoger el corpus** (`--ignore` de su carpeta: son archivos con código peligroso a propósito); una solicitud de prueba sale en verde y otra con un error a propósito sale en rojo (liga a las dos) |
| SP2-A15 | Diego | tablero de GitHub Projects (liga en `docs/convenciones.md`) | vista «Sprint 2» con SP2-A01…A24, responsable y estado real al sábado |
| SP2-A16 | Diego | carpeta `gonzalez-wireframes-ia/` | 3 wireframes: detalle del hallazgo con su explicación de IA, la etiqueta `[estático]`/`[IA]` y su estado; revisión del contexto procesado (cada elemento con su frase de origen; editar o aceptar); aviso antes de enviar el código al proveedor (RN-09) |
| SP2-A19 | Francisco Javier | `santiago-illoldi-revision-rf-ia.md` | sobre la sección de IA del **borrador del 29-sep** (di el nombre del archivo): por cada uno de RF-19, 21, 22, 23, 24, 32, 33, 34, RNF-16, 17, RN-09 y 10, ≥ 1 observación (¿se puede medir?, ¿duplica a otro?, ¿falta algo?) o «sin observaciones» |
| SP2-A20 | Francisco Javier | `santiago-illoldi-trazabilidad-v1.md` | matriz con RF-01…RF-34, RNF-01…RNF-17 y RN-01…RN-10 × actor × sprint **de la planeación nueva**; lista de requerimientos sin sprint y de sprints sin requerimientos |
| SP2-A21 | Mary | `flores-aceptacion-ia-v0.md` | **jueves 1-oct 20:00, primero:** conjunto de evaluación v0: para los 5 archivos con defecto del `corpus-v0`, la explicación esperada escrita a mano (≤ 120 palabras), **antes** de que Sergio consulte al modelo, y un contexto de prueba con una regla de negocio relacionada y otra que no lo está. **Sábado:** escenarios de aceptación de RF-21, 22, 23, 24, 32, 33 y 34 (qué se abre, qué se hace, qué se ve) |
| SP2-A18 | María Fernanda | `olivares-revision-sprint2.md` | Fer comparte el borrador el **domingo 4-oct**; entregas el **lunes 5-oct a las 18:00** (el documento se cierra esa noche con tu revisión): nombre exacto del archivo revisado y ≥ 1 hallazgo o «sin hallazgos» por sección |
| SP2-A24 | Sergio | tu línea en `docs/equipo.md` | un commit tuyo (pendiente de SP1-A22) |
| SP2-A24 | los 11 | Teams | tu reporte individual del Sprint 2, subido por ti antes del martes 6-oct 07:00. El domingo te llega en **.docx editable**; **pega tú las capturas de pantalla de lo que hiciste** (al menos una por actividad, con una línea de qué muestra; sin contraseñas, llaves ni correos) y súbelo en PDF |

Fer (SP2-A06, A11 y A23) no entrega aquí: su evidencia es el documento.

## Casos de uso (lista provisional para que A01 y A17 no choquen)

María Fernanda puede reorganizar el diagrama; si cambia un número, avisa el mismo día a Mary. Una vez
publicados, los números no se cambian.

| CU | Caso | RF | Ficha |
|---|---|---|---|
| CU-01 | Registrarse, iniciar sesión y recuperar contraseña | RF-01, RF-30 | A01 |
| CU-02 | Gestionar proyectos (crear, borrar) | RF-02, RF-29 | A01 |
| CU-03 | Cargar código (zip, GitHub, pegado) | RF-03, RF-04, RF-05 | A01 |
| CU-04 | Adjuntar contexto en lenguaje natural | RF-06 | A01 |
| CU-05 | Lanzar un análisis | RF-07…RF-18 | A01 |
| CU-06 | Consultar el tablero y el detalle de un hallazgo | RF-25 | A01 |
| CU-07 | Exportar el reporte | RF-26 | A01 |
| CU-08 | Comparar dos análisis | RF-27 | A01 |
| CU-09 | Administrar cuotas, reglas y proveedor del modelo | RF-28 | A01 |
| CU-10 | Administrar cuentas | RF-31 | A01 |
| CU-11 | Consultar un reporte compartido (revisor) | sin RF todavía (se decide en este sprint) | A01 |
| CU-12 | Procesar el contexto con IA | RF-32 | A17 |
| CU-13 | Explicar un hallazgo | RF-21, RF-24 | A17 |
| CU-14 | Proponer una corrección u optimización y medir la mejora | RF-19, RF-20, RF-33 | A17 |
| CU-15 | Generar pruebas | RF-22 | A17 |
| CU-16 | Validar una recomendación | RF-23 | A17 |
| CU-17 | Resumir y priorizar el diagnóstico | RF-34 | A17 |

## Esquema provisional de la explicación (para que A08 y A09 coincidan)

Sergio lo afina en A09; Mau lo usa desde el principio y cambia al de Sergio cuando se integre. En el
Sprint 4 se ajusta al formato único de hallazgo (SP4-A03).

```json
{
  "hallazgo_id": "texto",
  "archivo": "texto",
  "linea": 0,
  "regla": "texto",
  "explicacion": "texto en español, máximo 120 palabras",
  "contexto_usado": ["ids de elementos del contexto; puede ir vacía"],
  "advertencias": ["texto; puede ir vacía"]
}
```

## Corte del domingo 4 de octubre (auditoría del coordinador)

Medido contra la columna «Se da por hecho cuando…» de la tabla de arriba, ejecutando el código y leyendo
`origin/develop` = `099be9e` y las ramas de cada quien. El % es el que se puede demostrar el martes (regla de
la profesora: mejor un 0 % real que un 100 % que no lo es). Lo que llegó después del sábado 20:00 se revisó
igual y se marca «tarde». Lo devuelto se puede corregir hasta el **lunes 5 de octubre a las 18:00**: si
llega, el % sube en el documento y en tu reporte individual; si no, pasa al Sprint 3 como arrastre
(SP3-A11…A15, ya con nombre).

| Id | Quién | Commit · hora | A tiempo | % | Veredicto | Qué falta o qué se anotó |
|---|---|---|---|---|---|---|
| SP2-A01 | María Fernanda | — | — | **20 %** | Pendiente | Sube el diagrama (Mermaid o PNG) y las fichas CU-01…CU-11 a docs/insumos/sprint-02/olivares-casos-de-uso.md; el % sube cuando estén en el repo |
| SP2-A02 | Maybe | 3-oct 19:21 | ✅ | **80 %** | Devuelto (fix chico) | En la pantalla 3 un hallazgo (RF-18) aparece con origen [IA]: el modelo no detecta defectos, debe decir [Estático]; el README es copia del de Diego (Sprint 1): una línea por elemento del mockup |
| SP2-A03 | Sergio | 3-oct 20:35–20:36 | ⏰ tarde | **100 %** | Aprobado (36 min fuera de fecha) | Plantilla completa, Comprobación y Evidencia nombrables; parte de los insumos del Sprint 1 |
| SP2-A04 | Valois | 3-oct 22:16 | ⏰ tarde | **80 %** | Aprobado con anotaciones (2 h fuera de fecha) | Las 7 capturas que lista el reporte no están en el repo; la redirección HTTP→HTTPS y /health de Render quedan reportadas (las mide Fer con curl) |
| SP2-A05 | Yorch | 3-oct 15:24–15:53 | ✅ | **100 %** | Aprobado con anotaciones | SQL aplicado en un Postgres limpio: RLS activa, 4 políticas por dueño; al desactivar RLS la prueba se pone roja. Falta subir prueba.mjs (sin .env) para que otro la reproduzca |
| SP2-A06 | Fer | — | ✅ | **100 %** | Aprobado | — |
| SP2-A07 | Yorch | integrado en 03a1a98 | ✅ | **100 %** | Aprobado (S005) | — |
| SP2-A08 | Mau | en develop vía 099be9e | ✅ | **100 %** | Aprobado con anotaciones | 33 pruebas verdes desde cero sin llave ni red; ruff limpio; tope 0 no consulta; timeout devuelve aviso sin romper. Pendiente para el Sprint 3: una prueba con una instrucción sembrada dentro del código analizado (RNF-16) |
| SP2-A09 | Sergio | 3-oct 21:21 (directo a develop) | ⏰ tarde | **50 %** | Devuelto (81 min fuera de fecha) | Los 5 JSON pasan su propio esquema pero no el del LEEME ni el de la capa de IA (faltan hallazgo_id, contexto_usado, advertencias); el reporte no trae el comando de validación ni su salida; el script quedó en la raíz del repo y no delimita el código como dato |
| SP2-A10 | Mau | 398d011 (3-oct 21:04) | ✅ | **80 %** | Aprobado con anotaciones | Los números del ADR coinciden con el JSON. Faltan las cifras de RPM/RPD de la capa gratuita y el resultado de la encuesta (el ADR dice, con honestidad, que no hubo encuesta) |
| SP2-A11 | Fer | — | ✅ | **100 %** | Aprobado | — |
| SP2-A12 | Jess | integrado en 9f8437e | ✅ | **100 %** | Aprobado (S005) | — |
| SP2-A13 | Yorch | 3-oct 16:23–16:44 | ✅ | **80 %** | Aprobado con anotaciones | Los tres pasos corren (lint, build, pytest) y la prueba roja falla de verdad; faltan las ligas a las dos corridas de Actions en el PR |
| SP2-A14 | Valois | 3-oct 22:16–22:18 | ⏰ tarde | **50 %** | Devuelto (2 h fuera de fecha) | .env.example no se tocó: faltan LLM_PROVEEDOR, LLM_MODELO, LLM_MAX_TOKENS_POR_ANALISIS (los nombres que lee la API); tres fuentes con tres listas distintas. El coordinador corrige .env.example para que la demo del martes arranque |
| SP2-A15 | Diego | — | — | **0 %** | No verificable al corte | Se actualiza cuando Diego mande una captura de la vista «Sprint 2» con SP2-A01…A24, responsable y estado |
| SP2-A16 | Diego | 3-oct 17:13 | ✅ | **100 %** | Aprobado con anotaciones | Las tres piezas están (consentimiento RN-09, contexto con frase de origen, detalle con [Estático]/[IA] y estado). Anotado: falta la versión del modelo (RF-24) y el conteo de elementos descartados |
| SP2-A17 | Mary | 3-oct 20:35 | ⏰ tarde | **100 %** | Aprobado con anotaciones (35 min fuera de fecha) | 6/6 fichas completas, RF coinciden con la tabla, cada una dice qué recibe y devuelve el modelo y qué pasa si no responde (RNF-12) |
| SP2-A18 | María Fernanda | — | ✅ | **0 %** | En plazo (lunes 18:00) | — |
| SP2-A19 | Francisco | 3-oct 07:44–07:47 | ✅ | **80 %** | Devuelto (fix de una línea) | Cubre los 12 ids con observaciones accionables (RF-19 ≡ RF-33, ciclo de vida de RN-09, RF-34 ∩ RNF-16); no nombra el archivo revisado, que es lo que pide la regla 5 del LEEME |
| SP2-A20 | Francisco | 3-oct 08:22–08:24 | ✅ | **50 %** | Devuelto | La tabla trae los 61 ids (34/17/10) sin duplicados; pero la sección «Requerimientos sin sprint» describe RF-32…RF-34, RNF-16/17 y RN-09/10 como cosas que no son (p. ej. RF-34 «historial de conversación») y contradice su propia tabla; los sprints de la IA siguen siendo los de la planeación vieja (RF-21 en el 6) |
| SP2-A21 | Mary | 3-oct 19:58 | ⏰ tarde | **100 %** | Aprobado con anotaciones (la parte del jueves llegó el sábado) | Las 5 explicaciones describen el defecto real con la línea exacta; el contexto trae una regla relacionada y otra que no; su commit es anterior a las respuestas de Sergio (orden correcto). Fecha de la cabecera equivocada (2026-10-26) |
| SP2-A22 | Maybe | 3-oct 19:58 | ✅ | **80 %** | Devuelto (fix de 15 min) | 8 referencias con autor, año, título y DOI/URL sobre los 5 temas pedidos; la tabla concepto → fuente no trae la columna de RF/RNF que pedía la fila (cero ids en el archivo) y el cuerpo no cita las fuentes |
| SP2-A23 | Fer | — | ✅ | **80 %** | En curso | — |
| SP2-A24 | los 11 | 2-oct 21:38 (Sergio) | ✅ | **50 %** | Parcial (la mitad se mide el martes) | — |

**Promedio del sprint: 74 %** (1780/24). Integrado a `develop` el 4-oct: SP2-A05, SP2-A13 (`ci.yml`), SP2-A04/A14
(`docs/entornos.md`); la capa de IA de SP2-A08 ya estaba en `develop` desde el 3-oct. **No se integra:**
`feat/plataforma/ci-prueba-roja` (es evidencia, no código) ni `feat/nucleo/estandarizacion-reportes` (ver
«Carpetas reservadas» en `docs/convenciones.md`; se reubica a `herramientas/` sin datos de avance dentro).

## Corte final del lunes 5 de octubre (19:00, después del plazo de gracia de las 18:00)

Medido sobre `origin/develop` = `06d09bb`. Solo cambian estas filas; las demás quedan como en el corte del
domingo. Es el % que lleva el documento entregado en Teams y la presentación del martes.

| Id | Quién | Commit · hora | % | Veredicto | Nota |
|---|---|---|---|---|---|
| SP2-A01 | María Fernanda | `ae79752` · `4ceb3a9` · `06d09bb` · 5-oct 17:43–17:59 | **100 %** | Aprobado (plazo de gracia) | Diagrama con 6 actores y 17 casos; fichas CU-01…CU-11 |
| SP2-A04 | Valois | `b69191e` · `a20fa30` · 5-oct 16:45 | **100 %** | Aprobado | Las 7 capturas ya están en el repo |
| SP2-A10 | Mau | `69b7a8d` (rama `feat/nucleo/ia-proveedor`) | **100 %** | Aprobado | Encuesta del 4-oct confirmada por Fer; falta corregir el conteo del ADR (la captura muestra 5 👍) |
| SP2-A14 | Valois | `243b4d8` · `a20fa30` · 5-oct 16:41–16:45 | **100 %** | Aprobado (plazo de gracia) | Una sola lista de variables; aclarar si `LLM_API_KEY` ya existe en Render |
| SP2-A15 | Diego | — | **100 %** | Aprobado | Vista «Sprint 2» verificada por Fer en GitHub (5-oct 19:10) |
| SP2-A18 | María Fernanda | `4ceb3a9` · `06d09bb` · 5-oct 17:53–17:59 | **100 %** | Aprobado | Archivo revisado nombrado; 5 de 5 secciones |
| SP2-A19 | Francisco | `2780155` · 5-oct 14:23 | **100 %** | Aprobado (plazo de gracia) | Nombra el borrador revisado |
| SP2-A20 | Francisco | `dbdd5ab` · 5-oct 14:25 | **100 %** | Aprobado (plazo de gracia) | Sprints de la planeación nueva |
| SP2-A22 | Maybe | `89ae4a2` · 3-oct 19:58 | **100 %** | Aprobado | El criterio de RF/RNF no se le pidió en el mensaje (error de la indicación, no suyo) |
| SP2-A23 | Fer | — | **80 %** | Aprobado | Sube al 100 % al quedar en Teams |

**Sin cambio, pasan al Sprint 3 con nombre:** SP2-A02 (80 %) → **SP3-A14** Maybe · SP2-A09 (50 %) → **SP3-A12** Sergio.
SP2-A13 queda en 80 % (faltan las ligas de las dos corridas): entra al Sprint 3 dentro de SP3-A34 (Yorch).

**Promedio final del Sprint 2: 93 %** (2240/24). En el reporte individual, SP2-A24 cuenta 100 % al subirlo
(decisión de Fer, 5-oct 19:25); el documento del equipo conserva lo medido al corte (A23 80 %, A24 50 %).
**Revisión del martes 6-oct:** asistieron 11 de 11 y los 11 subieron su reporte (Fer). ⚠️ En clase se dijo
«95 %»; el número del documento es **93 %**: la cifra que se dice en clase es siempre la del documento.

Nadie edita el documento del sprint directamente: lo ensambla el coordinador con estos insumos, para
que tenga una sola voz.
