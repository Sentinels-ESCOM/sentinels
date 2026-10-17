# Insumos del Sprint 4 — `docs/insumos/sprint-04/`

**Sprint 4: martes 13 al martes 20 de octubre de 2026.** Tema: **el motor de buenas prácticas (RF-07…RF-12), el
tablero de hallazgos y la explicación de cada hallazgo con IA.** Antes de eso, **los arrastres del Sprint 3**: las
pantallas de proyectos, el correo de las cuentas y la integración de lo que quedó fuera de `develop`. Aquí entrega cada
integrante sus insumos, un commit por archivo: el commit es tu evidencia. Si esa semana no puedes usar git, mándaselo a
Luis por WhatsApp y él lo sube (se anota quién y por qué).

> **Versión 2.1 · viernes 16-oct (S015).** Solo dos cosas, sin cambiar ninguna tarea ni id: (1) en este documento
> **«Luis» es Luis Fernando Martínez González (líder)**; antes decía «Fer» y en el grupo «Fer» es María Fernanda. (2) Regla
> acordada en la reunión del 16-oct: **si no puedes terminar una subactividad porque dependes de algo que no llegó, escríbelo
> en tu `.md` antes del corte («no se pudo porque…»)**: la causa queda registrada y se le carga a quien no entregó; el % se
> sigue calculando igual (hechas ÷ totales), como pide la profesora.
>
> **Versión 2 · miércoles 14-oct (S014).** Recalibrado con la revisión del Sprint 3 de hoy. Los ids no cambian (R11); lo
> nuevo lleva id nuevo. **Qué cambió y para quién:**
> - **Todos:** reunión del equipo completo el **viernes 16-oct 18:00 por Google Meet** (20–30 min) y registro de reuniones
>   (la profesora lo pidió hoy). Tu **% de asistencia** sale de ese registro (SP4-A35). Nada de clases `dark:` en las pantallas.
> - **Luis:** SP4-A36 nueva — la estrategia para validar lo que dice la IA (la profesora lo pidió hoy). SP4-A23 incluye el modo oscuro.
> - **María Fernanda:** SP4-A37 nueva — el registro de reuniones del sprint. SP4-A26.2 cambia: la profesora no pidió nada del diagrama.
> - **Juan José:** SP4-A14 — la contraseña de aplicación la generas y la tecleas tú en Supabase.
> - **Jorge:** SP4-A17.5 nueva — la CI corre también cuando algo entra a `develop`.
> - **Jorge, Juan José, Diego, Hannia:** el orden de integración y la regla de `globals.css` (sección «Orden de integración»).

## Fechas

| Cuándo | Qué |
|---|---|
| **Jueves 15-oct 20:00** | Las piezas de las que dependen otros (🕗 en la tabla): formato de hallazgo y contrato v0.3 (Jess), corpus v1 etiquetado (Mary), firma del motor (Sergio), sistema de diseño integrado en `develop` (Luis), correo de las cuentas en Supabase (Valois), pantallas de proyectos integradas (Diego) |
| **Viernes 16-oct 18:00** | **Reunión del equipo completo por Google Meet** (20–30 min): qué llegó el jueves, qué bloquea, % real. Convoca Luis; la registra María Fernanda (SP4-A37) |
| **Sábado 17-oct 20:00** | **Todo lo demás.** Es la fecha que manda |
| **Lunes 19-oct** | SP4-A29 (Francisco, 16:00) sobre lo desplegado y SP4-A27 (María Fernanda, 18:00) sobre el borrador |
| **Martes 20-oct 07:00** | Documento en Teams (Luis), con el registro de reuniones y la estrategia de validación, y **tu reporte individual en Teams (tú)**, con tu **% de asistencia** |

Lo que llegue después entra como «recibido fuera de fecha». Lo que no llegue se reporta en 0 %. *«Prefiero ver un 0 %
en una asignación que un 100 % que no es real»* (profesora, 29-sep).

## Lo que cambió para este sprint

1. **Arrastres primero.** Lo que quedó en ✗ al cierre del Sprint 3 vuelve con el nombre de su responsable y con una
   prueba de cierre más chica. Ninguno se reasigna sin avisar.
2. **La integración pasa por la integración continua (CI).** El 12-oct una resolución de conflictos en el editor web
   de GitHub borró 28 funciones de `api/` y `develop` dejó de arrancar. Desde hoy: **un conflicto lo resuelve el autor
   en su rama, en su computadora**, nunca en el editor web; un PR se integra **solo con la CI en verde** (SP4-A17).
3. **El correo de las cuentas.** El correo que trae Supabase envía **2 por hora** y **solo a direcciones del equipo de
   Supabase** (documentación de Supabase, «Auth SMTP», consultada 13-oct). Por eso la cuenta B no se pudo registrar
   (AC-S3-01) y la recuperación no sirve para cualquiera. Se conecta el Gmail del equipo como servidor de correo y la
   confirmación por correo **se queda encendida** (SP4-A14, decisión de Luis del 13-oct).
4. **El enlace de recuperación lleva a `localhost:3000`** (Francisco, captura del 12-oct 20:06). El código manda bien la
   dirección de la web; Supabase la cambia por su «Site URL» cuando la dirección no está en su lista de permitidas.
   Se corrige en la configuración (SP4-A14) y Francisco lo vuelve a correr (SP4-A30).
