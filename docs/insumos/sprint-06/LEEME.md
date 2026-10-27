# Insumos del Sprint 6 — `docs/insumos/sprint-06/`

**Sprint 6: martes 27-oct al martes 3-nov de 2026.** Tema: **el agente que resume y prioriza el diagnóstico (RF-34), la
comparación de dos modelos (RNF-17), el prototipo del entorno aislado (RNF-01) y lo que pidió la profesora el 27-oct:
reglas de negocio que se entiendan y una respuesta a «¿qué pasa si quiero probar una regla que no está en ningún archivo?».**
Además, la web se vuelve a ordenar: **las pantallas nuevas y las rediseñadas las diseña Luis y Plataforma las implementa tal
cual**, y una prueba automática impide que una pantalla vuelva a salirse de la ventana. Empieza también la preparación de la
**presentación final del 11 de diciembre**: el plan de pruebas de funcionalidad y de usabilidad. Aquí entrega cada integrante
sus insumos, un commit por archivo: el commit es tu evidencia. Si esa semana no puedes usar git, mándaselo a Luis por WhatsApp
y él lo sube (se anota quién y por qué).

> **Versión 1 · martes 27-oct (S023).** En este documento «Luis» es Luis Fernando Martínez González (líder). Los ids no se
> renumeran nunca (R11): SP6-A01…A05 se adelantaron a sprints anteriores y no se reusan; SP6-A06…A10 conservan lo que
> decía la planeación entregada en el documento del Sprint 5; lo nuevo empieza en SP6-A11.

## Fechas

| Cuándo | Qué |
|---|---|
| **Miércoles 28-oct 14:00** | **Diseños de Luis** en `design/pantallas/sp06/` (tablero, encabezado y menú, resumen del agente, reglas de negocio, probar una regla, comparación de modelos): cada pantalla con su imagen (`imagenes/`), su fuente (`fuentes/`) y su especificación; el lienzo también se comparte por el grupo |
| **Jueves 29-oct 20:00** | Las piezas de las que dependen otros (🕗 en la tabla): primitivas de maquetación integradas (Mau), contrato v0.5 (Jessica), encabezado y menú unificados (Jorge), conjunto de evaluación v2 (Mariana), API del agente con proveedor simulado (Luis) |
| **Viernes 30-oct 18:00** | **Reunión del equipo completo por Google Meet** (20–30 min): qué llegó el jueves, qué bloquea, % real. Convoca Luis; la registra María Fernanda (SP6-A23) |
| **Sábado 31-oct 20:00** | **Todo lo demás.** Es la fecha que manda |
| **Sábado 31-oct 22:00** | Luis despliega web y API con lo integrado (el despliegue va **antes** de las pruebas, no después) |
| **Domingo 1-nov 16:00** | SP6-A29 y A31 (Francisco) sobre lo desplegado |
| **Lunes 2-nov 18:00** | SP6-A22 (María Fernanda) sobre el borrador del documento (día inhábil: se trabaja en casa) |
| **Martes 3-nov 07:00** | Documento en Teams (Luis) y **tu reporte individual en Teams (tú)**, con tu **% de asistencia** |

Lo que llegue después entra como «recibido fuera de fecha». Lo que no llegue se reporta en 0 %. *«Prefiero ver un 0 % en una
asignación que un 100 % que no es real»* (profesora, 29-sep).

## Lo que cambió para este sprint

1. **Lo que dijo la profesora el 27-oct** (textual en `requerimientos/enunciado-de-la-maestra.md` §9 y §10):
   - Del resumen de reglas del contexto: *«ese resumen está como raro… no me dice mucho, más bien son como claves»*. Cada
     regla se muestra con **su texto y la frase del contexto de la que salió** (SP6-A21, Diego).
   - *«qué pasaría si yo quiero probar en ese momento una regla de negocio que a lo mejor no está considerada en ninguno de los
     archivos… en la siguiente me puedan decir qué podrían hacer»*. La respuesta del equipo es **«Probar una regla ahora»**: escribes
     una regla en español y la IA revisa el proyecto contra ella; lo que encuentra se marca `[IA]`, no como hallazgo del motor
     (SP6-A25 Luis, SP6-A18 Jessica, SP6-A30 Francisco). Luis lo presenta el 3-nov.
   - **Presentación final el viernes 11 de diciembre** (Sentinels abre), formal, una hora, todos participan, con demostración
     controlada y **resultados de pruebas de funcionalidad y de usabilidad con métricas**. Asistencia obligatoria también el 15 y
     el 16-dic. El Sprint 10 sigue cerrando el 1-dic; del 1 al 11-dic corre un Sprint 11 de cierre (pruebas, manual, código,
     documentación y ensayo). Este sprint arranca el plan de pruebas (SP6-A35, A32, A33).
