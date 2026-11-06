# Insumos del Sprint 7 — `docs/insumos/sprint-07/`

**Sprint 7: martes 3-nov al martes 10-nov de 2026.** Tema: **lo que pidió la profesora el 3-nov: que la corrección que
propone la IA diga por qué es correcta, que se compruebe que funciona y que haya más de una solución cuando la haya.** Para
eso el sistema propone **hasta tres alternativas** de corrección, cada una con su explicación y con dos tipos de evidencia: la
revisión sin ejecutar que ya existe (se lee, la regla ya no salta, no aparece nada nuevo) y **pruebas que se ejecutan** en el
entorno aislado sobre el código original y sobre el corregido. Además entran la **detección de código ineficiente** (RF-18),
las **pruebas generadas por la IA** (RF-22) y la **comparación de dos modelos** que quedó pendiente. Aquí entrega cada
integrante sus insumos, un commit por archivo: el commit es tu evidencia. Si esa semana no puedes usar git, mándaselo a Luis
por WhatsApp y él lo sube (se anota quién y por qué).

> **Versión 1 · martes 3-nov (S026).** En este documento «Luis» es Luis Fernando Martínez González (líder). Los ids no se
> renumeran nunca (R11): SP7-A01…A10 conservan lo que decía la planeación del documento del Sprint 6, con los cambios que
> se dicen abajo; lo nuevo empieza en SP7-A11. **La profesora revisa el Sprint 6 el miércoles 4-nov**: si pide algo que cambie
> este documento, sale la versión 1.1 ese mismo día y el grupo recibe qué cambió y para quién.
>
> **Versión 1.1 · jueves 5-nov (S027).** Qué cambió: la profesora pidió en clase la **encuesta de usabilidad** y el **guion
> de pruebas de aceptación** para el cierre del curso (se revisan en la sesión en línea del viernes 6-nov; se aplican en el
> Sprint 11). Entran como **A10.4 (Hannia)** y **A25.4 (Francisco)**, a partir de las bases que dejó Luis en esta carpeta.
> Nadie más cambia; los puntos por persona no cambian. La observación de la profesora de que el usuario debe saber qué está
> pasando (cargando, procesando, errores) va al Sprint 8.

## Fechas

| Cuándo | Qué |
|---|---|
| **Miércoles 4-nov** | Revisión del Sprint 6 en clase. Si cambia algo, versión 1.1 de este documento y de la guía el mismo día |
| **Jueves 5-nov 12:00** | **Diseño de Luis** en `design/pantallas/sp07/`: alternativas de corrección y la sección «¿Por qué funciona?», con imagen, fuente y especificación |
| **Jueves 5-nov 20:00** | Las piezas de las que dependen otros (🕗 en la tabla): contrato v0.7 (Jessica), ejecutar pruebas en el entorno aislado (Sergio), conjunto de validación (Mariana), API de alternativas con proveedor simulado (Luis) |
| **Viernes 6-nov 18:00** | Reunión del equipo completo por Google Meet (20–30 min): qué llegó el jueves, qué bloquea, % real. Convoca Luis; la registra María Fernanda (SP7-A30) |
| **Sábado 7-nov 20:00** | **Todo lo demás.** Es la fecha que manda |
| **Sábado 7-nov 22:00** | Luis despliega web y API con lo integrado (el despliegue va **antes** de las pruebas) |
| **Domingo 8-nov 16:00** | SP7-A26 (Francisco) sobre lo desplegado |
| **Lunes 9-nov 18:00** | SP7-A29 (María Fernanda) sobre el borrador del documento |
| **Martes 10-nov 07:00** | Documento en Teams (Luis) y **tu reporte individual en Teams (tú)**, con tu **% de asistencia** |

Lo que llegue después entra como «recibido fuera de fecha». Lo que no llegue se reporta en 0 %. *«Prefiero ver un 0 % en una
asignación que un 100 % que no es real»* (profesora, 29-sep).

## Lo que cambió para este sprint