5. **Sistema de diseño de la web.** Luis lo hace con el coordinador sobre el tema visual del ADR-0007 (SP4-A23);
   Jorge y Hannia lo aplican (SP4-A16, SP4-A31) y Valois y Diego lo usan en sus pantallas.
6. **Teams pide cada sprint** el **análisis de riesgos y el estudio de factibilidad** actualizados (SP4-A28) y el
   **% de asistencia** en tu reporte individual (SP4-A35).
7. **Lo que pidió la profesora el 14-oct** (revisión del Sprint 3, textual en `requerimientos/enunciado-de-la-maestra.md` §6):
   - *«¿Cómo vamos a validar que efectivamente esas recomendaciones son correctas o no?»* — una **estrategia de validación**
     de lo que dice el sistema: los hallazgos por regla, la explicación de la IA y, después, las recomendaciones de mejora
     (SP4-A36, Luis).
   - *«que lo incorporen en su informe, las reuniones… y las asistencias»* — un **registro de reuniones** con fecha, tipo,
     duración y asistentes (SP4-A37, María Fernanda). Solo se registra lo que ocurrió, con su captura.
8. **Modo oscuro.** El sistema de diseño trae modo claro y oscuro (SP4-A23, ADR-0008). Las pantallas **no** escriben clases
   `dark:`: usan los tokens, y el modo oscuro sale solo. Se comprueba con
   `grep -rnE "(^|[[:space:]\"'\`])dark:[a-z]" web/src --include=*.tsx --include=*.ts` → **0 renglones** (medido el 14-oct sobre la rama de A23: 0 en 45 archivos; atrapa `className="dark:bg-…"` y no la clave `dark: "oscuro"` del proveedor de tema).

## Cómo se repartió (carga equitativa)

**S** sencilla (≈ 1–2 h) = 1 punto · **M** media (≈ 2–4 h) = 2 · **C** compleja (≈ 4–8 h, código con pruebas o algo de
lo que dependen otros) = 3. Meta: **5–6 puntos por persona**. Mau sigue como voluntario (8 puntos, una C). Luis lleva
además la coordinación (SP4-A25).

| Persona | Subequipo | Actividades (carga) | Puntos |
|---|---|---|---|
| Luis | Núcleo | A23 (C) · A24 (S) · A25 (C) · A36 (C) | 10 |
| Sergio | Núcleo | A01 (C) · A20 (M) · A06 (S) | 6 |
| Mau | Núcleo | A07 (C) · A10 (M) · A21 (S) · A22 (M) | 8 |
| Yorch | Plataforma | A16 (C) · A17 (M) · A11 (M) | 7 |
| Jess | Plataforma | A03 (M) · A19 (C) · A18 (S) | 6 |
| Valois | Plataforma | A04 (C) · A14 (M) · A15 (S) | 6 |
| Diego | Plataforma | A12 (C) · A13 (M) | 5 |
| María Fernanda | Análisis y doc. | A26 (S) · A27 (M) · A28 (M) · A37 (S) | 6 |
| Francisco | Análisis y doc. | A05 (M) · A29 (M) · A30 (S) | 5 |
| Mary | Análisis y doc. | A02 (C) · A09 (M) | 5 |
| Maybe | Análisis y doc. | A31 (M) · A32 (S) · A33 (S) · A34 (S) | 5 |

**Luis queda en 10 puntos** (A36 la toma él, 14-oct): A23 ya está hecha en su rama (falta integrarla). **SP4-A11 se queda en este sprint** (Luis, 13-oct): la pantalla de detalle del hallazgo la hace Yorch sobre los
componentes de A23 y la lista de A04, y por eso lleva 7 puntos. **No entra en este sprint:** el motor de seguridad (RF-13…RF-17) es del Sprint 5; los umbrales configurables por el administrador
(RF-28), del Sprint 9.

## Reglas de esta carpeta

1. Tu archivo va en `docs/insumos/sprint-04/` con **exactamente** el nombre que dice tu actividad.
2. **Ni boletas, ni correos reales, ni llaves, ni contraseñas** en archivos, capturas ni mensajes del grupo. La contraseña
   de aplicación del Gmail del equipo **la genera y la teclea Valois directo en Supabase**; no se escribe en ningún otro lado.
3. **Código: una rama por actividad** `feat/<subequipo>/<tema>` y PR a `develop`. **Nadie empuja directo a `develop`.**
   Integran Luis o Yorch, **con la CI en verde**. **Un conflicto se resuelve en tu rama y en tu computadora, nunca en el
   editor web de GitHub.** El PR lleva la salida de `pytest` o de `npm run build`.
4. **El código que suben los usuarios jamás se ejecuta ni se importa en la API.** El motor lo **lee**: `ast.parse` y
   `ruff` sobre el texto están permitidos; `import`, `exec`, `eval` y `compile`+`exec` sobre ese código, no.
5. **Toda pantalla nueva dice qué se ve con la API apagada** (mensaje, nunca datos simulados) — S011.
6. **Todo lo que solo una cuenta debe poder hacer lleva su prueba con dos cuentas** (la cuenta B no puede) — S011.
7. **Una redacción cuenta cuando su texto está en el documento**: escríbela para pegarse tal cual (sin «yo», con ids).
8. Si una subactividad no se puede hacer, **escribe por qué** en tu archivo: cuenta como no hecha, pero queda reportada.
9. **`web/src/app/globals.css` no se edita a mano**: se genera desde `design/tokens/` con `npm run tokens` (y
   `npm run contraste` lo verifica). Un color nuevo se pide a Luis y entra al token, no a la pantalla.