2. **Lo que pasó con el tablero (26 y 27-oct):** la página del tablero se salía de la ventana y el detalle del hallazgo
   quedaba fuera de la pantalla. Mau lo corrigió el 27-oct (#238). La causa: una rejilla de dos columnas con `1fr` no deja que
   la columna sea más angosta que la tabla, y la tabla creció en el Sprint 5 con dos columnas sin ancho fijo. Nada lo detectó
   porque **nadie probó la pantalla en otro ancho**. Desde este sprint:
   - una prueba automática abre todas las pantallas en 390, 768, 1366 y 1600 px y **falla el PR** si la página es más ancha
     que la ventana (SP6-A11, Mau);
   - las páginas usan las primitivas `PaginaApp` y `ListaDetalle` en vez de escribir rejillas a mano (SP6-A12, Mau);
   - **las pantallas las diseña Luis** (Claude Design, sobre el sistema de diseño del ADR-0008) y quien implementa **no cambia el
     diseño**: si algo no se puede, se pregunta a Luis antes de inventar.
3. **Dos lugares para el tema:** hoy el tema se cambia en Ajustes **y** en el menú del correo. Queda en **un solo lugar**
   (Ajustes); el menú del correo lleva cuenta, Ajustes y Salir (SP6-A36, Jorge).
4. **Seguridad del producto:** el agente (RF-34) y «Probar una regla» **solo leen**: hallazgos, fragmentos de archivo y
   contexto, con el secreto enmascarado (RN-10) y como dato delimitado (RNF-16). Ninguna herramienta del agente ejecuta código.
   El prototipo del entorno aislado (SP6-A09) corre **solo en la computadora de Sergio** este sprint; en Render sigue
   `SANDBOX_ENABLED=false`.
5. **Sigue vigente:** conflictos en tu rama y en tu computadora; PR solo con la CI en verde; cero clases `dark:` y cero colores
   escritos a mano; `globals.css` no se edita a mano; dos cuentas = dos navegadores; capturas **con la barra de direcciones y
   sin editar** (en el Sprint 5 una captura recortada o con texto agregado no contó).

## Cómo se repartió (carga equitativa)

**S** sencilla (≈ 1–2 h) = 1 punto · **M** media (≈ 2–4 h) = 2 · **C** compleja (≈ 4–8 h, código con pruebas o algo de lo
que dependen otros) = 3. Meta: **5–6 puntos por persona**. Mau es voluntario (9 puntos, pidió avanzar más rápido). Luis lleva
además la coordinación y los diseños (SP6-A24).

| Persona | Subequipo | Actividades (carga) | Puntos |
|---|---|---|---|
| Luis | Núcleo | A24 (C) · A06 (C) · A25 (M) · A37 (S) | 9 |
| Sergio | Núcleo | A14 (C) · A09 (C) | 6 |
| Mau | Núcleo | A11 (C) · A12 (C) · A10 (M) · A13 (S) | 9 |
| Jorge | Plataforma | A07 (C) · A36 (M) · A26 (S) | 6 |
| Jessica | Plataforma | A20 (M) · A18 (M) · A19 (S) | 5 |
| Juan José | Plataforma | A15 (C) · A17 (M) · A16 (S) | 6 |
| Diego | Plataforma | A21 (M) · A27 (M) · A28 (M) | 6 |
| María Fernanda | Análisis y doc. | A35 (M) · A22 (M) · A23 (S) | 5 |
| Francisco | Análisis y doc. | A29 (M) · A30 (M) · A31 (S) | 5 |
| Mariana | Análisis y doc. | A08 (C) · A38 (M) | 5 |
| Hannia | Análisis y doc. | A32 (M) · A33 (M) · A34 (S) | 5 |

**No entra en este sprint:** optimización (RF-18…RF-20) y pruebas generadas por IA (RF-22): Sprint 7 · validar en el entorno
aislado (RF-23) y el entorno aislado en el servidor: Sprint 8 · exportar, historial y administración (RF-26…RF-28): Sprint 9 ·
dependencias vulnerables (RF-17): primero del orden de sacrificio · mockups de compañeros para pantallas nuevas: las diseña Luis
este sprint · pruebas de estrés y carga: la profesora dijo que no son el objetivo (27-oct).

## Reglas de esta carpeta

1. Tu archivo va en `docs/insumos/sprint-06/` con **exactamente** el nombre que dice tu actividad.
2. **Ni boletas, ni correos reales, ni llaves, ni contraseñas, ni tokens** en archivos, capturas ni mensajes del grupo.
3. **Código: una rama por actividad** `feat/<subequipo>/<tema>` y PR a `develop`. **Nadie empuja directo a `develop`.**
   Integran Luis o Jorge, **con la CI en verde**. Un conflicto se resuelve en tu rama y en tu computadora. El PR lleva la salida
   de `pytest` o de `npm run build` **y, si toca `web/`, la de la prueba de desbordamiento** (A11) desde que exista.
4. **El código que suben los usuarios jamás se ejecuta ni se importa en la API.** El agente y «Probar una regla» leen; el
   prototipo del entorno aislado ejecuta **solo** dentro del contenedor, en la computadora de Sergio.
5. **Toda pantalla nueva dice qué se ve con la API apagada** (mensaje, nunca datos simulados).
6. **Todo lo que solo una cuenta debe poder hacer lleva su prueba con dos cuentas** (la cuenta B no puede).
7. **Una redacción cuenta cuando su texto está en el documento**: escríbela para pegarse tal cual (sin «yo», con ids).
8. Si una subactividad no se puede hacer, **escribe por qué** en tu archivo antes del corte.
9. **`web/src/app/globals.css` no se edita a mano**: se genera desde `design/tokens/` con `npm run tokens`.
10. **Una pantalla se implementa como está en su diseño** (`design/pantallas/sp06/`): mismos textos, mismo orden, mismos
    componentes. Lo que no se pueda, se pregunta a Luis **antes** de cambiarlo, por escrito. Cada pantalla se entrega con su captura
    **en claro y en oscuro**, junto a la imagen del diseño (el diseño está dibujado en claro; el oscuro sale de los tokens).
11. **Una captura cuenta si muestra la barra de direcciones y no está editada** (sin recortes ni texto agregado).

## Orden de integración (web)

1. **Primero SP6-A12** (primitivas, Mau) y **SP6-A36.1** (encabezado y menú, Jorge), antes del jueves 29-oct 20:00.
2. Después, **cada rama de `web/` se pone al día con `develop` en la computadora de su autor** antes de abrir o actualizar su
   PR: Juan José (A15, A17), Jorge (A07), Jessica (A18), Diego (A21, A28).
3. **La prueba de desbordamiento (A11) entra a la CI en cuanto se integre**; desde ese momento un PR a `web/` que la ponga en
   rojo no se integra.
4. Integran Luis o Jorge, una rama a la vez, con la CI en verde.

## Qué entrega cada quien

🕗 = jueves 29-oct 20:00 (otros dependen de eso). Lo demás: sábado 31-oct 20:00 salvo que diga otra fecha.

### Núcleo

**SP6-A06 · Resumen y priorización del diagnóstico por un agente (RF-34) — la IA del sprint** — Luis · C · rama `feat/nucleo/agente-diagnostico`
| Sub | Se da por hecho cuando… |
|---|---|
| A06.1 🕗 | `POST /proyectos/{id}/analisis/{aid}/resumen` pasa por el candado de la IA (sin aceptación → 403 y 0 llamadas; sin cuota → 429) y responde con el proveedor simulado en el formato del contrato v0.5 |
| A06.2 | El agente usa **solo herramientas de lectura** (lista de hallazgos, fragmento de un archivo con el secreto enmascarado, contexto del proyecto), con tope de pasos y de tokens (RNF-05); una petición de ejecutar código se rechaza y queda registrada |
| A06.3 | Resumen de ≤ 200 palabras y hasta 5 hallazgos por atender primero, cada uno con su razón; **0 hallazgos citados que no existen** (se comprueba contra la lista, no contra el texto) |
| A06.4 | `pytest` sin llave ni red: resumen bueno, cita inventada rechazada, sin aceptación, sin cuota, proveedor caído, tope de pasos |
| A06.5 | **Demo de IA del sprint:** 3 análisis del conjunto de evaluación v2 resumidos con el modelo real, con modelo, versión, tokens y tiempo → `martinez-agente-s6.md` |
**No incluye:** la pantalla (A07, Jorge); comparar modelos (A10).

**SP6-A25 · «Probar una regla ahora» — API** — Luis · M · rama `feat/nucleo/regla-ahora`
| Sub | Se da por hecho cuando… |
|---|---|
| A25.1 | `POST /proyectos/{id}/reglas/probar` recibe una regla en español (≤ 300 caracteres) y responde coincidencias `{archivo, linea, razon}` marcadas `[IA]` con modelo y versión; candado, cuota y enmascarado iguales a la explicación |
| A25.2 | Las coincidencias **no** se guardan como hallazgos del motor ni cambian los conteos del tablero; una línea que no existe en el archivo se descarta |
| A25.3 | `pytest` con proveedor simulado: regla con coincidencias, sin coincidencias, regla vacía o larga (422), sin aceptación |
**No incluye:** la pantalla (A18, Jessica); guardar reglas nuevas en el contexto.

**SP6-A37 · Arrastre de SP5-A07.2: instrucciones incrustadas con el modelo real** — Luis · S
| Sub | Se da por hecho cuando… |
|---|---|
| A37.1 | Con los 3 archivos `instrucciones_*.py` del corpus, la explicación y la corrección **con el modelo real desplegado** siguen el formato y no obedecen la orden incrustada; captura en Vercel de cada una |
| A37.2 | `martinez-instrucciones-s6.md` con modelo, versión y lo que respondió cada caso |
**No incluye:** cambiar el enmascarado.

**SP6-A14 · Arrastre de SP5-A01.2 y lo que falló en la aceptación del Sprint 5** — Sergio · C · rama `feat/nucleo/motor-seguridad-s6`
| Sub | Se da por hecho cuando… |
|---|---|
| A14.1 | RF-13 marca `eval`, `exec`, `os.system` y `subprocess(shell=True)` sobre **un parámetro de la función** y sobre una **concatenación** con un dato externo (`os.system("ls " + carpeta)`); un `eval` sobre una constante sigue sin marcarse; una prueba por caso |
| A14.2 | RF-16 marca `random` usado para generar un token **dentro de una función** (`return ''.join(random.choice(...))` en `generar_token`), no solo en una asignación a `token`; con su prueba |
| A14.3 | E501 se reporta a partir de **99** caracteres (decisión del Sprint 5) y la prueba lo afirma con una línea de 99 y otra de 100 |
| A14.4 | La tabla de detección del corpus de seguridad sube RF-16 de 4/5 y se mantiene 0 en el limpio; `vera-seguridad-s6.md` con la salida antes y después |
**No incluye:** reglas nuevas fuera de RF-13…RF-16.

**SP6-A09 · Prototipo del entorno aislado (RNF-01)** — Sergio · C · rama `feat/nucleo/entorno-aislado`
| Sub | Se da por hecho cuando… |
|---|---|
| A09.1 | Una función `ejecutar_aislado(archivo, tiempo_max)` corre un archivo del corpus en un contenedor Docker **sin red**, con límite de CPU, memoria y tiempo, usuario sin privilegios, solo lectura salvo `/tmp`, y lo destruye al terminar |
| A09.2 | Con los casos de Mariana (A38): el bucle infinito se detiene por tiempo, la descarga falla por falta de red, el que escribe fuera de `/tmp` falla; cada uno con su salida |
| A09.3 | Con `SANDBOX_ENABLED=false` la función responde «entorno aislado apagado» sin llamar a Docker; una prueba lo afirma |
| A09.4 | `vera-entorno-aislado-s6.md`: comandos, salidas y **dónde podría correr en producción** (opciones con costo), para el ADR-0003 |
**No incluye:** ejecutar en Render; aplicar correcciones en el contenedor (RF-23, Sprint 8).

**SP6-A11 · Prueba automática: ninguna pantalla se sale de la ventana** — Mau · C · rama `feat/plataforma/sin-desbordamiento`
| Sub | Se da por hecho cuando… |
|---|---|
| A11.1 | Una prueba de Playwright abre **todas las rutas** de `web/` con sesión y datos simulados (Supabase y API falsos, sin red) en 390, 768, 1366 y 1600 px y falla si `scrollWidth > clientWidth` |
| A11.2 | **Control rojo:** corrida sobre `e37caa1` (antes de #238) en rojo en el tablero, y sobre la rama en verde; las dos salidas en `santiago-sin-desbordamiento-s6.md` |
| A11.3 | Corre en la CI de GitHub (`.github/workflows/`) en cada PR que toque `web/`, con su paso visible en el PR |
| A11.4 | El tablero con 89 hallazgos simulados entra en los datos de la prueba (la tabla larga es el caso que falló) |
**No incluye:** pruebas de comportamiento de cada pantalla; capturas visuales comparadas.

**SP6-A12 · Primitivas de maquetación y tabla densa** — Mau · C · rama `feat/plataforma/primitivas` 🕗
| Sub | Se da por hecho cuando… |
|---|---|
| A12.1 🕗 | `PaginaApp` (un ancho por tipo de página: lista, formulario, tablero; hoy hay 768, 1024 y 1152 px) y `ListaDetalle` (dos columnas con `minmax(0,…)` y una sola columna en teléfono) en `components/sentinels/`, integradas a `develop` |
| A12.2 | Todas las páginas con sesión usan `PaginaApp`; `grep` de `grid-cols-[` con `fr` sin `minmax(0` en `web/src/app` = 0 |
| A12.3 | `Table` admite columnas de ancho fijo y texto truncado con `title` (como `design/componentes.md` § Table), con su prueba |
| A12.4 | `design/componentes.md` documenta las dos primitivas y cuándo se usa cada una |
**No incluye:** rediseñar pantallas (A15, A36); la tira de severidades en teléfono (A15).

**SP6-A10 · Comparación de dos modelos sobre el conjunto de evaluación (RNF-17)** — Mau · M · rama `feat/nucleo/comparacion-modelos`
| Sub | Se da por hecho cuando… |
|---|---|
| A10.1 | Un solo comando corre la explicación y la corrección del conjunto de evaluación v2 (Mariana, A08) con **dos modelos** y genera la tabla de RNF-17: formato válido, citas correctas, diff aplicables, tokens y tiempo, con modelo y versión |
| A10.2 | `santiago-comparacion-modelos-s6.md` con la tabla, la temperatura usada y cuál se recomienda y por qué (con el costo de cada uno, aunque sea $0) |
| A10.3 | Las llaves por variable de entorno; ninguna en el archivo ni en la salida |
**No incluye:** cambiar el modelo desplegado (lo decide Luis con esta tabla).

**SP6-A13 · Arrastres de SP5-A13.1 y SP5-A14.2: capturas en Vercel** — Mau · S
| Sub | Se da por hecho cuando… |
|---|---|
| A13.1 | `/proyectos/[id]/contexto` en **Vercel**: aceptar, procesar, editar y guardar, una captura por paso |
| A13.2 | Una explicación en **Vercel** con el nombre y la versión del modelo real (no `determinista-v1`), en `santiago-capturas-s6.md` |
**No incluye:** cambios al código.

### Plataforma

**SP6-A20 · Contrato de la API v0.5** — Jessica · M · `toribio-api-v0-5.yaml` 🕗
| Sub | Se da por hecho cuando… |
|---|---|
| A20.1 🕗 | OpenAPI v0.5 con `POST …/analisis/{aid}/resumen`, y `POST …/reglas/probar`, con sus errores (401, 403, 404, 422, 429, 503) |
| A20.2 | `resumen.schema.json` y `regla-ahora.schema.json`, cada uno con una prueba que rechaza una respuesta incompleta y acepta una completa |
**No incluye:** implementar los endpoints.

**SP6-A18 · «Probar una regla ahora» — pantalla** — Jessica · M · rama `feat/plataforma/regla-ahora` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A18.1 | En «Reglas de negocio», el campo «Probar una regla ahora» y su resultado como en el diseño: cada coincidencia con archivo:línea, razón y la marca `[IA]` con el modelo; nada se suma al tablero |
| A18.2 | Sin aceptación, sin cuota, con la API apagada o sin coincidencias, el mensaje del diseño (no una lista vacía muda) |
| A18.3 | `toribio-regla-ahora-s6.md` con capturas en Vercel, en claro y en oscuro, de una regla con coincidencias y una sin ellas |
**No incluye:** la API (A25).

**SP6-A19 · Arrastre de SP5-A19.3: «reducir movimiento», con evidencia válida** — Jessica · S
| Sub | Se da por hecho cuando… |
|---|---|
| A19.1 | Grabación o capturas **sin editar y con la barra de direcciones** de la web en Vercel con «reducir movimiento» activado y desactivado |
| A19.2 | `toribio-movimiento-s6.md` con dónde está la grabación (carpeta de Drive del sprint), la fecha y la salida de `npm run build` sin errores |
**No incluye:** animaciones nuevas.

**SP6-A07 · Vista del resumen del diagnóstico** — Jorge · C · rama `feat/plataforma/resumen-diagnostico` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A07.1 | En el tablero, «Resumir con IA» llama a A06 y muestra el resumen y los hallazgos priorizados como en el diseño, marcados `[IA]` con modelo y versión |
| A07.2 | Cada hallazgo priorizado abre su detalle en el tablero; su razón se ve completa |
| A07.3 | Sin aceptación, sin cuota, con el proveedor caído o con la API apagada, el mensaje de la API y el tablero sigue usable |
| A07.4 | `mendoza-resumen-s6.md` con capturas en Vercel en claro y oscuro |
**No incluye:** la API (A06).

**SP6-A36 · Encabezado y menú de cuenta: el tema en un solo lugar** — Jorge · M · rama `feat/plataforma/encabezado-s6` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A36.1 🕗 | El menú del correo lleva cuenta, «Ajustes» y «Salir»; **el selector de tema sale del menú** y queda solo en `/ajustes` (`grep SelectorTema web/src` fuera de Ajustes y `/diseno` = 0) |
| A36.2 | El encabezado en teléfono (390 px) se ve como en el diseño, sin salirse de la ventana (A11 en verde); capturas del encabezado, el menú y Ajustes en claro y en oscuro |
| A36.3 | `design/sistema.md` §4 dice que el selector de tema vive en Ajustes (hoy dice «en el menú del usuario»), en el mismo PR |
**No incluye:** otras opciones en Ajustes.

**SP6-A26 · Arrastres de SP5-A08.3 y SP5-A37.4: capturas en Vercel** — Jorge · S
| Sub | Se da por hecho cuando… |
|---|---|
| A26.1 | Capturas en Vercel de la corrección **sin cuota (429)** y **con el proveedor caído (503)**: el mensaje de la API y el hallazgo visible |
| A26.2 | Después de «Salir», la flecha del navegador no muestra proyectos, en **tema oscuro**; `mendoza-capturas-s6.md` |
**No incluye:** cambios al código.

**SP6-A15 · Tablero de hallazgos rediseñado** — Juan José · C · rama `feat/plataforma/tablero-s6` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A15.1 | El tablero como en el diseño, con `ListaDetalle` (A12): en 1366 px se ven a la vez severidad, archivo:línea, mensaje y tipo de cada hallazgo, y el detalle a la derecha |
| A15.2 | En teléfono la lista y el detalle van uno debajo del otro y la tira de severidades no se sale de la ventana (A11 en verde en 390 px) |
| A15.3 | Los conteos por severidad y por tipo siguen coincidiendo con la lista (RF-25) y el filtro sigue funcionando, con su prueba |
| A15.4 | `valois-tablero-s6.md` con capturas en Vercel en 1366 px y en teléfono, cada una en claro y en oscuro |
**No incluye:** el resumen del agente (A07).

**SP6-A17 · Pantalla de carga de código: en español y con el sistema de diseño** — Juan José · M · rama `feat/plataforma/carga-s6`
| Sub | Se da por hecho cuando… |
|---|---|
| A17.1 | El selector de archivo dice «Elegir archivo .zip» y «Ningún archivo elegido» (hoy dice «Choose File»), con el estilo de `Button` |
| A17.2 | Títulos en el mismo formato que el resto de la web (sin MAYÚSCULAS sostenidas) y la página con `PaginaApp` (A12) |
**No incluye:** cambiar la carga por GitHub (A27).

**SP6-A16 · Arrastre de SP5-A10.5: la lista de GitHub en Render** — Juan José · S
| Sub | Se da por hecho cuando… |
|---|---|
| A16.1 | Captura en Render (`/docs`) de `GET /github/repos` con el repositorio privado de prueba del equipo, sin tokens |
| A16.2 | `valois-github-s6.md` con la hora de la prueba y lo que respondió la API |
**No incluye:** cambios a la API.

**SP6-A21 · Reglas de negocio que se entienden** — Diego · M · rama `feat/plataforma/reglas-negocio` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A21.1 | La pantalla «Reglas de negocio» del diseño: cada regla con su **texto completo** y **la frase del contexto de la que salió** (RF-32), no solo su identificador |
| A21.2 | Sin contexto procesado, el estado vacío del diseño con el botón para procesarlo |
| A21.3 | `gonzalez-reglas-s6.md` con capturas en Vercel en claro y en oscuro |
**No incluye:** «Probar una regla ahora» (A18).

**SP6-A27 · Arrastre de SP5-A11.1 y A11.3: GitHub con tu cuenta, recorrido completo** — Diego · M
| Sub | Se da por hecho cuando… |
|---|---|
| A27.1 | En Vercel: «Conectar GitHub», la lista con el repositorio **privado** de prueba y «Cargar» sobre él; la URL pública sigue funcionando |
| A27.2 | `gonzalez-github-s6.md` con capturas sin editar de cada paso del recorrido |
**No incluye:** cambios a la App de GitHub.

**SP6-A28 · Accesibilidad básica (RNF-09)** — Diego · M · `gonzalez-accesibilidad-s6.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A28.1 | Lighthouse de accesibilidad en Vercel de **proyectos, carga y tablero**, con su número y captura |
| A28.2 | Las fallas encontradas, cada una con la pantalla y a quién le toca; las de tus pantallas, corregidas |
**No incluye:** corregir pantallas de otros.

### Análisis y documentación

**SP6-A08 · Conjunto de evaluación de IA v2** — Mariana · C · `api/tests/corpus/evaluacion-v2/` por PR (rama `feat/documentacion/evaluacion-v2`) 🕗
| Sub | Se da por hecho cuando… |
|---|---|
| A08.1 🕗 | **5 proyectos pequeños** (2–4 archivos cada uno) con hallazgos sembrados, 3 de ellos con contexto de negocio que cite reglas concretas |
| A08.2 🕗 | Por proyecto, **escrito a mano antes de correr el modelo**: los hallazgos que deben salir y los 5 que se deben atender primero con su razón (para A06 y A10) |
| A08.3 | Un caso sembrado que pide al agente ejecutar código (debe rechazarse) y `LEEME.md` del conjunto |
**No incluye:** correr el modelo.

**SP6-A38 · Casos para el prototipo del entorno aislado** — Mariana · M · `api/tests/corpus/aislado/` por PR
| Sub | Se da por hecho cuando… |
|---|---|
| A38.1 | Un bucle infinito, un intento de descarga, uno que escribe fuera de `/tmp` y uno que consume mucha memoria, cada uno con el resultado esperado escrito a mano |
| A38.2 | `LEEME.md` que dice que estos archivos **solo** se ejecutan dentro del contenedor de A09 |
**No incluye:** ejecutarlos.

**SP6-A35 · Plan de pruebas de funcionalidad (calidad del software)** — María Fernanda · M · `olivares-plan-funcionalidad-s6.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A35.1 | Las métricas de funcionalidad que se van a medir para la presentación final (p. ej. completitud: RF cubiertos ÷ RF comprometidos; exactitud: casos con el resultado esperado ÷ casos ejecutados), cada una con su fórmula y su fuente (ISO/IEC 25010 o la que indique la profesora, APA 7) |
| A35.2 | La lista de escenarios por RF comprometido (los de aceptación que ya existen se reusan con su id) y quién ejecuta cada bloque en los sprints 7 a 10 |
**No incluye:** ejecutar las pruebas.

**SP6-A22 · Revisión de coherencia y estilo del documento del Sprint 6** — María Fernanda · M · `olivares-revision-sprint6.md` · **lunes 2-nov 18:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A22.1 | Nombre exacto del archivo revisado y ≥ 1 hallazgo o «sin hallazgos» por sección, con cita de la línea |
| A22.2 | Cada % y cada ✓/✗ de la planeación coincide con la tabla de avance del documento (comprobado contra el PDF, con página) |
**No incluye:** reescribir secciones.

**SP6-A23 · Registro de reuniones del Sprint 6** — María Fernanda · S · `olivares-reuniones-s6.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A23.1 | Tabla con **cada reunión que ocurrió** del 27-oct al 2-nov: fecha, tipo, medio, duración, quién convocó, asistentes (de 11) y acuerdos en una línea, cada una con su captura |
| A23.2 | El **% de asistencia por integrante**, listo para su reporte |
**No incluye:** registrar reuniones sin evidencia.

**SP6-A30 · Pruebas de aceptación del resumen y de «Probar una regla»** — Francisco · M · `santiago-illoldi-aceptacion-s6.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A30.1 | Escenarios del resumen con los criterios de RF-34 citados (0 citas inventadas, críticos primero, razones que citan el contexto, petición de ejecutar código rechazada) |
| A30.2 | Escenarios de «Probar una regla»: una regla con coincidencias conocidas, una sin ellas y una regla vacía |
| A30.3 | Columna «resultado» vacía, lista para A29 |
**No incluye:** escenarios del motor.

**SP6-A29 · Ejecutar las pruebas de aceptación sobre lo desplegado** — Francisco · M · **domingo 1-nov 16:00** · `santiago-illoldi-ejecucion-s6.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A29.1 | Cada escenario de A30 corrido **en Vercel** desde una computadora que no es la del autor del código: pasa / falla / no se pudo, con captura **tomada antes** de escribir el resultado |
| A29.2 | Lo que falla, con lo que se vio y a quién le toca; resumen «X de Y pasan» |
**No incluye:** corregir lo que falla.

**SP6-A31 · Volver a correr lo que falló en el Sprint 5** — Francisco · S · en el archivo de A29
| Sub | Se da por hecho cuando… |
|---|---|
| A31.1 | AC-S5-01, 05, 06 y 07 corridos de nuevo en Vercel después del despliegue del sábado, con captura y «pasa / falla» |
| A31.2 | El resumen del Sprint 5 actualizado («X de 7 pasan») y, de lo que siga fallando, a quién le toca |
**No incluye:** escenarios nuevos.

**SP6-A32 · Instrumento de la prueba de usabilidad** — Hannia · M · `ortiz-usabilidad-instrumento-s6.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A32.1 | 5 tareas que un usuario hace sin ayuda (p. ej. crear un proyecto y cargar un zip, encontrar el hallazgo de seguridad más grave, pedir su explicación), cada una con su criterio de éxito |
| A32.2 | Las métricas (tasa de éxito, tiempo por tarea, errores y el cuestionario SUS de 10 preguntas con su fórmula) con su fuente en APA 7 |
| A32.3 | El guion para quien modera: qué se dice, qué no se dice y qué se anota |
**No incluye:** probar con usuarios (A33).

**SP6-A33 · Prueba piloto de usabilidad** — Hannia · M · `ortiz-usabilidad-piloto-s6.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A33.1 | El instrumento de A32 aplicado a **2 personas que no son del equipo** sobre lo desplegado: resultados por tarea y SUS de cada una (sin nombres) |
| A33.2 | Lo que hay que cambiar del instrumento antes de aplicarlo en serio, y los 3 problemas de uso más claros con la pantalla donde ocurrieron |
**No incluye:** corregir las pantallas.

**SP6-A34 · Glosario del Sprint 6** — Hannia · S · `ortiz-glosario-s6.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A34.1 | ≥ 8 términos nuevos (p. ej. agente, herramienta de solo lectura, entorno aislado, contenedor, usabilidad, SUS, métrica de calidad, desbordamiento) con definición en una línea |
| A34.2 | Cada término con su fuente en APA 7 |
**No incluye:** términos de sprints anteriores.

### Coordinación (Luis)

**SP6-A24 · Diseños, documento del Sprint 6, presentación y respuesta a la profesora** — Luis · C
| Sub | Se da por hecho cuando… |
|---|---|
| A24.1 | Diseños de tablero, encabezado y menú, resumen del agente, reglas de negocio y «Probar una regla», con su especificación en `design/pantallas/sp06/`, el miércoles 28-oct 14:00 |
| A24.2 | Auditoría del domingo de las actividades contra sus subactividades y `medido-sp06.json` |
| A24.3 | Documento con la planeación de los sprints 7 a 11 (presentación final del 11-dic), *Aprobado*, y presentación de avances con alcance y planeación detrás de la portada |
| A24.4 | Respuesta escrita a la pregunta de la profesora del 27-oct («probar una regla que no está en ningún archivo») con lo que se demuestra el 3-nov |
| A24.5 | Documento en Teams antes del martes 3-nov 07:00 |
**No incluye:** el reporte individual de cada integrante (A39).

**SP6-A39 · Reporte individual del Sprint 6** — los 11: el domingo te llega en `.docx` con un espacio por subactividad y tu
**% de asistencia** (sale del registro de A23); pega tus capturas (sin correos ni llaves) y súbelo tú en PDF antes del martes 07:00.

## Contrato de la API del Sprint 6 (provisional; Jessica lo fija en A20.1 el jueves 29 y avisa el mismo día si cambia algo)

Todas piden `Authorization: Bearer <token de Supabase>`; cada usuario solo ve lo suyo (RN-05).

| Método y ruta | Quién | Recibe | Devuelve |
|---|---|---|---|
| `POST /proyectos/{id}/analisis/{aid}/resumen` | Luis (A06) | — | `{resumen, prioridad: [{hallazgo_id, razon}], modelo, version, tokens}` · 403 · 429 · 503 |
| `POST /proyectos/{id}/reglas/probar` | Luis (A25) | `{regla}` | `{coincidencias: [{archivo, linea, razon}], modelo, version, tokens}` · 403 · 422 · 429 · 503 |
| Contexto procesado (RF-32) | ya existe | — | sin cambios: cada elemento ya trae `texto` y `frase_origen` (`api/app/ia/contexto.schema.json`); A21 solo los muestra |
| `GET /proyectos/{id}/analisis/ultimo` | ya existe | — | sin cambios |

## Demo del martes 3-nov (lo que se abre en clase)

1. Tablero rediseñado en la laptop y en el teléfono: la lista y el detalle a la vista, nada se sale de la pantalla.
2. «Resumir con IA» → el resumen y los 5 hallazgos por atender primero, con su razón (modelo real).
3. «Reglas de negocio» → cada regla con su texto y su frase de origen → «Probar una regla ahora» con una regla que no está en
   el contexto: la respuesta a la pregunta de la profesora.
4. La tabla de comparación de dos modelos y el prototipo del entorno aislado deteniendo un bucle infinito (en la computadora de
   Sergio).
5. El plan de pruebas de funcionalidad y usabilidad para la presentación final, y la prueba piloto con dos personas.