1. **Lo que pidió la profesora el 3-nov** (relato de Luis en `requerimientos/enunciado-de-la-maestra.md` §11): una sección
   que explique **por qué** la corrección que propone la IA es correcta, una **validación** de que funciona y **más de una
   solución** cuando la haya y cuando convenga. Hoy el panel «Propuesta de corrección» muestra un solo cambio y tres
   revisiones sin ejecutar: eso dice que el cambio no estropea el análisis, pero **no** que el código siga haciendo lo mismo.
   Entra como requisito nuevo **RF-35**:
   - el sistema pide al modelo **hasta 3 alternativas** distintas; si el modelo dice que solo hay una forma razonable, lo dice
     y por qué;
   - cada alternativa trae **su explicación** (qué cambia, por qué resuelve el hallazgo, qué conserva), marcada `[IA]`;
   - cada alternativa pasa por **las tres revisiones sin ejecutar** (RF-33) y por **pruebas que se ejecutan** en el entorno
     aislado: las del proyecto o, si no tiene, las que genera la IA (RF-22), primero sobre el código original (si no pasan
     ahí, no sirven) y luego sobre el corregido. Resultado: «conserva el comportamiento», «rompe N pruebas» o «no se pudo
     validar» con su razón (RF-23, que se adelanta del Sprint 8);
   - **«recomendada»** no lo decide el modelo (RF-24: no se usa la confianza que declara sobre sí mismo): es la alternativa que
     cumple las tres revisiones **y** conserva el comportamiento; entre varias, la que cambia menos líneas. Si ninguna cumple,
     ninguna se recomienda y se dice por qué.
2. **Lo que cede:** medir los tiempos antes y después (RF-20) y su vista (SP7-A07) pasan al **Sprint 8**. SP7-A02 (diff de
   optimización, RF-19) se hace dentro de SP7-A11 porque usa el mismo mecanismo. SP7-A05 ya se hizo en el Sprint 6 (SP6-A38).
3. **El entorno aislado en el servidor:** Render no ejecuta Docker. Este sprint el entorno aislado se vuelve una pieza que la
   API puede llamar (SP7-A03) y se miden las opciones para el servidor con su costo; **dónde corre en producción lo decide el
   equipo** (cuesta dinero). Mientras no corra en el servidor, en Vercel la validación dice «no se pudo validar: el entorno
   aislado no está disponible en el servidor», nunca un resultado inventado, y **la demostración de «conserva» y «rompe» se hace
   desde la computadora de Sergio**.
4. **De la prueba piloto de usabilidad (Hannia, SP6-A33):** tres problemas de uso se corrigen (SP7-A20 a A22, Diego): no se sabe
   dónde aceptar el envío a la IA, el inicio se queda en «cargando» cuando el servidor está dormido y la cuota de IA no se
   entiende.
5. **Seguridad del producto:** generar pruebas, aplicar una alternativa y correr pruebas pasa **solo dentro del entorno
   aislado** (sin red, con límites, desechable). El código del usuario jamás se importa ni se ejecuta en la API. Una
   alternativa nunca se aplica al proyecto del usuario: se muestra.
6. **Sigue vigente:** las pantallas las diseña Luis y quien implementa no cambia el diseño; conflictos en tu rama y en tu
   computadora; PR solo con la CI en verde (incluida la prueba de desbordamiento); cero `dark:` y cero colores escritos a mano;
   `globals.css` no se edita a mano; dos cuentas = dos navegadores; capturas con la barra de direcciones y sin editar.

## Cómo se repartió (carga equitativa)

**S** sencilla (≈ 1–2 h) = 1 punto · **M** media (≈ 2–4 h) = 2 · **C** compleja (≈ 4–8 h, código con pruebas o algo de lo
que dependen otros) = 3. Meta: **5–6 puntos por persona**. Mau es voluntario (8 puntos). Luis lleva además la coordinación y el
diseño (SP7-A13).

| Persona | Subequipo | Actividades (carga) | Puntos |
|---|---|---|---|
| Luis | Núcleo | A13 (C) · A11 (C) · A09 (M) | 8 |
| Sergio | Núcleo | A03 (C) · A01 (C) | 6 |
| Mau | Núcleo | A06 (C) · A12 (C) · A08 (M) | 8 |
| Jorge | Plataforma | A16 (C) · A19 (M) | 5 |
| Jessica | Plataforma | A14 (M) · A15 (C) | 5 |
| Juan José | Plataforma | A17 (C) · A18 (M) | 5 |
| Diego | Plataforma | A20 (M) · A21 (M) · A22 (S) | 5 |
| María Fernanda | Análisis y doc. | A28 (M) · A29 (M) · A30 (S) | 5 |
| Francisco | Análisis y doc. | A25 (M) · A26 (M) · A27 (S) | 5 |
| Mariana | Análisis y doc. | A23 (C) · A24 (M) | 5 |
| Hannia | Análisis y doc. | A10 (C) · A31 (M) · A32 (S) | 6 |

**No entra en este sprint:** medir tiempos antes y después (RF-20) y su vista (SP7-A07): Sprint 8 · aplicar una corrección
al proyecto del usuario: nunca (se muestra, no se aplica) · el entorno aislado en el servidor si cuesta dinero y el equipo no
lo aprueba · exportar, historial y administración (RF-26…RF-28): Sprint 9 · dependencias vulnerables (RF-17): primero del
orden de sacrificio · pruebas de estrés y carga (la profesora dijo que no son el objetivo).