## Orden de integración (web)

1. **Primero SP4-A23** (sistema de diseño, rama `feat/plataforma/sistema-diseno`): Luis la integra a `develop` **antes del
   jueves 15-oct 20:00**, con la CI en verde.
2. Después, **cada rama de `web/` se pone al día con `develop` en la computadora de su autor** (`git fetch` + `git merge
   origin/develop` en tu rama; los conflictos se resuelven ahí) antes de abrir o actualizar su PR: Diego (A12), Jorge
   (A16, A11), Mau (A21), Valois (A04).
3. Si tu rama tocó `globals.css`, en el conflicto **te quedas con la versión de `develop`** y vuelves a correr `npm run tokens`.
4. Integran Luis o Yorch, una rama a la vez, con la CI en verde.

## Qué entrega cada quien

🕗 = jueves 15-oct 20:00 (otros dependen de eso). Lo demás: sábado 17-oct 20:00 salvo que diga otra fecha.

### Arrastres del Sprint 3

**SP4-A12 · Arrastre de SP3-A16: pantallas de proyectos y carga integradas** — Diego · C · rama `feat/plataforma/pantallas-carga`
| Sub | Se da por hecho cuando… |
|---|---|
| A12.1 🕗 | La rama está **al día con `develop`** (conflictos resueltos en tu computadora) y su PR pasa la CI; Luis o Yorch la integran |
| A12.2 | `/proyectos` muestra la lista del usuario con nombre y fecha; después de iniciar sesión la web llega a una página que **existe** (hoy da 404) |
| A12.3 | `/proyectos/[id]` muestra los archivos con su conteo de líneas y **lee** el contexto guardado (`GET …/contexto`) además de guardarlo |
| A12.4 | Usa los tokens y los componentes de SP4-A23 (cero colores escritos a mano y cero clases `dark:`, con el grep de «Lo que cambió», punto 8); con la API apagada muestra un mensaje, no datos de ejemplo; `gonzalez-pantallas.md` con capturas de las 3 vistas en **Vercel**, incluida una con zip rechazado |
**No incluye:** el tablero de hallazgos (A04) ni el botón de borrar (A16.1).

**SP4-A13 · Arrastre de SP3-A20.3 y SP3-A36: ficha CU-02 y tablero del Sprint 4** — Diego · M
| Sub | Se da por hecho cuando… |
|---|---|
| A13.1 | En `cu-v2/CU-02-gonzalez.md` las excepciones E2, E4 y el flujo A2 dicen **lo que hace el código integrado** (cita del archivo y la línea) |
| A13.2 | Vista «Sprint 4» en GitHub Projects con **SP4-A01…A37**, responsable y estado real al sábado (captura `gonzalez-tablero-s4.png`) |
**No incluye:** fichas de otros casos de uso.

**SP4-A15 · Arrastre: prueba negativa de la carga por GitHub** — Valois · S · rama `feat/plataforma/carga-github-negativa`
| Sub | Se da por hecho cuando… |
|---|---|
| A15.1 | `pytest`: la cuenta B intenta `POST /proyectos/{id}/github` sobre el proyecto de A → 404 y **0 archivos** nuevos en el proyecto de A |
| A15.2 | En `valois-negativa-github.md`: quitaste el filtro de dueño a propósito, la prueba se puso roja, y lo regresaste (salida de las dos corridas) |
**No incluye:** nuevas validaciones de la carga por GitHub.

