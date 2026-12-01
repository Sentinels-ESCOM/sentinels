# Insumos del Sprint 8 — `docs/insumos/sprint-08/`

**Sprint 8: martes 10-nov al martes 17-nov de 2026.** Tema: **comprobar con números que lo que propone la IA funciona, y que
el usuario sepa en todo momento qué está pasando.** En el Sprint 7 el sistema aprendió a proponer hasta tres alternativas de
corrección con su porqué y su validación; este sprint se **mide**: cuántas recomendaciones de la IA conservan el
comportamiento y cuántas lo rompen, cuántas pruebas generadas detectan una corrección saboteada y cuánto más rápido corre el
código optimizado (RF-20). Además entra lo que pidió la profesora el 4-nov: **indicadores de estado en toda la aplicación**
(cargando, procesando, consultando a la IA, error con «Reintentar»), y se cierran los arrastres del Sprint 7. Aquí entrega cada
integrante sus insumos, un commit por archivo: el commit es tu evidencia. Si esa semana no puedes usar git, mándaselo a Luis
por WhatsApp y él lo sube (se anota quién y por qué).

> **Versión 1 · martes 10-nov (S032).** En este documento «Luis» es Luis Fernando Martínez González (líder). Los ids no se
> renumeran nunca (R11): SP8-A01…A09 conservan lo que decía la planeación del documento del Sprint 7; SP8-A01 y SP8-A02 ya se
> hicieron en el Sprint 7 (SP7-A12 y SP7-A06) y SP8-A03 también (SP7-A17): sus ids no se reusan. Lo nuevo empieza en SP8-A10.
> **La profesora revisó el Sprint 7 el martes 10-nov sin observaciones; el miércoles 11-nov presentan todos los equipos sus
> avances.** Si ese día pide algo que cambie este documento, sale la versión 1.1 ese mismo día y el grupo recibe qué cambió y
> para quién. **También sale la 1.2 el jueves 12-nov con el resultado del voto del servidor** (SP8-A09).
>
> **Versión 1.1 · miércoles 11-nov (S033).** El 11-nov **no hubo revisión** (el equipo no pasó). Luis agrega a sus tareas
> **SP8-A31** (navegación, inicio con resumen, portada, página «no encontrada» y pie) y **SP8-A32** (editor de código dentro
> de cada proyecto), con su diseño en `design/pantallas/sp08/` (README §6–§10); y queda decidido que **una consulta de IA que
> falla no descuenta cuota** (tope de 20 fallidas al día). **Para Jorge, Diego y Juan José:** la barra y el inicio cambian;
> actualicen su rama desde `develop` en cuanto Luis avise que está integrado. Nadie más cambia de tareas.

## Fechas

| Cuándo | Qué |
|---|---|
| **Miércoles 11-nov** | Presentación de avances del Sprint 7 de todos los equipos. Si la profesora pide algo, versión 1.1 de este documento y de la guía el mismo día |
| **Jueves 12-nov 12:00** | **Diseño de Luis** en `design/pantallas/sp08/`: los estados de la aplicación y la vista de tiempos, con imagen, fuente y especificación |
| **Jueves 12-nov 20:00** | Las piezas de las que dependen otros (🕗 en la tabla): contrato v0.8 (Jessica), validación local con Docker probada (Sergio), corpus de tiempos (Mariana). **Y el voto del servidor** (todos, en el grupo) |
| **Viernes 13-nov 18:00** | Reunión del equipo completo por Google Meet (20–30 min): qué llegó el jueves, qué bloquea, % real. Convoca Luis; la registra María Fernanda (SP8-A26) |
| **Sábado 14-nov 20:00** | **Todo lo demás.** Es la fecha que manda |
| **Sábado 14-nov 22:00** | Luis despliega web y API con lo integrado (el despliegue va **antes** de las pruebas) |
| **Domingo 15-nov 16:00** | SP8-A04 y SP8-A21 (Francisco) sobre lo desplegado |
| **Lunes 16-nov 18:00** | SP8-A25 (María Fernanda) sobre el borrador del documento |
| **Martes 17-nov 07:00** | Documento en Teams (Luis) y **tu reporte individual en Teams (tú)**, con tu **% de asistencia**. *(Fecha provisional: la tarea del Sprint 8 todavía no está publicada en Teams; se confirma cuando salga.)* |

Lo que llegue después entra como «recibido fuera de fecha». Lo que no llegue se reporta en 0 %. *«Prefiero ver un 0 % en una
asignación que un 100 % que no es real»* (profesora, 29-sep).

## Lo que cambió para este sprint