## Reglas de esta carpeta

1. Tu archivo va en `docs/insumos/sprint-07/` con **exactamente** el nombre que dice tu actividad.
2. **Ni boletas, ni correos reales, ni llaves, ni contraseñas, ni tokens** en archivos, capturas ni mensajes del grupo.
3. **Código: una rama por actividad** `feat/<subequipo>/<tema>` y PR a `develop`. **Nadie empuja directo a `develop`.**
   Integran Luis o Jorge, **con la CI en verde**. Un conflicto se resuelve en tu rama y en tu computadora. El PR lleva la salida
   de `pytest` o de `npm run build` y, si toca `web/`, la de la prueba de desbordamiento.
4. **El código que suben los usuarios jamás se ejecuta ni se importa en la API.** Generar pruebas es texto; correrlas, aplicar
   una alternativa y medir pasa **solo** dentro del entorno aislado (SP7-A03).
5. **Toda pantalla nueva dice qué se ve con la API apagada y sin entorno aislado** (mensaje, nunca datos simulados).
6. **Todo lo que solo una cuenta debe poder hacer lleva su prueba con dos cuentas** (la cuenta B no puede).
7. **Una redacción cuenta cuando su texto está en el documento**: escríbela para pegarse tal cual (sin «yo», con ids).
8. Si una subactividad no se puede hacer, **escribe por qué** en tu archivo antes del corte.
9. **`web/src/app/globals.css` no se edita a mano**: se genera desde `design/tokens/` con `npm run tokens`.
10. **Una pantalla se implementa como está en su diseño** (`design/pantallas/sp07/`). Lo que no se pueda, se pregunta a Luis
    **antes** de cambiarlo, por escrito. Cada pantalla se entrega con su captura en claro y en oscuro junto a la imagen del diseño.
11. **Una captura cuenta si muestra la barra de direcciones y no está editada** (sin recortes ni texto agregado).
12. **Los esperados se escriben a mano antes de correr el modelo** (conjuntos de Mariana y escenarios de Francisco). Un
    esperado escrito después de ver la respuesta no cuenta.
13. **(v1.1) Pruebas del cierre del curso** (profesora, 4-nov): la usabilidad se mide con personas de fuera que programan en
    Python (mínimo 2 por integrante, en el Sprint 11, sobre lo desplegado) y la funcionalidad con un guion de pruebas
    controladas que hacemos nosotros. En este sprint solo se preparan: A10.4 y A25.4.

## Orden de integración

1. **Primero** el contrato v0.7 (SP7-A14.1, Jessica) y la función de pruebas del entorno aislado (SP7-A03.1, Sergio), antes del
   jueves 5-nov 20:00.
2. Después la API: SP7-A06 y A12 (Mau) → SP7-A11 (Luis), que las llama; SP7-A01 (Sergio) va aparte.
3. La web al final: SP7-A16 (Jorge) y A17 (Juan José) trabajan con la API simulada desde el jueves y se ponen al día con
   `develop` en su computadora antes de abrir su PR.
4. Integran Luis o Jorge, una rama a la vez, con la CI en verde.

## Qué entrega cada quien

🕗 = jueves 5-nov 20:00 (otros dependen de eso). Lo demás: sábado 7-nov 20:00 salvo que diga otra fecha.

### Núcleo

**SP7-A11 · Alternativas de corrección con su porqué (RF-35, API) — la IA del sprint** — Luis · C · rama `feat/nucleo/alternativas`
| Sub | Se da por hecho cuando… |
|---|---|
| A11.1 🕗 | `POST /proyectos/{id}/hallazgos/{hid}/alternativas` pasa por el candado de la IA (sin aceptación → 403 y 0 llamadas; sin cuota → 429), cuenta **una** consulta de la cuota y responde con el proveedor simulado en el formato del contrato v0.7 |
| A11.2 | Hasta 3 alternativas distintas (dos con el mismo diff normalizado cuentan como una), cada una con su explicación en tres partes (qué cambia, por qué resuelve el hallazgo, qué conserva) marcada `[IA]`; si el modelo da una sola, la respuesta trae su razón. Los hallazgos de optimización (RF-18) usan el mismo mecanismo (RF-19) |
| A11.3 | Cada alternativa con las tres revisiones sin ejecutar (RF-33) y, si el entorno aislado está encendido, la validación de SP7-A12; si no, «no se pudo validar» con la razón. **«Recomendada»** solo la que cumple las tres revisiones y conserva el comportamiento (entre varias, la que cambia menos líneas); el texto del modelo no la cambia |
| A11.4 | `pytest` sin llave ni red: tres alternativas, una sola con su razón, alternativas repetidas, una que no se lee, ninguna recomendable, sin aceptación, sin cuota, proveedor caído, entorno apagado |
| A11.5 | **Demo de IA del sprint:** 3 hallazgos del conjunto de validación (SP7-A23) con el modelo real: alternativas, revisiones y validación (en la computadora de Sergio si el servidor no tiene entorno), con modelo, versión, tokens y tiempo → `martinez-alternativas-s7.md` |
**No incluye:** las pantallas (A16 Jorge, A17 Juan José); generar o correr pruebas (A06, A12 Mau); aplicar una alternativa al proyecto del usuario.