**SP4-A18 · Arrastre de SP3-A22.1: ficha CU-04 completa** — Jess · S · `cu-v2/CU-04-toribio.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A18.1 | Todos los campos de la plantilla final llenos (autor, objetivo, tabla, flujo principal fuera de la tabla con ≥ 5 pasos que nombran la pantalla, ≥ 2 alternos o excepciones con el mensaje exacto) |
| A18.2 | Los mensajes de error coinciden con lo que devuelve la API integrada (cita de `api/app/rutas/contexto.py`) |
**No incluye:** cambiar la API.

**SP4-A20 · Arrastre de SP3-A07: el contexto procesado con IA, integrado** — Sergio · M · rama `feat/nucleo/contexto-ia`
| Sub | Se da por hecho cuando… |
|---|---|
| A20.1 | La rama está al día con `develop` y usa la API de proyectos integrada; su PR pasa la CI y se integra |
| A20.2 | La frase de origen se compara **sin distinguir espacios, mayúsculas ni acentos**, como pide RF-32; una prueba con «Éxito» contra «exito» se pone **roja** si quitas la normalización |
| A20.3 | `POST /proyectos/{id}/contexto/procesar` responde en Render (captura de `/docs` con la respuesta) |
**No incluye:** usar la lista de contexto para explicar hallazgos (A07).

**SP4-A21 · Arrastre de SP3-A09: la revisión del contexto, integrada** — Mau · S · rama `feat/plataforma/contexto-revision`
| Sub | Se da por hecho cuando… |
|---|---|
| A21.1 | La rama está al día con `develop` (después de A20) y su PR pasa la CI y se integra |
| A21.2 | `/proyectos/[id]/contexto` funciona en **Vercel** con la cuenta de prueba: aceptar, procesar, editar y guardar (captura de cada paso) |
**No incluye:** cambios de diseño de la pantalla fuera de los tokens.

**SP4-A22 · Arrastre de SP3-A33.2 y .5: la herramienta de reportes lee el JSON real** — Mau · M · rama `feat/nucleo/herramienta-reportes`
| Sub | Se da por hecho cuando… |
|---|---|
| A22.1 | Con `entregables/sprint-03/medido-sp03.json` (te lo pasa Luis) genera **11 reportes**, cada uno con **todas** sus subactividades y su % igual al del JSON |
| A22.2 | Con un JSON roto o una persona sin actividades termina con código distinto de 0 y lo dice; `santiago-herramienta-reportes.md` con las dos corridas (la buena y la que falla) |
**No incluye:** subir los reportes a Teams (lo hace cada quien).

**SP4-A14 · Correo de las cuentas en lo desplegado (RF-01, RF-30)** — Valois · M · tú activas la verificación en dos pasos del Gmail del equipo y tecleas la contraseña de aplicación (Luis te pasa el acceso; los códigos de respaldo se los mandas a Luis por privado)
| Sub | Se da por hecho cuando… |
|---|---|
| A14.1 🕗 | Supabase envía el correo de autenticación por el **Gmail del equipo** (SMTP propio, contraseña de aplicación); captura de la pantalla de SMTP **sin valores** |
| A14.2 🕗 | *URL Configuration*: «Site URL» = la web de Vercel; «Redirect URLs» con la web de Vercel y `http://localhost:3000` (captura) |
| A14.3 | Se borran las cuentas de prueba que no son del equipo (las de `example.com` que creó una prueba del 12-oct): cuántas había y cuántas quedan |
| A14.4 | `docs/decisiones/ADR-0009-correo-de-autenticacion.md` (plantilla completa): por qué SMTP propio y no apagar la confirmación; **Comprobación** = registrar una cuenta que no es del equipo y recuperar su contraseña en Vercel; **Evidencia** = las capturas, sin direcciones |
**No incluye:** cambiar el código de las pantallas de cuentas (A16).

### Núcleo

**SP4-A01 · Reglas de buenas prácticas RF-07 a RF-12** — Sergio · C · rama `feat/nucleo/motor-buenas-practicas`
| Sub | Se da por hecho cuando… |
|---|---|
| A01.1 🕗 | `api/app/motor/` con `analizar(archivos) -> list[Hallazgo]` (formato de A03): recibe `{ruta, contenido}` como **texto**; lo lee con `ast.parse` y `ruff`, **sin importarlo ni ejecutarlo**; la versión de `ruff` queda fija en `requirements.txt` |
| A01.2 | RF-07 (nombres PEP 8), RF-08 (docstrings) y RF-09 (formato: indentación, líneas de más de 99, importaciones y variables sin usar) con las reglas de `ruff`; cada hallazgo dice la regla de origen (p. ej. `ruff N802`) |
| A01.3 | RF-10 (complejidad > 10, función de más de 50 líneas, anidamiento de más de 4), RF-11 (función que nunca se llama en el proyecto, bloque idéntico de 6 líneas o más) y RF-12 (`except:` sin tipo, `except Exception: pass`) con reglas propias sobre el árbol; los umbrales en variables de entorno |
| A01.4 | Una prueba genera la **tabla de detección y falsos positivos por regla** sobre el corpus v1 de Mary (RNF-04): ≥ 90 % de lo sembrado y 0 en el archivo limpio, o el número real si no se alcanza; la tabla en `vera-deteccion-v1.md` con el comando |
| A01.5 | Mutación: apagas una regla a propósito y su fila de la tabla baja (lo escribes en el `.md` con las dos salidas) |
**No incluye:** seguridad (RF-13…RF-17, Sprint 5); cambiar umbrales desde la web (RF-28, Sprint 9).

**SP4-A06 · Tiempo del análisis sobre el proyecto de referencia (RNF-02)** — Sergio · S · `vera-tiempo-analisis.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A06.1 | Tres corridas del análisis sobre el corpus v1 completo **en Render** (por `/docs`), con el tiempo de cada una y el número de archivos y líneas |
| A06.2 | Se dice si cumple «menos de 60 segundos» con el número medido, no con «sí» |
**No incluye:** optimizar el motor; solo se mide.

**SP4-A07 · Explicación de cada hallazgo con el contexto del proyecto (RF-21, RNF-12)** — Mau · C · rama `feat/nucleo/explicacion-hallazgo`
| Sub | Se da por hecho cuando… |
|---|---|
| A07.1 | `POST /proyectos/{id}/hallazgos/{hid}/explicacion` pasa por el candado de A08 (sin aceptación → 403 y 0 llamadas; sin cuota → 429) y usa la capa de proveedor, no Gemini directo |
| A07.2 | La explicación valida contra `explanation.schema.json`, tiene ≤ 120 palabras y cita archivo, línea y regla; si el proyecto tiene elementos de contexto aceptados, los recibe como dato delimitado (RNF-16) |
| A07.3 | Proveedor caído o que tarda → el hallazgo se queda «sin explicación» con un aviso y el servicio sigue atendiendo (RNF-12) |
| A07.4 | `pytest` sin llave ni red con el proveedor simulado: con contexto, sin contexto, sin aceptación, proveedor caído |
| A07.5 | **La demo de IA del sprint:** el mismo hallazgo explicado con y sin contexto, con el modelo real, el nombre y la versión del modelo y los tokens reales de cada consulta → `santiago-explicacion-s4.md` |
**No incluye:** la pantalla de detalle (A11, Yorch).

**SP4-A10 · Tabla de métricas de la IA con un comando (RNF-17)** — Mau · M · `santiago-metricas-ia-v1.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A10.1 | Un solo comando (sobre `app/ia/benchmark.py` u otro) corre el conjunto de Mary `flores-evaluacion-ia-v1/` y escribe la tabla: respuestas con formato válido, citas correctas, uso del contexto, tokens y tiempo, con modelo y versión |
| A10.2 | Se mide **antes de descartar nada** (RNF-17) y el `.md` trae el comando y su salida |
| A10.3 | Los tokens salen de la respuesta del proveedor, no de una estimación, y el texto de «uso de datos» del proveedor está citado con su fuente y fecha (cierra PA-009.2) |
**No incluye:** mejorar las instrucciones del modelo; solo se mide.