1. **Lo que pidió la profesora el 4-nov** (`requerimientos/enunciado-de-la-maestra.md` §12.1): *«cómo le dan al usuario la
   información de qué algo está pasando […] cuando hay un error o cuando es una acción que se esté ejecutando»*, *«el cargando,
   procesando o espera un momento»*, y ante un error del proveedor *«se está intentando conectar […] no se conectó»*. Entra
   como **SP8-A08** (Jorge, la base y las pantallas de IA), **SP8-A18 a A20** (Diego, subir, analizar y el servidor dormido) y
   **SP8-A14** (Jessica, que cada error de la API traiga un código para que la web sepa qué decir). Lo diseña Luis (SP8-A10.1).
   La prueba de usabilidad del cierre (Sprint 11) lo va a medir.
2. **La IA del sprint se mide, no solo se muestra** (planeación, SP8-A05 y SP8-A06): con el conjunto de validación de Mariana
   (10 funciones, cada una con una corrección correcta y una saboteada) y el modelo real, cuántas recomendaciones **conservan**,
   cuántas **rompen** y cuántas pruebas generadas **detectan el sabotaje**, por eje (buenas prácticas, seguridad, optimización).
3. **Medir la mejora con tiempos (RF-20)**, que pasó del Sprint 7: el entorno aislado corre la función original y la optimizada
   con la misma entrada varias veces y da la mediana de cada una. Sin entorno o sin entrada fija dice **«no medido»** con su
   razón, nunca un número inventado (SP8-A07 Sergio, SP8-A15 Juan José, SP8-A22 Mariana).
4. **El entorno aislado en un servidor (SP8-A09) — lo decide el equipo con un voto** (cuesta dinero, compuerta). Opciones medidas
   por Sergio el 5-nov (`docs/insumos/sprint-07/vera-entorno-s7.md`): **Fly.io Machines** ≈ USD 2.19 al mes (256 MB) a 3.69 (512
   MB), se cobra por uso; **DigitalOcean Droplet** USD 6 al mes, encendido siempre. Sin servidor, en Vercel toda alternativa
   sigue saliendo «no se pudo validar» y **la demostración de «conserva» y «rompe» se hace desde la computadora de Sergio**. El
   voto cierra el **jueves 12-nov 20:00**; ese día sale la versión 1.1 con lo que se decidió.
5. **Arrastres del Sprint 7**, con su responsable: la validación con Docker de las alternativas (SP7-A11.5 y AC-S7-04 → SP8-A06 y
   SP8-A09.1), las razones del resumen que no citan el contexto y el registro del caso sembrado (SP7-A09 → SP8-A11), repetir
   AC-S7-07, 08 y 10 con la regla nueva de RF-18, AC-S6-04 y los escenarios del Sprint 3 (→ SP8-A21), «ninguna recomendable» y los
   conteos de «Optimización» (AC-S7-03 y AC-S7-10 → SP8-A17), los botones que no dicen «Analizar código» (usabilidad, SP7-A10.3 →
   SP8-A19) y la comparación de dos modelos que no se pudo volver a correr (SP7-A08 → SP8-A12).