**SP7-A09 · Arrastre de SP6-A29: razones del resumen que citan el contexto y registro del caso sembrado** — Luis · M · rama `fix/nucleo/resumen-contexto`
| Sub | Se da por hecho cuando… |
|---|---|
| A09.1 | En los 3 proyectos con contexto del conjunto v2, las razones del resumen (RF-34) citan una regla del contexto cuando hay una relacionada: de 0 de 5 (AC-S6-03, 1-nov) a al menos 3 de 5, medido con el modelo real |
| A09.2 | La petición de ejecutar código del caso sembrado queda en el registro de la API con fecha, proyecto y herramienta pedida (AC-S6-04), con su prueba |
| A09.3 | `martinez-resumen-s7.md` con la medición antes y después y la línea del registro (sin datos personales) |
**No incluye:** cambiar la pantalla del resumen.

**SP7-A13 · Diseño de las alternativas, documento del Sprint 7, presentación y RF-35 escrito** — Luis · C
| Sub | Se da por hecho cuando… |
|---|---|
| A13.1 | Diseño de las alternativas de corrección y de la sección «¿Por qué funciona?» en `design/pantallas/sp07/`, el jueves 5-nov 12:00 |
| A13.2 | RF-35 escrito en el análisis con su criterio de aceptación medible, RF-23 movido al Sprint 7, RF-20 al Sprint 8, y el ADR-0011 (cómo se elige la recomendada) |
| A13.3 | Auditoría del domingo contra las subactividades y `medido-sp07.json` |
| A13.4 | Documento *Aprobado* y presentación de avances con alcance y planeación detrás de la portada; documento en Teams antes del martes 10-nov 07:00 |
**No incluye:** el reporte individual de cada integrante (A33).