**SP4-A24 · Cuota atómica, versión fija de `ruff` y un solo mensaje de «cuota agotada»** — Luis · S · rama `feat/nucleo/cuota-atomica`
| Sub | Se da por hecho cuando… |
|---|---|
| A24.1 | La cuota se cuenta en la base en una sola operación (dos consultas simultáneas con 1 de cuota → una pasa y otra 429), con su prueba |
| A24.2 | «Llegaste al límite de hoy; intenta mañana.» (RF-28) es el único texto en el contrato, la API y las fichas CU-09, CU-12 y CU-13 (con Jess) |
**No incluye:** la cuota de análisis por día (RF-28, Sprint 9).

### Plataforma

**SP4-A03 · Formato único de hallazgo (RNF-03, RF-24)** — Jess · M · rama `feat/plataforma/api-analisis`
| Sub | Se da por hecho cuando… |
|---|---|
| A03.1 🕗 | `api/app/motor/hallazgo.schema.json`: `id`, `archivo`, `linea`, `regla`, `rf`, `severidad` (crítica · alta · media · baja, RN-02), `mensaje`, `instrumento` (`nombre` y `version`), `estado` = «detectado por regla», `version_motor` |
| A03.2 🕗 | `docs/decisiones/ADR-0004-formato-de-hallazgo.md` (plantilla completa, con Comprobación y Evidencia) |
| A03.3 | Prueba con un hallazgo sin línea y otro sin instrumento: los dos se **rechazan** (control rojo) y uno completo pasa |
**No incluye:** validar los hallazgos de seguridad (Sprint 5).

**SP4-A19 · Endpoints del análisis y de los hallazgos** — Jess · C · misma rama
| Sub | Se da por hecho cuando… |
|---|---|
| A19.1 🕗 | `toribio-api-v0-3.yaml` (OpenAPI v0.3) con `POST /proyectos/{id}/analisis` y `GET /proyectos/{id}/analisis/ultimo` |
| A19.2 | Migración: tablas `analisis` y `hallazgos` con RLS por dueño y borrado en cascada desde `proyectos` (RN-07) |
| A19.3 | `POST …/analisis` corre el motor de Sergio sobre los archivos analizables guardados y guarda el resultado; `GET …/analisis/ultimo` devuelve hallazgos, conteo por severidad y por regla, y **la lista de reglas evaluadas** (RN-06) |
| A19.4 | `pytest`: la cuenta B no puede analizar ni ver el análisis de A; los conteos coinciden con la lista; con el motor simulado |
**No incluye:** el análisis de seguridad; la cuota de análisis por día (RF-28, Sprint 9).

**SP4-A04 · Tablero básico de hallazgos en la web (RF-25)** — Valois · C · rama `feat/plataforma/tablero`
| Sub | Se da por hecho cuando… |
|---|---|
| A04.1 | `/proyectos/[id]/analisis`: botón «Analizar» que llama a `POST …/analisis` y muestra el progreso |
| A04.2 | Conteo por severidad y por regla, y la lista de hallazgos con archivo:línea, severidad, regla e instrumento; **los conteos coinciden con la lista** (criterio de RF-25) |
| A04.3 | Muestra la lista de reglas evaluadas (RN-06); con la API apagada o sin análisis, un mensaje en español, no datos de ejemplo |
| A04.4 | Con los tokens y componentes de A23 y la insignia de severidad (cero clases `dark:`); `npm run build` sin errores; `valois-tablero.md` con capturas en Vercel |
**No incluye:** el detalle del hallazgo (A11, Yorch); exportar (RF-26, Sprint 9).

**SP4-A16 · Pantallas de cuentas: borrar proyecto, mensajes de error y sistema de diseño** — Yorch · C · rama `feat/plataforma/cuentas-web-s4`
| Sub | Se da por hecho cuando… |
|---|---|
| A16.1 | Arrastre de SP3-A06.4: «Borrar proyecto» con confirmación en la lista de Diego llama a `DELETE /proyectos/{id}` y el proyecto desaparece (captura en Vercel) |
| A16.2 | Un solo módulo `web/src/lib/errores-auth.ts` que usan registro, entrada, recuperación y contraseña nueva, con mensaje en español para: credenciales incorrectas, contraseña débil, correo sin confirmar, límite de correos, dirección no autorizada, cuenta ya registrada, y el genérico |
| A16.3 | Pruebas en `web/` (`npm test`): un caso por código y uno que demuestra que el código crudo del proveedor **nunca** se muestra |
| A16.4 | Las 4 pantallas de cuentas con los tokens y componentes de A23 (cero colores a mano y cero clases `dark:`) |
| A16.5 | Arrastre de SP3-A06.5: `npm run lint` y `npm run build` con 0 errores en el PR; `mendoza-cuentas-s4.md` con capturas de las 4 pantallas en Vercel |
**No incluye:** la configuración del correo en Supabase (A14).