6. **Lo que se cae (orden de sacrificio):** el selector de modelo de SP7-A08 (#283) no entra; el modelo desplegado sigue siendo el
   de ADR-0005.
7. **Sigue vigente:** las pantallas las diseña Luis y quien implementa no cambia el diseño; conflictos en tu rama y en tu
   computadora; PR solo con la CI en verde (incluida la prueba de desbordamiento); cero `dark:` y cero colores escritos a mano;
   `globals.css` no se edita a mano; dos cuentas = dos navegadores; capturas con la barra de direcciones y sin editar; el código
   del usuario jamás se ejecuta ni se importa en la API.

## Cómo se repartió (carga equitativa)

**S** sencilla (≈ 1–2 h) = 1 punto · **M** media (≈ 2–4 h) = 2 · **C** compleja (≈ 4–8 h, código con pruebas o algo de lo
que dependen otros) = 3. Meta: **5–6 puntos por persona**. Luis lleva además la coordinación y el diseño (SP8-A10). **v1.1:** A31 y A32 son
voluntarias de Luis (11-nov) y pasan del tope de voluntarios (9–10 puntos, máximo dos C): excepción decidida por él y
anotada aquí; no cambia la carga de nadie más.

| Persona | Subequipo | Actividades (carga) | Puntos |
|---|---|---|---|
| Luis | Núcleo | A10 (C) · A06 (C) · A11 (M) · A31 (M) · A32 (C) | 13 |
| Sergio | Núcleo | A09 (C) · A07 (C) | 6 |
| Mau | Núcleo | A05 (C) · A12 (M) | 5 |
| Jorge | Plataforma | A08 (C) · A16 (M) | 5 |
| Jessica | Plataforma | A13 (M) · A14 (C) | 5 |
| Juan José | Plataforma | A15 (C) · A17 (M) | 5 |
| Diego | Plataforma | A18 (M) · A19 (S) · A20 (M) | 5 |
| María Fernanda | Análisis y doc. | A24 (M) · A25 (M) · A26 (S) | 5 |
| Francisco | Análisis y doc. | A04 (M) · A21 (C) | 5 |
| Mariana | Análisis y doc. | A22 (C) · A23 (M) | 5 |
| Hannia | Análisis y doc. | A28 (C) · A27 (M) · A29 (S) | 6 |

**No entra en este sprint:** el selector de modelo (#283) · aplicar una corrección al proyecto del usuario: nunca (se muestra,
no se aplica) · el entorno aislado en el servidor si el equipo no aprueba el costo · reintentos automáticos que gasten más de una
consulta de la cuota · exportar, historial y administración (RF-26…RF-28): Sprint 9 · dependencias vulnerables (RF-17) como
función nueva (solo su escenario de aceptación, SP8-A04.3) · bucles anidados de RF-18 · pruebas de estrés y carga.

## Reglas de esta carpeta

1. Tu archivo va en `docs/insumos/sprint-08/` con **exactamente** el nombre que dice tu actividad.
2. **Ni boletas, ni correos reales, ni llaves, ni contraseñas, ni tokens** en archivos, capturas ni mensajes del grupo. Antes de
   cada commit: `git grep -nE "AIza|AQ\." -- docs api web` debe salir vacío.
3. **Código: una rama por actividad** `feat/<subequipo>/<tema>` y PR a `develop`. **Nadie empuja directo a `develop`.**
   Integran Luis o Jorge, **con la CI en verde**. Un conflicto se resuelve en tu rama y en tu computadora. El PR lleva la salida
   de `pytest` o de `npm run build` y, si toca `web/`, la de la prueba de desbordamiento.
4. **El código que suben los usuarios jamás se ejecuta ni se importa en la API.** Correr pruebas, aplicar una alternativa y medir
   tiempos pasa **solo** dentro del entorno aislado.
5. **Toda pantalla nueva dice qué se ve mientras espera, con la API apagada, con el servicio de IA caído y sin entorno aislado**
   (un mensaje del diseño, nunca datos simulados ni una pantalla en blanco).
6. **Todo lo que solo una cuenta debe poder hacer lleva su prueba con dos cuentas** (la cuenta B no puede).
7. **Una redacción cuenta cuando su texto está en el documento**: escríbela para pegarse tal cual (sin «yo», con ids).
8. Si una subactividad no se puede hacer, **escribe por qué** en tu archivo antes del corte.
9. **`web/src/app/globals.css` no se edita a mano**: se genera desde `design/tokens/` con `npm run tokens`.
10. **Una pantalla se implementa como está en su diseño** (`design/pantallas/sp08/`). Lo que no se pueda, se pregunta a Luis
    **antes** de cambiarlo, por escrito. Cada pantalla se entrega con su captura en claro y en oscuro junto a la imagen del diseño.
11. **Una captura cuenta si muestra la barra de direcciones y no está editada** (sin recortes ni texto agregado).
12. **Los esperados se escriben a mano antes de correr el modelo o de medir** (corpus de Mariana y escenarios de Francisco).
13. **Un número medido lleva con qué se midió, cuándo y dónde** (modelo y versión, computadora o servidor, fecha y hora). Un
    tiempo sin el número de corridas no cuenta.

## Orden de integración

1. **Primero** el contrato v0.8 (SP8-A13.1, Jessica) antes del jueves 12-nov 20:00, y el corpus de tiempos (SP8-A22.1, Mariana).
2. Después la API: SP8-A14 (Jessica, códigos de error) → SP8-A07 (Sergio, tiempos) → SP8-A11 (Luis); SP8-A09 (Sergio) va aparte.
3. La web al final: SP8-A08 (Jorge) primero, porque Diego (A18–A20) y Juan José (A15) usan sus componentes de estado; todos
   programan con la API simulada desde el jueves y se ponen al día con `develop` en su computadora antes de abrir su PR.
4. Integran Luis o Jorge, una rama a la vez, con la CI en verde.

## Qué entrega cada quien

🕗 = jueves 12-nov 20:00 (otros dependen de eso). Lo demás: sábado 14-nov 20:00 salvo que diga otra fecha.

### Núcleo

**SP8-A06 · Medición de las recomendaciones del modelo validadas en el entorno aislado (RF-19, RF-33, RNF-17) — la IA del sprint** — Luis · C · `martinez-recomendaciones-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A06.1 | Un comando corre el conjunto de validación (SP7-A23, 10 funciones) con el modelo real y guarda por función las alternativas, sus tres revisiones, su validación y la recomendada, con modelo, versión, tokens y tiempo; ninguna llave en la salida |
| A06.2 | Corrido con el entorno aislado **encendido** (Docker en la computadora de Sergio o el servidor de SP8-A09): tabla por eje (buenas prácticas, seguridad, optimización) con cuántas alternativas conservan, cuántas rompen y cuántas no se pudieron validar, y cuántas funciones tienen recomendada |
| A06.3 | Arrastre de SP7-A11.5: las alternativas de `martinez-alternativas-s7.md` validadas con Docker, y la corrección saboteada de Mariana sale «rompe» (AC-S7-04) |
| A06.4 | `martinez-recomendaciones-s8.md` con la tabla, de dónde salió cada número y lo que no se pudo medir y por qué |
**No incluye:** cambiar el modelo desplegado; generar o medir las pruebas generadas (A05 Mau); el servidor (A09 Sergio).

**SP8-A11 · Arrastre de SP7-A09: razones del resumen que citan el contexto y registro del caso sembrado** — Luis · M · rama `fix/nucleo/resumen-contexto`
| Sub | Se da por hecho cuando… |
|---|---|
| A11.1 | En los 3 proyectos con contexto del conjunto v2, las razones del resumen (RF-34) citan una regla del contexto cuando hay una relacionada: de 0 de 5 (AC-S6-03, 8-nov) a al menos 3 de 5, medido con el modelo real |
| A11.2 | La petición de ejecutar código del caso sembrado deja una línea en el registro del servicio desplegado (Render → Logs) con fecha, proyecto y herramienta pedida (AC-S6-04), con su prueba automática |
| A11.3 | `martinez-resumen-s8.md` con la medición antes y después y la línea del registro (sin datos personales) |
**No incluye:** cambiar la pantalla del resumen.

**SP8-A10 · Diseño de los estados y de la vista de tiempos, documento del Sprint 8 y presentación** — Luis · C
| Sub | Se da por hecho cuando… |
|---|---|
| A10.1 | Diseño de los estados de la aplicación en `design/pantallas/sp08/` el jueves 12-nov 12:00: cargando, procesando con su etapa, consultando a la IA, «intentando conectar» y «no se conectó» con «Reintentar», servidor despertando y entorno aislado no disponible, aplicados a inicio, subir, analizar, detalle del hallazgo y resumen |
| A10.2 | Diseño de la vista de tiempos antes y después (RF-20) y de «no medido», en la misma carpeta y fecha |
| A10.3 | Auditoría del domingo contra las subactividades y `medido-sp08.json` |
| A10.4 | Documento *Aprobado* y presentación de avances con alcance y planeación detrás de la portada; documento en Teams antes del martes 17-nov 07:00 |
**No incluye:** el reporte individual de cada integrante (A30).

**SP8-A31 · Navegación, inicio con resumen, portada y página «no encontrada» (v1.1, Luis 11-nov)** — Luis · M · rama `feat/nucleo/navegacion-inicio` · diseño en `design/pantallas/sp08/` §6–§9
| Sub | Se da por hecho cuando… |
|---|---|
| A31.1 | En todas las pantallas «Sentinels» de la barra es un enlace: con sesión lleva a `/inicio`, sin sesión a `/`; la navegación dice «Inicio · Proyectos · Ajustes» con la página activa marcada; con su prueba automática |
| A31.2 | `/inicio` como en el diseño (§6) con datos reales de la API: tira de hallazgos por severidad, proyectos recientes, consultas de IA de hoy, estado del servicio, accesos y actividad, y su estado vacío; al iniciar sesión se llega ahí; con su prueba |
| A31.3 | Portada pública en `/` (§7) que manda a `/inicio` si hay sesión, página «no encontrada» (§8) y pie con la versión de la web y del motor (§9) |
| A31.4 | Desplegado y `martinez-navegacion-s8.md` con capturas en claro y en oscuro junto a cada imagen del diseño |
**No incluye:** historial, búsqueda y exportar (Sprint 9); cambiar el tablero de hallazgos o los estados de A08, A18 y A20.

**SP8-A32 · Editor de código dentro de cada proyecto (v1.1, Luis 11-nov)** — Luis · C · rama `feat/nucleo/editor-codigo` · diseño en `design/pantallas/sp08/` §10
| Sub | Se da por hecho cuando… |
|---|---|
| A32.1 | La API devuelve el contenido de un archivo del proyecto y guarda los cambios como una versión nueva sin perder la anterior, con los mismos límites que un archivo subido; otra cuenta no puede leer ni guardar (prueba negativa con dos cuentas) y el código nunca se ejecuta ni se importa en la API |
| A32.2 | En `/proyectos/[id]/codigo` el editor del diseño: árbol de archivos, números de línea y resaltado, marcas de los hallazgos en el margen, cambios sin guardar marcados, «Descartar», «Guardar versión» y aviso al salir sin guardar; con sus pruebas |
| A32.3 | «Guardar y analizar» analiza la versión guardada y los hallazgos del archivo cambian, probado en la web desplegada |
| A32.4 | `martinez-editor-s8.md` con las capturas, las pruebas y la migración aplicada (nombre y fecha) |
**No incluye:** ejecutar el código, autocompletado o IA dentro del editor, editar entre varias personas a la vez, archivos que no sean `.py`.

**SP8-A09 · El entorno aislado en un servidor (si el equipo aprueba el costo, SP7-A03.4)** — Sergio · C · rama `feat/nucleo/entorno-servidor` · `vera-servidor-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A09.1 🕗 | Arrastre de PA-031.2: un script probado en tu computadora corre con Docker la validación de las alternativas y la saboteada de Mariana sale «rompe»; instrucciones para que otra persona del equipo lo corra en la suya, con la salida pegada |
| A09.2 | Si el equipo aprueba el costo (voto del jueves 12-nov 20:00): el entorno aislado corre como servicio fuera de Render, sin red dentro del contenedor y con sus límites, y solo acepta peticiones con su token (sin token responde 401, con su prueba). Si no se aprueba: la versión 1.1 dice qué la sustituye |
| A09.3 | La API desplegada lo llama con una variable de entorno; con el servicio apagado o dormido la validación dice «no se pudo validar» con su razón, nunca un número; el tiempo de arranque en frío medido |
| A09.4 | `vera-servidor-s8.md` con el costo real, el tiempo de arranque medido, cómo se apaga y quién tiene el token (sin escribirlo) |
**No incluye:** pagar sin el voto del equipo; medir tiempos de una optimización (A07).

**SP8-A07 · Medición de la mejora con tiempos antes y después en el entorno aislado (RF-20, API)** — Sergio · C · rama `feat/nucleo/tiempos`
| Sub | Se da por hecho cuando… |
|---|---|
| A07.1 | Una función corre la función original y la optimizada **dentro del entorno aislado** con la misma entrada fija, varias veces (al menos 5), y devuelve la mediana de cada una, la mejora en % y el número de corridas |
| A07.2 | Sin entorno aislado, sin entrada fija o con el tiempo agotado devuelve «no medido» con su razón, nunca un número; una prueba por caso |
| A07.3 | Las alternativas de los hallazgos de optimización traen sus tiempos en el formato del contrato v0.8, integrado a `develop` |
| A07.4 | `vera-tiempos-s8.md` con la tabla del corpus de tiempos de Mariana (SP8-A22): original, optimizada, mejora y corridas, con la computadora donde se midió |
**No incluye:** la vista de tiempos (A15 Juan José); bucles anidados.

**SP8-A05 · Medición de las pruebas generadas: cuántas pasan sobre el original y cuántas detectan el sabotaje (RF-22, RNF-17)** — Mau · C · `santiago-pruebas-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A05.1 | Con el modelo real, para las 10 funciones del conjunto de validación: cuántas pruebas generó el modelo, cuántas pasan sobre el original y cuántas se descartaron |
| A05.2 | Con las que sobrevivieron, cuántas funciones detectan la corrección saboteada (al menos una prueba falla) y cuántas no: tasa de detección del sabotaje |
| A05.3 | La misma medición con las pruebas escritas a mano de Mariana, para comparar contra las generadas |
| A05.4 | `santiago-pruebas-s8.md` con las tablas, modelo, versión, tokens, tiempo y la computadora donde corrió el entorno aislado |
**No incluye:** mejorar la instrucción que genera las pruebas (si sale baja, se reporta el número y se propone el cambio).

**SP8-A12 · Arrastre de SP7-A08: comparación de dos modelos que se puede volver a correr** — Mau · M · rama `feat/nucleo/comparacion-modelos`
| Sub | Se da por hecho cuando… |
|---|---|
| A12.1 | El comando que genera la tabla de RNF-17 está integrado a `develop` por PR, lee las llaves solo de variables de entorno y su `--ayuda` dice cómo correrlo |
| A12.2 | Otra persona del equipo lo corre en su computadora y obtiene la misma tabla (formato válido, citas correctas, diff aplicables, tokens y tiempo), con su salida pegada |
| A12.3 | `santiago-comparacion-s8.md` con las dos corridas lado a lado y qué cambió entre ellas |
**No incluye:** el selector de modelo en la web (#283, fuera del sprint).

### Plataforma

**SP8-A13 · Contrato de la API v0.8** — Jessica · M · `toribio-api-v0-8.yaml` 🕗
| Sub | Se da por hecho cuando… |
|---|---|
| A13.1 🕗 | OpenAPI v0.8 con `tiempos` en las alternativas de optimización (RF-20), `descartadas` en la respuesta de alternativas y el cuerpo de error `{codigo, mensaje}` con la lista cerrada de códigos (sección «Contrato» de este documento) |
| A13.2 | Los esquemas JSON con una prueba que rechaza una respuesta incompleta (p. ej. `tiempos` con mejora y sin corridas, o un error sin `codigo`) y acepta una completa |
**No incluye:** implementar los endpoints.

**SP8-A14 · Los errores de la API dicen qué pasó, con un código que la web entiende** — Jessica · C · rama `feat/plataforma/errores-con-codigo`
| Sub | Se da por hecho cuando… |
|---|---|
| A14.1 | Cada error de las rutas de análisis y de IA responde `{codigo, mensaje}` con un código de la lista cerrada; una prueba recorre las rutas y falla si una devuelve un error sin código |
| A14.2 | El texto crudo del proveedor del modelo o de Docker nunca llega al usuario: una prueba siembra un error crudo y afirma que no sale en la respuesta |
| A14.3 | Control rojo: con el código quitado de una ruta, la prueba falla; la salida en `toribio-errores-s8.md` |
**No incluye:** los mensajes que ve el usuario en la web (A08 Jorge, A18–A20 Diego).

**SP8-A08 · Indicadores de estado en toda la aplicación: cargando, procesando y errores (profesora, 4-nov)** — Jorge · C · rama `feat/plataforma/estados` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A08.1 | Los componentes de estado del diseño (cargando, procesando con etapa, consultando a la IA, «intentando conectar», «no se conectó» con «Reintentar», entorno aislado no disponible) en `web/src/components/`, elegidos por el `codigo` del error de la API (v0.8) |
| A08.2 | Aplicados en el detalle del hallazgo (explicación, alternativas) y en el resumen: mientras procesa el botón queda deshabilitado y un doble clic no descuenta dos consultas, con su prueba |
| A08.3 | `mendoza-estados-s8.md` con capturas en Vercel de cada estado, en claro y en oscuro, junto a la imagen del diseño |
**No incluye:** subir, analizar y el servidor dormido (A18–A20 Diego); reintentar solo, sin que el usuario lo pida.

**SP8-A16 · Pruebas automáticas de los estados** — Jorge · M · en la rama de A08
| Sub | Se da por hecho cuando… |
|---|---|
| A16.1 | vitest con la API simulada lenta, apagada, con 503 y con 429: cada caso muestra el estado y el texto del diseño |
| A16.2 | Una prueba de navegador (Playwright) del aviso de servidor dormido corre en la CI y queda en verde (PA-029.7) |
| A16.3 | Los mensajes de estado más largos entran a los datos de la prueba de desbordamiento (SP6-A11) en 390 y 1366 px, en verde |
**No incluye:** pruebas de otras pantallas.

**SP8-A15 · Vista de los tiempos antes y después (RF-20)** — Juan José · C · rama `feat/plataforma/tiempos` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A15.1 | En la alternativa de un hallazgo de optimización se ven el tiempo original, el optimizado, la mejora en % y cuántas corridas, como en el diseño |
| A15.2 | Con «no medido» se ve su razón y ningún número; con la API simulada, una prueba de cada caso |
| A15.3 | `valois-tiempos-s8.md` con capturas en Vercel en claro y oscuro junto al diseño y, si los tiempos solo se miden en la computadora de Sergio, una captura de ahí |
**No incluye:** medir los tiempos (A07 Sergio).

**SP8-A17 · Arrastres de la vista: «ninguna recomendable» y conteos de «Optimización» (AC-S7-03 y AC-S7-10)** — Juan José · M · rama `fix/plataforma/arrastres-s7`
| Sub | Se da por hecho cuando… |
|---|---|
| A17.1 | Con el escenario AC-S7-03 de Francisco se encuentra la causa (web o API): si es de la web se corrige con su prueba; si es de la API se escribe dónde está y se le avisa a Luis el mismo día |
| A17.2 | Con el corpus de optimización de Mariana, los conteos de «Optimización» del tablero coinciden con la lista y el archivo limpio da 0 (AC-S7-10), con su prueba |
| A17.3 | `valois-arrastres-s8.md` con capturas en Vercel de los dos casos |
**No incluye:** cambiar la regla que elige la recomendada (ADR-0011).

**SP8-A18 · Estados al subir código y al analizar** — Diego · M · rama `feat/plataforma/estados-subir` · diseño de Luis
| Sub | Se da por hecho cuando… |
|---|---|
| A18.1 | Al subir un zip, una URL de GitHub o código pegado, y al analizar, se ve en qué etapa va (subiendo, revisando el archivo, analizando N archivos, listo), con los componentes de SP8-A08 |
| A18.2 | Un error al subir o al analizar muestra el mensaje según el `codigo` de la API y «Reintentar»; una prueba con la API simulada lenta y con error |
| A18.3 | `gonzalez-estados-s8.md` con capturas en Vercel de cada etapa, en claro y en oscuro |
**No incluye:** cambiar los límites de entrada (ADR-0006).

**SP8-A19 · Los botones dicen lo que hacen (usabilidad, SP7-A10.3)** — Diego · S · en la rama de A18
| Sub | Se da por hecho cuando… |
|---|---|
| A19.1 | El botón que inicia el análisis dice «Analizar código» y los botones de IA dicen qué piden («Explicar con IA», «Proponer alternativas», «Generar resumen»), como en el diseño, sin romper las pruebas que los buscan por su texto |
| A19.2 | Captura antes y después en `gonzalez-estados-s8.md` |
**No incluye:** reordenar las pantallas.

**SP8-A20 · El servidor despertando en todas las páginas (arrastre de SP7-A21)** — Diego · M · rama `feat/plataforma/servidor-dormido-todo`
| Sub | Se da por hecho cuando… |
|---|---|
| A20.1 | Además del inicio, la lista de proyectos, el proyecto y el detalle del hallazgo dicen que el servidor está despertando si la API tarda más de 5 s, y muestran el error con «Reintentar» a los 90 s |
| A20.2 | Una prueba por página con la API simulada lenta y apagada |
| A20.3 | Captura en Vercel con el servidor dormido (después de 15 minutos sin uso) en `gonzalez-estados-s8.md` |
**No incluye:** pagar un plan que no duerma.

### Análisis y documentación

**SP8-A22 · Corpus de tiempos para RF-20** — Mariana · C · `api/tests/corpus/tiempos/` por PR (rama `feat/documentacion/tiempos`) 🕗
| Sub | Se da por hecho cuando… |
|---|---|
| A22.1 🕗 | **5 funciones** lentas (una por patrón de RF-18 y una de bucles anidados), cada una con su versión optimizada que da **el mismo resultado**, escrita a mano |
| A22.2 🕗 | Por función, una entrada fija (archivo o generador con semilla) de un tamaño con el que el original tarde entre 50 ms y 2 s, y una prueba que comprueba que las dos versiones dan lo mismo |
| A22.3 | `LEEME.md` del corpus con cuál esperas que sea más rápida y más o menos cuánto, escrito **antes** de que Sergio mida |
**No incluye:** medir los tiempos (A07 Sergio).

**SP8-A23 · Escenario de aceptación de RF-21: la explicación con el contexto del proyecto** — Mariana · M · `flores-explicacion-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A23.1 | Un escenario con la rúbrica de SP4-A09: el mismo hallazgo explicado con un contexto relacionado y con uno no relacionado, con lo que debe y no debe decir la explicación escrito antes de correrlo |
| A23.2 | Ejecutado en Vercel desde tu computadora, con captura tomada antes de escribir el resultado: pasa / falla / no se pudo |
**No incluye:** cambiar la instrucción de la explicación.

**SP8-A04 · Pruebas de aceptación con una recomendación correcta y una saboteada, y los RF sin escenario** — Francisco · M · `santiago-illoldi-aceptacion-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A04.1 | Escenarios de RF-23 con el criterio citado: la corrección correcta sale «conserva» y la saboteada sale «rompe N» con sus nombres (en Vercel si SP8-A09 se aprueba; si no, en la computadora de Sergio con captura) |
| A04.2 | Escenarios de RF-20 (tiempos y «no medido») y de los estados de la profesora (API lenta, servicio de IA caído, servidor dormido) |
| A04.3 | Un escenario propio para RF-33 (una corrección con sus tres revisiones) y para RF-17 (un `requirements.txt` con una versión vulnerable) |
| A04.4 | Ejecutados el domingo 15-nov 16:00 sobre lo desplegado, desde una computadora que no es la del autor del código: pasa / falla / no se pudo, con captura **tomada antes** de escribir el resultado |
**No incluye:** corregir lo que falla.

**SP8-A21 · Repetir en lo desplegado lo que no se ha podido ejecutar** — Francisco · C · **domingo 15-nov 16:00** · `santiago-illoldi-ejecucion-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A21.1 | AC-S7-07, AC-S7-08 y AC-S7-10 corridos de nuevo con la regla nueva de RF-18 (desplegada el 9-nov), con captura y «pasa / falla» |
| A21.2 | AC-S6-04 con el caso sembrado y la línea del registro de Render (SP8-A11.2), con captura |
| A21.3 | Los escenarios del Sprint 3 que nunca se repitieron en la web desplegada (AC-S3-02 a 07 y 09 a 16), con captura de cada uno |
| A21.4 | Lo que falla, con lo que se vio y a quién le toca; resumen «X de Y pasan» con la hora de cada corrida |
**No incluye:** corregir lo que falla.

**SP8-A24 · Métricas de funcionalidad al Sprint 8** — María Fernanda · M · `olivares-funcionalidad-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A24.1 | Exactitud y completitud funcional (fórmulas de SP6-A35) recalculadas con las ejecuciones de SP8-A04, A21 y A23, comparadas con las del Sprint 7 (82 % y 55 %) |
| A24.2 | La tabla de RF que siguen sin cubrir, con el escenario que falta, el sprint y quién |
**No incluye:** ejecutar escenarios (A04, A21 Francisco).

**SP8-A25 · Revisión de coherencia y estilo del documento del Sprint 8** — María Fernanda · M · `olivares-revision-sprint8.md` · **lunes 16-nov 18:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A25.1 | Nombre exacto del archivo revisado y ≥ 1 hallazgo o «sin hallazgos» por sección, con cita de la línea |
| A25.2 | Cada % y cada ✓/✗ de la planeación coincide con la tabla de avance del documento (comprobado contra el PDF, con página), y el índice se lee completo (PA-031.9) |
**No incluye:** reescribir secciones.

**SP8-A26 · Registro de reuniones del Sprint 8** — María Fernanda · S · `olivares-reuniones-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A26.1 | Tabla con **cada reunión que ocurrió** del 10 al 16-nov: fecha, tipo, medio, duración, quién convocó, asistentes (de 11) y acuerdos en una línea, cada una con su captura |
| A26.2 | El **% de asistencia por integrante**, listo para su reporte |
**No incluye:** registrar reuniones sin evidencia.

**SP8-A28 · Casos de uso al día con la versión actual (profesora, 4-nov, §12.3)** — Hannia · C · `ortiz-casos-uso-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A28.1 | Cada ficha de caso de uso revisada contra la aplicación desplegada: una tabla con qué cambió en cada una (o «sin cambios») y la ficha corregida |
| A28.2 | Las trayectorias alternativas de espera y de error (servidor despertando, servicio de IA caído, entorno aislado no disponible) en los casos que las tienen |
| A28.3 | El diagrama UML de casos de uso actualizado (Mermaid o imagen con su fuente), sin cambiar los ids |
**No incluye:** casos de uso de funciones que no existen todavía (Sprint 9).

**SP8-A27 · Encuesta de usabilidad lista para aplicarse (SP7-A10.4)** — Hannia · M · `ortiz-encuesta-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A27.1 | La encuesta corregida con lo que diga la profesora en su revisión, con preguntas sobre los estados (si el usuario supo qué estaba pasando) |
| A27.2 | El plan de aplicación del Sprint 11: perfil (programa en Python y usa GitHub), 2 a 3 personas distintas por integrante, sobre lo desplegado, en un formulario cuyo enlace no pide datos personales obligatorios |
**No incluye:** aplicarla (Sprint 11).

**SP8-A29 · Glosario del Sprint 8** — Hannia · S · `ortiz-glosario-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A29.1 | ≥ 8 términos nuevos (p. ej. mediana, arranque en frío, indicador de estado, código de error, tasa de detección, corrida, entrada fija, servicio por uso) con definición en una línea |
| A29.2 | Cada término con su fuente en APA 7 |
**No incluye:** términos de sprints anteriores.

**SP8-A30 · Reporte individual del Sprint 8** — los 11: el domingo te llega en `.docx` con un espacio por subactividad y tu
**% de asistencia** (sale del registro de A26); pega tus capturas (sin correos ni llaves) y súbelo tú en PDF antes del martes 07:00.

## Contrato de la API del Sprint 8 (provisional; Jessica lo fija en A13.1 el jueves 12 y avisa el mismo día si cambia algo)

Todas piden `Authorization: Bearer <token de Supabase>`; cada usuario solo ve lo suyo (RN-05).

| Método y ruta | Quién | Recibe | Devuelve |
|---|---|---|---|
| `POST /proyectos/{id}/hallazgos/{hid}/alternativas` | Luis (ya existe) · Sergio (A07) | — | lo del v0.7 y, en cada alternativa de optimización, `tiempos: {estado, original_ms, optimizada_ms, mejora_pct, corridas, motivo}`; además `descartadas: [{diff, motivo}]` |
| Cualquier ruta, en error | Jessica (A14) | — | `{codigo, mensaje}` con `codigo` de la lista de abajo y el estado HTTP de siempre (401, 403, 404, 422, 429, 503) |
| `GET /health` | ya existe | — | sin cambios (no toca Supabase ni el modelo) |

`tiempos.estado`: `medido` · `no medido` (con `motivo`). Sin `corridas` no hay `mejora_pct`.
`codigo` (lista cerrada): `sin_sesion` · `sin_permiso` · `no_encontrado` · `entrada_invalida` · `sin_aceptacion` · `sin_cuota` ·
`ia_no_responde` · `entorno_no_disponible` · `tiempo_agotado` · `error_interno`.

## Demo del martes 17-nov (lo que se abre en clase)

1. Un hallazgo con su alternativa recomendada: «conserva» con sus pruebas; la saboteada del conjunto de Mariana sale «rompe 2
   pruebas» (en Vercel si se aprobó el servidor; si no, desde la computadora de Sergio).
2. La tabla de recomendaciones validadas por eje y la tasa de detección del sabotaje de las pruebas generadas.
3. Un hallazgo de optimización con su tiempo antes y después (o «no medido» con su razón).
4. Los estados: la API lenta, el servicio de IA caído («no se conectó» y «Reintentar») y el servidor despertando.
5. Las métricas de funcionalidad recalculadas y los casos de uso al día, para la presentación final.