**SP7-A03 · Entorno aislado operativo (RNF-01)** — Sergio · C · rama `feat/nucleo/entorno-operativo`
| Sub | Se da por hecho cuando… |
|---|---|
| A03.1 🕗 | Una función `ejecutar_pruebas(archivos, archivo_pruebas, tiempo_max)` copia el código y un archivo de pytest a un contenedor sin red (los límites del Sprint 6), corre `pytest` y devuelve cuántas pasan, cuántas fallan, sus nombres y el **código de salida** (hallazgo 2 de SP6-A09) |
| A03.2 | Con `SANDBOX_ENABLED=false` responde «entorno aislado apagado» sin llamar a Docker; un tiempo agotado y un contenedor que no arranca se reportan como tales, no como «pasan»; una prueba por caso |
| A03.3 | Integrado a `develop` (#264 y #267 ya están): la API lo puede llamar y la suite de la CI corre las pruebas que usan Docker |
| A03.4 | `vera-entorno-s7.md` con las opciones para correrlo en el servidor, **medidas** (dónde, cómo se llama desde Render, costo mensual con su fuente y fecha), para que el equipo decida (compuerta de dinero) |
**No incluye:** medir tiempos (RF-20, Sprint 8); contratar un servicio.

**SP7-A01 · Detección de patrones ineficientes (RF-18)** — Sergio · C · rama `feat/nucleo/motor-optimizacion`
| Sub | Se da por hecho cuando… |
|---|---|
| A01.1 | El motor marca concatenación de cadenas dentro de un bucle y `range(len(x))` para recorrer, con regla, archivo, línea, severidad y tipo «Optimización» |
| A01.2 | Marca búsquedas `in` sobre una lista dentro de un bucle y `.append` en un bucle donde cabe una comprensión de listas |
| A01.3 | Con el corpus de Mariana (SP7-A24): cada patrón sembrado se detecta y el archivo limpio da 0; una prueba por patrón con su esperado escrito a mano |
| A01.4 | La tabla de detección del corpus (RF-07 a RF-18) se vuelve a generar sin bajar ninguna regla; `vera-optimizacion-s7.md` con la salida antes y después |
**No incluye:** bucles anidados sobre las mismas colecciones (Sprint 8 si cabe); proponer el código optimizado (A11).

**SP7-A06 · Generación de pruebas con el modelo de lenguaje (RF-22)** — Mau · C · rama `feat/nucleo/pruebas-generadas`
| Sub | Se da por hecho cuando… |
|---|---|
| A06.1 | Dada la función de un hallazgo (en su versión original), el modelo devuelve un archivo de pytest con entradas de ejemplo y el resultado esperado; el texto se valida con `ast.parse` y su esquema, sin ejecutarse en la API |
| A06.2 | Las pruebas se corren con A03 sobre el **original**: las que fallan ahí se descartan y no sirven para validar; se reporta cuántas quedaron |
| A06.3 | Si el proyecto ya tiene pruebas para esa función, se usan esas y no se generan otras |
| A06.4 | `pytest` sin llave ni red con proveedor simulado: pruebas válidas, pruebas que no se leen, todas descartadas, entorno apagado |
**No incluye:** validar la alternativa (A12); medir cobertura.

**SP7-A12 · Validación de una corrección en el entorno aislado (RF-23, adelantada del Sprint 8)** — Mau · C · rama `feat/nucleo/validacion`
| Sub | Se da por hecho cuando… |
|---|---|
| A12.1 | Una función aplica el diff de una alternativa **dentro del entorno aislado** (no en la API) y corre las pruebas que sobrevivieron a A06.2 |
| A12.2 | Devuelve «conserva el comportamiento» (todas pasan), «rompe N pruebas» (con sus nombres) o «no se pudo validar» (sin pruebas, entorno apagado o tiempo agotado); **sin pruebas nunca es «conserva»** |
| A12.3 | Con el conjunto de Mariana (SP7-A23): la corrección correcta da «conserva» y la saboteada da «rompe», en al menos 4 de 5 casos cada una; la tabla en `santiago-validacion-s7.md` |
**No incluye:** la explicación de la alternativa (A11); medir tiempos (Sprint 8).

**SP7-A08 · Arrastre de SP6-A10: comparación de dos modelos (RNF-17)** — Mau · M · rama `feat/nucleo/comparacion-modelos`
| Sub | Se da por hecho cuando… |
|---|---|
| A08.1 | Un solo comando corre la explicación y la corrección del conjunto de evaluación v2 con **dos modelos** y genera la tabla de RNF-17: formato válido, citas correctas, diff aplicables, tokens y tiempo, con modelo y versión |
| A08.2 | `santiago-comparacion-modelos-s7.md` con la tabla, la temperatura usada y cuál se recomienda y por qué (con el costo de cada uno, aunque sea $0) |
| A08.3 | Las llaves por variable de entorno; ninguna en el archivo ni en la salida |
**No incluye:** cambiar el modelo desplegado (lo decide Luis con esta tabla).

### Plataforma

**SP7-A14 · Contrato de la API v0.7** — Jessica · M · `toribio-api-v0-7.yaml` 🕗
| Sub | Se da por hecho cuando… |
|---|---|
| A14.1 🕗 | OpenAPI v0.7 con `POST …/hallazgos/{hid}/alternativas` y sus errores (401, 403, 404, 422, 429, 503), y el tipo «Optimización» en los hallazgos |
| A14.2 | `alternativas.schema.json` con una prueba que rechaza una respuesta incompleta (p. ej. una alternativa sin validación o «recomendada» sin «conserva») y acepta una completa |
**No incluye:** implementar el endpoint.

**SP7-A15 · Arrastre de PA-025.4: toda respuesta de la IA pasa por su esquema** — Jessica · C · rama `feat/plataforma/guarda-esquemas`
| Sub | Se da por hecho cuando… |
|---|---|
| A15.1 | Una guarda en `api/app/` comprueba que **cada** ruta que devuelve un resultado de la IA (explicación, corrección, alternativas, resumen, regla) lo valida contra su esquema antes de responder; una prueba lista las rutas y falla si aparece una nueva sin esquema |
| A15.2 | Control rojo: con la validación quitada de una ruta, la prueba falla; la salida en `toribio-guarda-s7.md` |
| A15.3 | `archivos_omitidos` dice «o numeración» cuando se omite un archivo por su numeración (H1 de SP6-A20) |
**No incluye:** cambiar los esquemas existentes.

**SP7-A16 · Vista de las alternativas de corrección** — Jorge · C · rama `feat/plataforma/alternativas` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A16.1 | En el detalle del hallazgo, «Proponer corrección» muestra las alternativas como en el diseño: cada una con su diff, su explicación `[IA]` con modelo y versión, y la marca «Recomendada» solo en la que la API marcó |
| A16.2 | Con una sola alternativa se ve la razón de que haya una sola; sin ninguna recomendable, el mensaje del diseño |
| A16.3 | Sin aceptación, sin cuota, con el proveedor caído o con la API apagada, el mensaje de la API y el tablero sigue usable |
| A16.4 | `mendoza-alternativas-s7.md` con capturas en Vercel en claro y oscuro, junto a la imagen del diseño |
**No incluye:** la sección «¿Por qué funciona?» (A17); la API (A11).

**SP7-A19 · Pruebas automáticas de la vista de alternativas** — Jorge · M · en la rama de A16
| Sub | Se da por hecho cuando… |
|---|---|
| A19.1 | vitest con la API simulada: 1, 2 y 3 alternativas; ninguna recomendada; API apagada; cada uno con lo que debe verse |
| A19.2 | La vista con 3 alternativas largas entra a los datos de la prueba de desbordamiento (SP6-A11) en 390 y 1366 px, en verde |
**No incluye:** pruebas de otras pantallas.

**SP7-A17 · Sección «¿Por qué funciona?»** — Juan José · C · rama `feat/plataforma/por-que-funciona` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A17.1 | Debajo de cada alternativa, la sección del diseño separa **la evidencia** (las tres revisiones y la validación con pruebas) de **la explicación del modelo** (`[IA]`, «sin validar») |
| A17.2 | La validación muestra el resultado («conserva», «rompe N» con sus nombres o «no se pudo validar» con su razón), cuántas pruebas pasaron sobre el original y sobre el corregido, y el archivo de pruebas en un bloque que se puede abrir |
| A17.3 | Sin entorno aislado en el servidor se ve «no se pudo validar: el entorno aislado no está disponible en el servidor», nunca un número |
| A17.4 | `valois-por-que-funciona-s7.md` con capturas en Vercel en claro y en oscuro y, si la validación solo corre en la computadora de Sergio, una captura de ahí |
**No incluye:** las alternativas (A16); la API (A11, A12).

**SP7-A18 · Hallazgos de optimización en el tablero** — Juan José · M · rama `feat/plataforma/tablero-optimizacion`
| Sub | Se da por hecho cuando… |
|---|---|
| A18.1 | El tipo «Optimización» aparece en la tira de tipos y en el filtro del tablero; los conteos siguen coincidiendo con la lista (RF-25), con su prueba |
| A18.2 | Captura en Vercel de un proyecto del corpus de Mariana (A24) con sus hallazgos de optimización, en claro y en oscuro, en `valois-tablero-s7.md` |
**No incluye:** la vista de tiempos (Sprint 8).

**SP7-A20 · Problema de uso 2 del piloto: dónde aceptar el envío a la IA** — Diego · M · rama `feat/plataforma/aceptacion-clara`
| Sub | Se da por hecho cuando… |
|---|---|
| A20.1 | Al pedir una corrección, una explicación o un resumen sin aceptación, el mensaje trae un botón que lleva a la aceptación de ese proyecto y regresa al hallazgo al aceptar |
| A20.2 | El texto dice que la aceptación es **por proyecto** (RN-09) |
| A20.3 | `gonzalez-uso-s7.md` con capturas en Vercel del recorrido, en claro y en oscuro |
**No incluye:** cambiar RN-09 (aceptar una vez para todos los proyectos es una decisión de alcance).

**SP7-A21 · Problema de uso 3 del piloto: el inicio con el servidor dormido** — Diego · M · rama `feat/plataforma/servidor-dormido`
| Sub | Se da por hecho cuando… |
|---|---|
| A21.1 | Si la API tarda más de 5 s, el inicio dice que el servidor está despertando y que puede tardar hasta un minuto, en lugar de dejar el esqueleto de carga sin texto |
| A21.2 | Si la API no responde en 90 s, el mensaje de error con «Reintentar»; una prueba con la API simulada lenta y apagada |
| A21.3 | Captura en Vercel después de 15 minutos sin uso (el servidor dormido), en `gonzalez-uso-s7.md` |
**No incluye:** pagar un plan que no duerma.

**SP7-A22 · Problema de uso 1 del piloto: la cuota de IA** — Diego · S · en la rama de A20
| Sub | Se da por hecho cuando… |
|---|---|
| A22.1 | Junto a la cuota del encabezado y en cada botón de IA se lee que cada consulta usa 1 de las 20 del día |
| A22.2 | Captura en Vercel antes y después de una consulta, en `gonzalez-uso-s7.md` |
**No incluye:** cambiar el tamaño de la cuota.

### Análisis y documentación

**SP7-A23 · Conjunto de validación para las alternativas** — Mariana · C · `api/tests/corpus/validacion/` por PR (rama `feat/documentacion/validacion`) 🕗
| Sub | Se da por hecho cuando… |
|---|---|
| A23.1 🕗 | **10 funciones** pequeñas, cada una con un hallazgo sembrado (buenas prácticas, seguridad u optimización) y su archivo de pruebas **escrito a mano** que pasa sobre el original |
| A23.2 🕗 | Por función, escrito antes de correr el modelo: una corrección correcta, una **saboteada** (corrige el hallazgo pero cambia el resultado) y cuántas alternativas razonables hay (1, 2 o 3) con cuáles |
| A23.3 | 2 de las 10 sin archivo de pruebas (para A06) y `LEEME.md` del conjunto |
**No incluye:** correr el modelo.

**SP7-A24 · Corpus de optimización (RF-18)** — Mariana · M · `api/tests/corpus/optimizacion/` por PR
| Sub | Se da por hecho cuando… |
|---|---|
| A24.1 | Un archivo por patrón de A01 (concatenación en bucle, `range(len(x))`, `in` sobre lista en bucle, `.append` en bucle) con la línea esperada escrita a mano, y un archivo limpio que no debe dar ninguno |
| A24.2 | Un zip con los 5 archivos para probarlo en Vercel (A18, A26) |
**No incluye:** bucles anidados.

**SP7-A25 · Pruebas de aceptación de las alternativas y de la optimización** — Francisco · M · `santiago-illoldi-aceptacion-s7.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A25.1 | Escenarios de RF-35 con su criterio citado: varias alternativas, una sola con su razón, ninguna recomendable, una saboteada que debe salir «rompe», sin entorno aislado («no se pudo validar») |
| A25.2 | Escenarios de RF-18 con el corpus de A24: cada patrón y el archivo limpio |
| A25.3 | Columna «resultado» vacía, lista para A26 |
| A25.4 | **(v1.1)** El guion de pruebas de aceptación del cierre del curso, a partir de `base-guion-aceptacion.md` y de lo que diga la profesora en la sesión en línea del viernes 6-nov: una prueba por caso de uso con pasos «Sí / No», datos de prueba fijos y calificación por prueba; P-03 y P-14 completas y la lista de las demás con quién la escribe. Se ejecuta en el Sprint 11 |
**No incluye:** escenarios del resumen.

**SP7-A26 · Ejecutar las pruebas de aceptación y repetir las que fallaron** — Francisco · M · **domingo 8-nov 16:00** · `santiago-illoldi-ejecucion-s7.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A26.1 | Cada escenario de A25 corrido **en Vercel** desde una computadora que no es la del autor del código: pasa / falla / no se pudo, con captura **tomada antes** de escribir el resultado |
| A26.2 | AC-S5-06 (con el arreglo del #274), AC-S6-03 y AC-S6-04 corridos de nuevo, con captura y «pasa / falla» |
| A26.3 | Lo que falla, con lo que se vio y a quién le toca; resumen «X de Y pasan» |
**No incluye:** corregir lo que falla.

**SP7-A27 · Arrastre de PA-025.10: corregir el archivo de aceptación del Sprint 6** — Francisco · S · en la rama del #275
| Sub | Se da por hecho cuando… |
|---|---|
| A27.1 | Las cuentas de SP6-A31 coinciden entre la tabla y el encabezado, cada corrida tiene hora y ningún resultado dice «lo verifica Luis» |
| A27.2 | La fila de AC-S5-07 completa y las capturas con el repositorio **privado** (no «Público») |
**No incluye:** volver a correr escenarios del Sprint 6 (eso es A26.2).

**SP7-A28 · Primera medición de funcionalidad (parte de SP7-A10 de la planeación)** — María Fernanda · M · `olivares-funcionalidad-s7.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A28.1 | Las métricas de SP6-A35 (completitud y exactitud funcional) calculadas con sus fórmulas sobre lo que existe al 7-nov: RF cubiertos ÷ RF comprometidos y escenarios que pasan ÷ escenarios ejecutados (los de A26 y los de sprints anteriores), con su fuente |
| A28.2 | La tabla de escenarios por RF con lo que falta ejecutar en los sprints 8 a 10 y quién |
**No incluye:** ejecutar escenarios (A26).

**SP7-A29 · Revisión de coherencia y estilo del documento del Sprint 7** — María Fernanda · M · `olivares-revision-sprint7.md` · **lunes 9-nov 18:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A29.1 | Nombre exacto del archivo revisado y ≥ 1 hallazgo o «sin hallazgos» por sección, con cita de la línea |
| A29.2 | Cada % y cada ✓/✗ de la planeación coincide con la tabla de avance del documento (comprobado contra el PDF, con página) |
**No incluye:** reescribir secciones.

**SP7-A30 · Registro de reuniones del Sprint 7** — María Fernanda · S · `olivares-reuniones-s7.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A30.1 | Tabla con **cada reunión que ocurrió** del 3 al 9-nov: fecha, tipo, medio, duración, quién convocó, asistentes (de 11) y acuerdos en una línea, cada una con su captura |
| A30.2 | El **% de asistencia por integrante**, listo para su reporte |
**No incluye:** registrar reuniones sin evidencia.

**SP7-A10 · Aplicación de la prueba de usabilidad corregida** — Hannia · C · `ortiz-usabilidad-s7.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A10.1 | El instrumento de SP6-A32 con los ajustes de SP6-A33.2 (criterios de éxito de T1 a T5 precisados y el espacio para tiempos de espera), como versión 2 |
| A10.2 | Aplicado a **al menos 3 personas** que no son del equipo sobre lo desplegado después del sábado: resultados por tarea, tiempo, errores y SUS de cada una (sin nombres) |
| A10.3 | Comparación con el piloto: qué problema de uso ya no aparece (A20 a A22 de Diego) y cuál sigue |
| A10.4 | **(v1.1)** La encuesta de usabilidad para el cierre del curso, a partir de `base-encuesta-usabilidad.md` y de lo que diga la profesora en la sesión en línea del viernes 6-nov: unas 20 preguntas por módulo (subir código, hallazgos, alternativas, resumen y la confianza en lo que dice el sistema), para personas que programan en Python y usan GitHub, 2 o 3 por integrante. Se aplica en el Sprint 11 |
**No incluye:** la medición de funcionalidad (A28, María Fernanda).

**SP7-A31 · Casos de uso CU-14 y CU-16 actualizados para RF-35** — Hannia · M · `ortiz-casos-uso-s7.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A31.1 | La ficha de CU-14 con el flujo de varias alternativas, su explicación y la recomendada; la de CU-16 con «conserva / rompe / no se pudo validar» y el flujo sin entorno aislado |
| A31.2 | El diagrama UML de casos de uso actualizado (Mermaid o imagen con su fuente), sin cambiar los ids de los casos |
**No incluye:** casos de uso nuevos fuera de RF-35.

**SP7-A32 · Glosario del Sprint 7** — Hannia · S · `ortiz-glosario-s7.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A32.1 | ≥ 8 términos nuevos (p. ej. alternativa de corrección, validación, prueba unitaria, pytest, corrección saboteada, patrón ineficiente, comprensión de listas, código de salida) con definición en una línea |
| A32.2 | Cada término con su fuente en APA 7 |
**No incluye:** términos de sprints anteriores.

**SP7-A33 · Reporte individual del Sprint 7** — los 11: el domingo te llega en `.docx` con un espacio por subactividad y tu
**% de asistencia** (sale del registro de A30); pega tus capturas (sin correos ni llaves) y súbelo tú en PDF antes del martes 07:00.

## Contrato de la API del Sprint 7 (provisional; Jessica lo fija en A14.1 el jueves 5 y avisa el mismo día si cambia algo)

Todas piden `Authorization: Bearer <token de Supabase>`; cada usuario solo ve lo suyo (RN-05).

| Método y ruta | Quién | Recibe | Devuelve |
|---|---|---|---|
| `POST /proyectos/{id}/hallazgos/{hid}/alternativas` | Luis (A11) | — | `{alternativas: [{id, diff, explicacion: {que_cambia, por_que_resuelve, que_conserva}, veredicto, validacion: {estado, pasan_original, pasan_corregido, total, rotas, motivo}, lineas_cambiadas, recomendada}], razon_una_sola, pruebas: {origen, archivo}, modelo, version, tokens}` · 403 · 404 · 422 · 429 · 503 |
| `POST /proyectos/{id}/hallazgos/{hid}/correccion` | ya existe | — | sin cambios; la web deja de llamarlo cuando A16 se integre |
| `GET /proyectos/{id}/analisis/ultimo` | ya existe | — | los hallazgos de RF-18 con tipo «Optimización» |

`validacion.estado`: `conserva` · `rompe` · `no se pudo validar`. `recomendada` es `true` en **una** alternativa como máximo, y
solo si su `veredicto.cumple` es `true` y su `validacion.estado` es `conserva`.

## Demo del martes 10-nov (lo que se abre en clase)

1. Un hallazgo de seguridad (la consulta SQL armada con texto) → «Proponer corrección» → dos o tres alternativas, cada una con
   su explicación, y la recomendada marcada.
2. «¿Por qué funciona?» de la recomendada: las tres revisiones y las pruebas que pasan sobre el original y sobre el corregido
   («conserva»); la saboteada del conjunto de Mariana sale «rompe 2 pruebas».
3. Un hallazgo de optimización (concatenación en un bucle) con su alternativa.
4. La tabla de comparación de dos modelos y las razones del resumen que ahora citan el contexto.
5. La prueba de usabilidad con 3 personas y la primera medición de funcionalidad, para la presentación final.