**SP4-A11 · Pantalla de detalle del hallazgo con su explicación (RF-21, RF-24)** — Yorch · M · rama `feat/plataforma/detalle-hallazgo` · parte de A04 (Valois) y A07 (Mau)
| Sub | Se da por hecho cuando… |
|---|---|
| A11.1 | Desde un renglón del tablero se abre el detalle: archivo:línea, regla, RF, severidad, instrumento con versión y estado «detectado por regla» (RF-24) |
| A11.2 | Botón «Explicar con IA» que llama a `POST …/hallazgos/{hid}/explicacion`; la explicación se marca `[IA]` con modelo y versión y estado «sin validar» |
| A11.3 | Sin aceptación, cuota agotada o proveedor caído, el detalle muestra el mensaje de la API y el hallazgo sigue visible (RNF-12); `yorch-detalle-hallazgo.md` con capturas en Vercel de los casos con y sin explicación |
**No incluye:** proponer correcciones (Sprint 5).

**SP4-A17 · La CI como compuerta de integración** — Yorch · M · rama `feat/plataforma/ci-sprint4`
| Sub | Se da por hecho cuando… |
|---|---|
| A17.1 | La CI corre también `web/`: `npm ci`, `npm run lint`, `npm run build` y `npm test` |
| A17.2 | El bloqueo de red de las pruebas funciona en Windows: `pytest -q` en una laptop con Windows sale sin rojos por red (captura) |
| A17.3 | `docs/convenciones.md` con la regla: conflictos en la rama del autor, nunca en el editor web; PR solo con la CI en verde; quién integra |
| A17.4 | `mendoza-ci-s4.md` con la liga a una corrida verde y a una roja a propósito de `web/` |
| A17.5 | *(nueva, 14-oct)* La CI corre también en `push` a `develop` (no solo en `pull_request`): liga a una corrida disparada por un merge a `develop` |
**No incluye:** proteger `develop` en GitHub (depende del Student Pack, Luis).

### Análisis y documentación

**SP4-A02 · Corpus de prueba etiquetado v1 (RF-07…RF-12)** — Mary · C · `api/tests/corpus/buenas_practicas/` por PR (rama `feat/documentacion/corpus-v1`)
| Sub | Se da por hecho cuando… |
|---|---|
| A02.1 🕗 | Al menos **3 casos sembrados por cada RF de RF-07 a RF-12** (18 o más) en archivos `.py` cortos, y **un archivo limpio** sin ninguno |
| A02.2 🕗 | `etiquetas.json` **escrito a mano**: por caso, archivo, línea y RF; su commit es **anterior** a la primera corrida del motor de Sergio |
| A02.3 | Al menos un caso frontera por RF que **no** debe marcarse (p. ej. `__init__`, `_privada`, docstring de una línea, `except ValueError`) |
| A02.4 | `LEEME.md` del corpus: qué hay, para qué RF y cómo se cuenta la detección |
**No incluye:** casos de seguridad (Sprint 5).

**SP4-A09 · Pruebas de aceptación de la explicación con y sin contexto** — Mary · M · `flores-aceptacion-explicacion-s4.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A09.1 | 5 hallazgos del corpus v1 con un contexto de negocio relacionado y otro no relacionado, escritos antes de correr el modelo |
| A09.2 | Por caso, qué debe pasar según RF-21 (cita la regla de negocio si es relacionada; no la cita si no lo es; ≤ 120 palabras) y la rúbrica de 3 puntos |
| A09.3 | Columna «resultado» lista para llenarse con las respuestas de A07 |
**No incluye:** correr el modelo (A07).

**SP4-A05 · Pruebas de aceptación del motor** — Francisco · M · `santiago-illoldi-aceptacion-s4.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A05.1 | Un escenario por RF-07…RF-12, RF-24 (instrumento de cada hallazgo) y RF-25 (los conteos del tablero coinciden con la lista), con el criterio del documento citado |
| A05.2 | Un escenario de RN-06 (el reporte dice qué reglas evaluó) y uno con un archivo de otro lenguaje (RN-01: se lista, no se analiza) |
| A05.3 | Columna «resultado» vacía, lista para A29 |
**No incluye:** escenarios de seguridad (Sprint 5).

**SP4-A29 · Ejecutar las pruebas de aceptación sobre lo desplegado** — Francisco · M · **lunes 19-oct 16:00** · `santiago-illoldi-ejecucion-s4.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A29.1 | Cada escenario de A05 corrido **en Vercel** desde una computadora que no es la del autor del código: pasa / falla / no se pudo, con captura |
| A29.2 | Lo que falla, con lo que se vio y a quién le toca; resumen «X de Y pasan» |
**No incluye:** corregir lo que falla (se asigna a su dueño).

**SP4-A30 · Repetir AC-S3-01 y AC-S3-08 después del arreglo del correo** — Francisco · S · en el mismo archivo de A29
| Sub | Se da por hecho cuando… |
|---|---|
| A30.1 | AC-S3-01 en Vercel: se registran **dos** cuentas y la B no ve el proyecto de A (captura, sin direcciones) |
| A30.2 | AC-S3-08 en Vercel: el enlace del correo abre la web desplegada, la contraseña nueva sirve y el enlace no sirve dos veces (captura de la barra de direcciones) |
**No incluye:** escenarios nuevos.

**SP4-A26 · Correcciones del diagrama UML** — María Fernanda · S · `olivares-casos-de-uso-uml.puml` + `.png` del Sprint 4
| Sub | Se da por hecho cuando… |
|---|---|
| A26.1 | Las correcciones que pidió la auditoría del Sprint 3 (asociaciones de CU-12 y CU-13, nombre de CU-17, `<<extend>>` de CU-15 y CU-16), cada una explicada en una línea del `.md` |
| A26.2 | *(cambió el 14-oct: la profesora no pidió nada del diagrama)* Cada caso de uso del diagrama tiene su ficha en `cu-v2/` y cada ficha está en el diagrama: lista de los dos lados en el `.md`, con los que faltan señalados |
**No incluye:** casos de uso nuevos.

**SP4-A27 · Revisión de coherencia y estilo del documento del Sprint 4** — María Fernanda · M · `olivares-revision-sprint4.md` · **lunes 19-oct 18:00** (Luis comparte el borrador el domingo)
| Sub | Se da por hecho cuando… |
|---|---|
| A27.1 | Nombre exacto del archivo revisado y ≥ 1 hallazgo o «sin hallazgos» por sección, con cita de la línea |
| A27.2 | Se revisa que cada % y cada ✓/✗ de la planeación coincida con la tabla de avance del documento |
**No incluye:** reescribir secciones; se señalan con cita.

**SP4-A28 · Análisis de riesgos y estudio de factibilidad del Sprint 4** — María Fernanda · M · `olivares-riesgos-factibilidad-s4.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A28.1 | Tabla de riesgos al 17-oct: los del Sprint 3 con su estado (ocurrió, sigue, se cerró) y los nuevos (p. ej. el correo de las cuentas, el conflicto resuelto en la web), con probabilidad e impacto |
| A28.2 | Para cada riesgo nuevo: contingencia, prevención y minimización |
| A28.3 | Factibilidad técnica, económica y operativa actualizada (qué cambió: correo propio a $0, motor con herramientas gratuitas), con su fuente |
**No incluye:** riesgos del producto final que no ocurrieron todavía sin dato de probabilidad.

**SP4-A31 · Mockups del tablero y del detalle del hallazgo con el sistema de diseño** — Maybe · M · `ortiz-mockups-s4/`
| Sub | Se da por hecho cuando… |
|---|---|
| A31.1 | Tablero (conteos por severidad y regla, lista con archivo:línea) y detalle del hallazgo (regla, instrumento, explicación `[IA]` con su estado), con los tokens y componentes de A23 |
| A31.2 | `README.md` con una línea por elemento de cada pantalla y el RF que cubre |
**No incluye:** código de las pantallas.

**SP4-A32 · Catálogo de reglas con la regla del motor** — Maybe · S · `ortiz-catalogo-reglas.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A32.1 | Columna nueva con la regla de origen que usa el motor para cada RF-07…RF-12 (p. ej. `ruff N802`), con cita del archivo del código integrado de Sergio |
| A32.2 | Un ejemplo «mal» de cada RF tomado del corpus v1 de Mary (archivo y línea) |
**No incluye:** reglas de seguridad (Sprint 5).

**SP4-A33 · Glosario del Sprint 4** — Maybe · S · `ortiz-glosario-s4.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A33.1 | ≥ 8 términos nuevos (p. ej. árbol sintáctico, complejidad ciclomática, falso positivo, tasa de detección, SMTP, CI, conflicto de integración, código muerto) con definición en una línea |
| A33.2 | Cada término con su fuente en APA 7 |
**No incluye:** términos de sprints anteriores.

**SP4-A34 · Severidades y mensajes de error de CU-06** — Maybe · S · `cu-v2/CU-06-ortiz.md` (cierra PA-011.4)
| Sub | Se da por hecho cuando… |
|---|---|
| A34.1 | Las severidades con los valores de RN-02 (crítica · alta · media · baja) |
| A34.2 | Los mensajes de error que hoy dicen «(propuesto)» reemplazados por los de la API integrada, con cita del archivo |
**No incluye:** cambiar el flujo principal de la ficha.

### Coordinación (Luis)

**SP4-A23 · Sistema de diseño de la web (claro y oscuro)** — Luis con el coordinador · C · rama `feat/plataforma/sistema-diseno` · *(el modo oscuro entró el 13-oct por decisión de Luis)*
| Sub | Se da por hecho cuando… |
|---|---|
| A23.1 🕗 | Tokens completos sobre el ADR-0007, **en claro y en oscuro**, generados desde `design/tokens/` (`npm run tokens`): estados (éxito, aviso, error), **las cuatro severidades** y espacios/tipografía, con contraste AA medido (`npm run contraste` sin fallas) |
| A23.2 🕗 | Componentes base en `web/src/components/ui/`: botón, campo, alerta, tarjeta, insignia de severidad y tabla; el modo se aplica antes de que cargue la página (sin parpadeo) |
| A23.3 | `docs/decisiones/ADR-0008-sistema-de-diseno.md` (shadcn/ui, íconos lucide, claro y oscuro; con Comprobación y Evidencia) y la errata del ADR-0007, ratificados por Jorge |
| A23.4 | `/diseno` con todos los componentes y sus estados en los dos modos, desplegada en Vercel, integrada en `develop` |
**No incluye:** pasar las pantallas existentes al sistema (lo hace cada dueño: A12, A16, A04, A11).

**SP4-A25 · Documento del Sprint 4, presentación de avances y auditoría** — Luis · C
| Sub | Se da por hecho cuando… |
|---|---|
| A25.1 | Auditoría del domingo de las actividades contra sus subactividades y `medido-sp04.json` |
| A25.2 | Documento con riesgos y factibilidad, la tabla de detección por regla, **el registro de reuniones (A37), la estrategia de validación (A36)** y la planeación con subactividades; *Aprobado* |
| A25.3 | Presentación de avances con alcance y planeación detrás de la portada y una diapositiva por integrante |
| A25.4 | Documento en Teams antes del martes 20-oct 07:00 |
**No incluye:** el reporte individual de cada integrante (A35).

**SP4-A36 · Estrategia para validar lo que dice el sistema (pedido de la profesora, 14-oct)** — Luis · C · `martinez-validacion-ia.md` + rama `feat/nucleo/validacion-ia`
| Sub | Se da por hecho cuando… |
|---|---|
| A36.1 | `martinez-validacion-ia.md`: por cada nivel —**hallazgo por regla**, **explicación de la IA**, **recomendación de mejora**— qué se mide, contra qué referencia escrita **antes** de correr el sistema, con qué número y umbral, quién lo revisa y **qué no se puede validar** (y cómo se le dice al usuario) |
| A36.2 | Verificador automático de la explicación: la explicación de A07 cita un archivo, una línea y una regla **que existen** en el hallazgo y en el proyecto; `pytest` con una explicación inventada (línea o regla que no existe) que se **rechaza** y una correcta que pasa |
| A36.3 | Criterio de aceptación de una recomendación de mejora (para el Sprint 5, RF-22): después de aplicarla en el sandbox, el archivo se sigue leyendo (`ast.parse`), **la regla que la originó deja de dispararse**, no aparecen hallazgos nuevos y las pruebas del proyecto analizado dan lo mismo que antes; una recomendación que no lo cumple se muestra «sin validar» |
| A36.4 | La sección «Estrategia de validación» lista para el documento del Sprint 4, con la tabla de detección de A01.4 y la de métricas de A10 como primeros datos medidos |
**No incluye:** correr recomendaciones en el sandbox (Sprint 5); evaluar la explicación con personas (lo prepara A09).

**SP4-A37 · Registro de reuniones del sprint (pedido de la profesora, 14-oct)** — María Fernanda · S · `olivares-reuniones-s4.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A37.1 | Tabla con **cada reunión que ocurrió** del 13 al 19-oct (la revisión en clase del 14-oct, la del equipo del viernes 16 18:00 y las de subequipo o de representantes que haya): fecha, tipo, medio, duración, quién convocó, asistentes (de 11) y acuerdos en una línea; cada una con su captura (Meet con participantes y duración; sin correos) |
| A37.2 | El **% de asistencia por integrante** = reuniones a las que asistió ÷ reuniones del sprint, listo para su reporte (A35) |
**No incluye:** registrar reuniones que no ocurrieron ni asistencias sin evidencia.

**SP4-A35 · Reporte individual del Sprint 4** — los 11: el domingo te llega en `.docx` con un espacio por subactividad y tu
**% de asistencia** (sale del registro de A37); pega tus capturas (sin correos ni llaves) y súbelo tú en PDF antes del martes 07:00.

## Contrato de la API del Sprint 4 (provisional; Jess lo fija en A19.1 y avisa el mismo día si cambia algo)

Todas piden `Authorization: Bearer <token de Supabase>`; cada usuario solo ve lo suyo (RN-05).

| Método y ruta | Quién | Recibe | Devuelve |
|---|---|---|---|
| `POST /proyectos/{id}/analisis` | Jess (usa A01) | — | `{analisis_id, total, por_severidad, por_regla, reglas_evaluadas}` |
| `GET /proyectos/{id}/analisis/ultimo` | Jess | — | lo anterior + `hallazgos: [...]` (formato de A03) · 404 si no hay análisis |
| `POST /proyectos/{id}/hallazgos/{hid}/explicacion` | Mau (usa A08) | — | `{explicacion, modelo, version, tokens, contexto_usado}` · 403 · 429 · 503 con aviso |

## Demo del martes 20-oct (lo que se abre en clase)

1. Registrar una cuenta nueva en Vercel y recuperar su contraseña (el correo llega y el enlace abre la web desplegada).
2. Entrar → `/proyectos` → abrir un proyecto → subir el corpus v1 → «Analizar» → tablero con hallazgos archivo:línea y severidad.
3. La tabla de detección por regla (≥ 90 % y 0 en el limpio, o el número real).
4. Abrir un hallazgo → «Explicar con IA»: el mismo hallazgo explicado con y sin contexto (IA del sprint) y la tabla de métricas de la IA.
5. Las pruebas de aceptación de Francisco: «X de Y pasan».
6. **Cómo validamos lo que dice la IA** (A36): una explicación inventada que el verificador rechaza, en vivo, y la estrategia en una diapositiva.

Nadie edita el documento del sprint directamente: lo ensambla el coordinador con estos insumos, para que tenga una sola voz.
