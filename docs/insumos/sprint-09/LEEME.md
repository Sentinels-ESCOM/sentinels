# Insumos del Sprint 9 — `docs/insumos/sprint-09/`

**Sprint 9: martes 17-nov al martes 24-nov de 2026.** Tema: **la última semana de funcionalidad, y proyectos de prueba reales
para comprobar que Sentinels hace lo que dice.** Entran el tablero completo (RF-25), la exportación del reporte (RF-26), el
historial de análisis (RF-27) y la administración (RF-28), y la revisión de accesibilidad y el manual de usuario. Además, lo que
pidió la profesora el 17-nov: **cada integrante arma un proyecto de prueba que corre y se puede demostrar, con su documentación,
y lo prueba a mano en Sentinels**, y medimos con honestidad cuánto se equivoca el modelo al clasificar las reglas de negocio y los
requerimientos. Aquí entrega cada integrante sus insumos; el commit es tu evidencia.

> **Versión 1 · martes 17-nov (S035).** En este documento «Luis» es Luis Fernando Martínez González (líder). Los ids no se
> renumeran nunca (R11): SP9-A01…A07 conservan el tema que decía la planeación del documento del Sprint 8; lo nuevo empieza en
> SP9-A08. **Dos reglas nuevas, decididas por Luis el 17-nov:** (1) **ninguna actividad espera a otra persona**: cada quien hace
> su función completa (API, web, pruebas y la ruta documentada); (2) **no hay prórroga**: lo que no esté en GitHub el **sábado
> 21-nov a las 20:00** vale 0 % en esa subactividad y nadie lo termina por ti. Si la profesora pide algo el miércoles 18, sale la
> versión 1.1 ese mismo día y el grupo recibe qué cambió y para quién.

> **Versión 1.1 · miércoles 18-nov (S036).** Lo que pidió la profesora en la clase del 18-nov: la **planeación de las pruebas**
> de funcionalidad y de usabilidad (el «plan de calidad») va en el documento del Sprint 9. Entran **SP9-A32** (Francisco, plan
> de pruebas de funcionalidad) y **SP9-A33** (Mariana, plan de pruebas de usabilidad); las pruebas **se ejecutan en el Sprint
> 10**. Se agregan las fechas de las presentaciones finales. **Para los demás no cambia nada.**

## Fechas

| Cuándo | Qué |
|---|---|
| **Martes 17-nov** | Revisión del Sprint 8. Se publica este reparto y la guía. Ya puedes empezar |
| **Miércoles 18-nov** | La profesora pidió la planeación de pruebas: sale esta versión 1.1 (SP9-A32 y SP9-A33) |
| **Viernes 20-nov 18:00** | Reunión del equipo completo por Google Meet (20–30 min): qué llevas, qué te falta, % real. Convoca Luis; la registra María Fernanda (SP9-A30) |
| **Sábado 21-nov 20:00** | **Fecha final, sin prórroga.** Cuenta lo que esté en GitHub a esa hora: tu `.md` commiteado y tu código en un PR abierto **con la CI en verde** |
| Sábado 21-nov 22:00 | Luis integra los PR en verde y despliega web y API |
| Domingo 22-nov 18:00 | Borrador del documento del Sprint 9 para María Fernanda (lo entrega Luis) |
| Lunes 23-nov 18:00 | Revisión del documento (SP9-A29, María Fernanda). Te llega tu reporte prellenado |
| **Martes 24-nov 07:00** | Documento en Teams (Luis) y **tu reporte individual en Teams (tú)**, con tu % de asistencia. *(Fecha provisional: la tarea del Sprint 9 no se ha verificado en Teams.)* |
| Sprint 10 (24-nov al 1-dic) | Se **ejecutan** las pruebas de funcionalidad y de usabilidad que planean A32 y A33: cada integrante aplica la encuesta a 2 o 3 personas |
| **Martes 1 y miércoles 2-dic** | Presentación del proyecto en clase: proyectos de prueba que corren, con su documentación, metidos en Sentinels en vivo y con una recomendación aplicada al código; repositorios listos para intercambiarse con otro equipo |
| **Viernes 11-dic** | Presentación final de Sentinels con el equipo |

**Sin prórroga.** Lo que llegue después del sábado 20:00 vale **0 %** en esa subactividad, aunque esté bien hecho, y ya no se
completa por nadie (se acaba la regla del 16-nov). Si a las 20:00 tu PR está en rojo, esa subactividad no cuenta. *«Prefiero ver
un 0 % en una asignación que un 100 % que no es real»* (profesora, 29-sep).

## Lo que cambió para este sprint

1. **Lo que pidió la profesora el 17-nov** (`requerimientos/enunciado-de-la-maestra.md` §14): *«van a tener una gama de proyectos
   variados […] algunos tendrán más documentación, otros tendrán menos»*, que *«los puedan correr […] mostrar la funcionalidad»*
   para comprobar, después de corregir código, *«si hacen lo que tienen que hacer»*, y pruebas *«hasta cierto punto manuales»*
   como meter una regla que el código no cumple y ver si el sistema avisa. Entra como **SP9-A08 a SP9-A18: un proyecto de prueba
   por integrante**, cada uno de un dominio distinto y con un nivel de documentación distinto, con su guion de tres pruebas.
2. **El modelo se equivoca al clasificar el contexto, y lo decimos con números.** La profesora vio que una frase sin sentido salió
   como requerimiento (*«los errores de cobro […] deben comunicarse a quien llamó a la función»*) y pidió revisarlo con honestidad.
   Cada proyecto de prueba trae su tabla de bien y mal (subactividad .3), y **Mau (SP9-A06)** mide la clasificación con contextos
   etiquetados a mano, corrige la instrucción y vuelve a medir.
3. **Lo que escribes lo tienes que poder explicar.** La profesora preguntó qué significaba una frase del informe y no se supo
   explicar. Puedes apoyarte en IA, pero cada `.md` lleva al final **«Qué hice, con mis palabras»** (3 a 5 líneas tuyas) y en
   clase te pueden pedir que lo expliques.
4. **Funciones del Sprint 9, cada una completa en manos de una persona:** tablero con filtros y búsqueda (SP9-A01 Jorge),
   exportar en PDF y JSON (SP9-A02 Jessica), historial y comparación de análisis (SP9-A03 Sergio), administración de cuotas,
   reglas y modelo (SP9-A04 Juan José), accesibilidad (SP9-A21 Diego), «Qué revisa» con reglas de negocio en la portada (SP9-A22
   Diego), versiones del archivo en el editor (SP9-A20 Luis) y el manual de usuario (SP9-A05 Hannia). **No hay diseño previo que
   esperar:** se usan los componentes de `web/src/components/ui/` y los patrones de las pantallas que ya existen.
5. **Arrastres del Sprint 8**, con su responsable: las capturas en Vercel de Plataforma (SP9-A23 Jorge, SP9-A24 Juan José, SP9-A25
   Diego) y los escenarios AC-S8-04 a 09 sobre lo desplegado (SP9-A07 Francisco). Lo desplegado hoy ya trae todo el Sprint 8
   (`develop` `b553725`).
6. **Lo que se cae (orden de sacrificio):** bloquear o eliminar cuentas (RF-31) y la cuota de análisis por día de RF-28 no entran;
   el servidor del entorno aislado no entra mientras el equipo no apruebe el costo (en lo desplegado las alternativas siguen
   diciendo «no se pudo validar»).
7. **Sigue vigente:** el código del usuario jamás se ejecuta ni se importa en la API; cero `dark:` y cero colores escritos a mano;
   `globals.css` no se edita a mano; dos cuentas = dos navegadores; capturas con la barra de direcciones y sin editar; los
   esperados se escriben antes de correr.
8. **Lo que pidió la profesora el 18-nov** (`requerimientos/enunciado-de-la-maestra.md` §15): en el informe del Sprint 9, *«solo
   la planeación»* de dos enfoques de pruebas. **Funcionalidad:** revisar primero que la documentación corresponda al sistema tal
   como está hoy, y después evaluar *«cada caso de uso exhaustivamente, sus trayectorias principales, alternativas»* para darle a
   cada uno *«una calificación, una métrica»* y al final *«una única calificación de su proyecto»*; incluye evaluar si las
   recomendaciones salen bien o mal. **Usabilidad:** cada integrante prueba con *«mínimo dos, máximo tres personas»* que sepan
   programar (público objetivo), con una encuesta; lo más importante del informe son *«esas áreas de mejora»*. Entra como
   **SP9-A32** (Francisco) y **SP9-A33** (Mariana); se ejecutan en el Sprint 10. Para el 1 y 2 de diciembre hay que traer **al
   menos tres proyectos sencillos que funcionen**, con su documentación (salen de los 11 de A08 a A18).

## Cómo se repartió (carga equitativa)

**S** sencilla (≈ 1–2 h) = 1 punto · **M** media (≈ 2–4 h) = 2 · **C** compleja (≈ 4–8 h, código con pruebas) = 3. Meta: **5–6
puntos por persona**. Luis lleva además la coordinación, la integración y el documento.

| Persona | Subequipo | Actividades (carga) | Puntos |
|---|---|---|---|
| Luis | Núcleo | A19 (C) · A20 (M) · A08 (M) | 7 |
| Sergio | Núcleo | A03 (C) · A09 (M) | 5 |
| Mau | Núcleo | A06 (C) · A10 (M) | 5 |
| Jorge | Plataforma | A01 (C) · A23 (S) · A11 (M) | 6 |
| Jessica | Plataforma | A02 (C) · A12 (M) | 5 |
| Juan José | Plataforma | A04 (C) · A24 (S) · A13 (M) | 6 |
| Diego | Plataforma | A21 (M) · A22 (S) · A25 (S) · A14 (M) | 6 |
| María Fernanda | Análisis y doc. | A29 (M) · A30 (S) · A15 (M) | 5 |
| Francisco | Análisis y doc. | A07 (M) · A26 (S) · A16 (M) · A32 (M) | 7 |
| Mariana | Análisis y doc. | A27 (M) · A28 (S) · A17 (M) · A33 (M) | 7 |
| Hannia | Análisis y doc. | A05 (C) · A18 (M) | 5 |

**No entra en este sprint:** bloquear o eliminar cuentas (RF-31) · cuota de análisis por día · el servidor del entorno aislado
sin el voto del equipo · aplicar una corrección al proyecto del usuario desde la web: nunca (se muestra, no se aplica) ·
ejecutar escenarios de aceptación de las funciones del Sprint 9 (se escriben ahora y se ejecutan en el Sprint 10) · aplicar la
encuesta de usabilidad y las pruebas de funcionalidad por caso de uso (se planean ahora en A32 y A33; se ejecutan en el
Sprint 10) · pruebas de estrés y carga.

## Reglas de esta carpeta

1. Tu archivo va en `docs/insumos/sprint-09/` con **exactamente** el nombre que dice tu actividad; tu proyecto de prueba, en
   `docs/insumos/sprint-09/proyectos/<tu-apellido>-<dominio>/`.
2. **Ni boletas, ni correos reales, ni llaves, ni contraseñas, ni tokens** en archivos, capturas ni mensajes del grupo; tampoco
   datos personales reales dentro de tu proyecto de prueba (nombres inventados). Antes de cada commit:
   `git grep -nE "AIza|AQ\.|sk-ant" -- docs api web` debe salir vacío.
3. **Código: una rama por actividad** y PR a `develop`. **Nadie empuja directo a `develop`.** Integran Luis o Jorge, **con la CI
   en verde**. Un conflicto se resuelve en tu rama y en tu computadora. El PR lleva la salida de `pytest` o de `npm run build`.
4. **Ninguna actividad espera a otra persona.** Si tu función necesita una ruta de la API, la haces tú, con su prueba, y queda
   documentada en el OpenAPI que genera FastAPI (`/docs`): `response_model`, descripción en español y sus códigos de error.
5. **El código que suben los usuarios jamás se ejecuta ni se importa en la API.** Tu proyecto de prueba lo corres **tú, en tu
   computadora**; Sentinels solo lo lee.
6. **Toda pantalla nueva dice qué se ve mientras carga, sin datos y con error** (los componentes de estado del Sprint 8), nunca
   datos simulados ni una pantalla en blanco.
7. **Todo lo que solo una cuenta debe poder hacer lleva su prueba con dos cuentas** (la cuenta B no puede): proyectos ajenos dan
   404 y lo de administrador da 403 a quien no lo es.
8. **Una migración de base de datos va en tu rama y la aplica Luis después de auditarla**; nadie la aplica por su cuenta.
9. **Los esperados se escriben a mano antes de probar** (tu `ESPERADO.md`, los escenarios, los contextos de Mau). Uno escrito
   después de ver la respuesta no cuenta.
10. **Una captura cuenta si muestra la barra de direcciones y no está editada.** Para lo que todavía no está desplegado, la captura
    es de tu computadora (`localhost`) y lo dice.
11. **Un número medido lleva con qué se midió, cuándo y dónde** (modelo, computadora o servidor, fecha y hora).
12. Cada `.md` termina con **«Qué hice, con mis palabras»** (3 a 5 líneas tuyas). Si una subactividad no se pudo, **escribe por
    qué** antes del sábado 20:00.

## Orden de integración

Ninguna actividad espera a otra, pero al integrar se tocan los mismos archivos. Luis o Jorge integran el sábado desde las 20:00,
**una rama a la vez, en el orden en que se abrieron los PR en verde**. Antes de abrir tu PR, pon tu rama al día con `develop` en
tu computadora (`git merge origin/develop`) y vuelve a correr las pruebas; si al integrar aparece un conflicto con algo que entró
antes, se le pide al dueño de la rama que lo resuelva **en su rama** antes de las 21:30.

## Qué entrega cada quien

Todo: sábado 21-nov 20:00, salvo que diga otra fecha.

### Las funciones del Sprint 9

**SP9-A01 · Tablero completo del análisis: filtros, búsqueda y orden (RF-25)** — Jorge · C · rama `feat/plataforma/tablero-completo` · `mendoza-tablero-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A01.1 | En el tablero del proyecto se filtra por eje, severidad, archivo y regla, los filtros se combinan, quedan en la dirección de la página (al recargar siguen) y hay «Quitar filtros» |
| A01.2 | Búsqueda por texto (mensaje o archivo) y orden por severidad, archivo o línea |
| A01.3 | La tira de conteo cambia con los filtros y **siempre coincide con la lista mostrada** (criterio de RF-25); con cero resultados, estado vacío con «Quitar filtros»; una prueba (vitest) comprueba conteo = lista con datos escritos a mano |
| A01.4 | Usable con teclado y sin desbordarse en 390 y 1366 px (datos largos en la prueba de desbordamiento); capturas en claro y oscuro en `mendoza-tablero-s9.md` |
**No incluye:** cambiar la API o el motor; exportar (A02); historial (A03).

**SP9-A02 · Exportar el reporte en PDF y JSON (RF-26)** — Jessica · C · rama `feat/plataforma/exportar` · `toribio-exportar-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A02.1 | `GET /proyectos/{id}/analisis/{aid}/reporte` devuelve el reporte en JSON (proyecto, fecha, versión del motor, reglas evaluadas, conteos y hallazgos) que cumple un esquema publicado `api/app/reporte.schema.json`; una prueba rechaza un reporte incompleto; otra cuenta recibe 404 (prueba con dos cuentas) |
| A02.2 | En el tablero, «Exportar JSON» descarga `sentinels-<proyecto>-<fecha>.json` con lo que devuelve la ruta |
| A02.3 | «Exportar PDF» abre una vista para imprimir (`/proyectos/[id]/reporte`) con los mismos hallazgos que la pantalla, sin barra ni botones al imprimir; el PDF se guarda con «Imprimir → Guardar como PDF» del navegador; una prueba compara el número de hallazgos de la vista con el del JSON |
| A02.4 | `toribio-exportar-s9.md` con el PDF y el JSON de un análisis real, y la comprobación: mismos hallazgos que la pantalla (criterio de RF-26) |
**No incluye:** explicaciones de IA dentro del reporte (exportar no gasta cuota); exportar varios análisis juntos; mandar el reporte por correo.

**SP9-A03 · Historial y comparación de dos análisis (RF-27)** — Sergio · C · rama `feat/nucleo/historial` · `vera-historial-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A03.1 | `GET /proyectos/{id}/analisis` lista los análisis del proyecto del más nuevo al más viejo (fecha, total, versión del motor, versión del código); otra cuenta recibe 404 (prueba con dos cuentas) |
| A03.2 | `GET /proyectos/{id}/analisis/comparar?a=…&b=…` devuelve los hallazgos **nuevos**, **resueltos** y **persistentes** entre dos análisis (por la clave del hallazgo), con una prueba sobre dos análisis cuyo resultado escribiste a mano antes |
| A03.3 | En la página del proyecto, «Historial»: la lista de análisis y la comparación de dos, con las tres listas y sus conteos; con un solo análisis dice que hace falta otro; con sus pruebas (vitest) |
| A03.4 | `vera-historial-s9.md` con capturas en claro y oscuro de un proyecto analizado, corregido en el editor y analizado otra vez |
**No incluye:** borrar análisis; las versiones de un archivo del editor (A20 Luis); comparar proyectos distintos.

**SP9-A04 · Administración: cuota de consultas, reglas activas y modelo (RF-28)** — Juan José · C · rama `feat/plataforma/administracion` · `valois-admin-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A04.1 | Migración con las tablas `administradores` y `configuracion` (consultas de IA por día, reglas apagadas, proveedor del modelo) con RLS: solo un administrador lee y escribe; con una cuenta que no es administradora la consulta devuelve **cero filas** (prueba con dos cuentas, contando filas). Va en tu rama; la aplica Luis después de auditarla |
| A04.2 | `GET` y `PUT /admin/configuracion` solo para administradores (`403 sin_permiso` a los demás, con su prueba); apagar una regla hace que el siguiente análisis ya no la reporte y cambiar la cuota a M hace que la consulta M + 1 no llegue al proveedor, cada una con su prueba |
| A04.3 | Página `/admin` (el enlace aparece solo a un administrador) para cambiar la cuota, encender o apagar reglas y elegir el modelo (Gemini o Claude Haiku), con confirmación antes de guardar y los estados del Sprint 8 |
| A04.4 | `valois-admin-s9.md` con capturas: la página con una cuenta administradora y el 403 con una que no lo es, y el antes y después de apagar una regla |
**No incluye:** bloquear o eliminar cuentas (RF-31); cuota de análisis por día; escribir o ver llaves desde la web (nunca).

**SP9-A20 · Editor: versiones del archivo y contador de cambios correcto (PA-033.11)** — Luis · M · rama `feat/nucleo/editor-versiones` · `martinez-editor-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A20.1 | El contador de cambios sin guardar cuenta líneas cambiadas por diferencias, no por posición: dos líneas cambiadas dicen 2 (hoy dice 13), con su prueba |
| A20.2 | En el editor, la lista de versiones guardadas del archivo con su fecha; «Ver» abre una versión anterior en solo lectura y la compara con la actual |
| A20.3 | `martinez-editor-s9.md` con capturas en claro y oscuro |
**No incluye:** restaurar una versión anterior; editar entre varias personas.

**SP9-A21 · Accesibilidad: Lighthouse 90 o más y uso con teclado (RNF-09)** — Diego · M · rama `fix/plataforma/accesibilidad` · `gonzalez-accesibilidad-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A21.1 | Lighthouse (categoría Accesibilidad) medido **antes** en tres pantallas: `/inicio`, `/proyectos` y la página de un proyecto con su tablero, con fecha, dirección y computadora |
| A21.2 | Corregido lo que baja el puntaje sin cambiar el diseño (nombres accesibles de botones e íconos, etiquetas de formularios, orden de encabezados, `alt`); **90 o más en las tres**, con la captura del después |
| A21.3 | Recorrido solo con teclado de subir un proyecto, analizarlo y abrir un hallazgo: todo se alcanza con Tab y el foco se ve; tabla de pasos con sí o no |
**No incluye:** cambiar colores del sistema de diseño (tokens); pantallas que no son esas tres.

**SP9-A22 · «Qué revisa» de la portada con reglas de negocio y requerimientos (profesora, 17-nov)** — Diego · S · rama `feat/plataforma/portada-reglas` · `gonzalez-portada-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A22.1 | La portada (`web/src/components/sentinels/portada.tsx`) agrega en «Qué revisa» un cuarto eje, **«Reglas de negocio y requerimientos»**, con este texto o uno igual de cierto: «Lee las reglas de negocio y los requerimientos funcionales que escribes en lenguaje natural, los ordena en una lista que tú revisas y, con IA, señala las líneas de tu código relacionadas con una regla.» |
| A22.2 | Una prueba (vitest) encuentra el eje; capturas en teléfono y computadora, en claro y oscuro, en `gonzalez-portada-s9.md` |
**No incluye:** prometer algo que el sistema no hace (por ejemplo, «garantiza que tu código cumple las reglas»).

**SP9-A06 · Lo que el modelo clasifica mal en el contexto: medir, corregir la instrucción y volver a medir (RF-32, profesora 17-nov)** — Mau · C · rama `feat/nucleo/clasificacion-contexto` · `santiago-clasificacion-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A06.1 | 3 contextos escritos por ti con su lista esperada **hecha a mano antes de correr el modelo**: en total 30 o más elementos, cada uno con su tipo correcto (regla de negocio, requerimiento o caso de uso), más frases que no son ninguno (ruido) y frases dudosas como la de la clase («los errores de cobro… deben comunicarse a quien llamó a la función») |
| A06.2 | `medir_contexto.py` (o un comando nuevo) cuenta también el **tipo**: con el modelo real y la instrucción actual (`contexto-v1`), una tabla de qué tipo dio contra qué tipo era (incluido «no es elemento»), con bien ÷ mostrados por tipo; modelo, versión, fecha y computadora |
| A06.3 | La lista de cada elemento mal clasificado con su causa probable, agrupada (definición confusa, frase sin sujeto, ruido convertido en regla…) |
| A06.4 | `contexto-v2.md` con la instrucción ajustada (definiciones y ejemplos, incluido el contraejemplo de la clase), integrada por PR con sus pruebas, y medida otra vez con los mismos contextos y modelo: mejora la clasificación sin bajar de lo que pide RF-32 (8 de cada 10 esperados recuperados; a lo más 2 de cada 10 que no estaban) |
| A06.5 | `santiago-clasificacion-s9.md` con las tablas de antes y después y **lo que sigue fallando**, dicho tal cual |
**No incluye:** cambiar el modelo desplegado; corregir la pantalla del contexto.

### Arrastres del Sprint 8

**SP9-A23 · Capturas en Vercel de los estados (arrastre de SP8-A08.3)** — Jorge · S · `mendoza-capturas-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A23.1 | En Vercel, capturas en claro y en oscuro de cada estado de SP8-A08 que se pueda provocar (cargando, consultando a la IA, sin cuota, error con «Reintentar»), junto a la imagen del diseño |
| A23.2 | Los que no se puedan provocar en Vercel, capturados en tu computadora con la API simulada y dicho así |
**No incluye:** cambiar los componentes de estado.

**SP9-A24 · Capturas en Vercel de los tiempos y de los arrastres (arrastres de SP8-A15.3 y SP8-A17.3)** — Juan José · S · `valois-capturas-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A24.1 | En Vercel, una alternativa de optimización con «no medido» y su razón (sin entorno aislado no hay tiempos), en claro y oscuro |
| A24.2 | En Vercel, los dos casos de SP8-A17: «ninguna recomendable» y los conteos de «Optimización» que coinciden con la lista |
**No incluye:** medir tiempos.

**SP9-A25 · Capturas en Vercel de subir, analizar y el servidor dormido (arrastres de SP8-A18.3, A19.2 y A20.3)** — Diego · S · `gonzalez-capturas-s8.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A25.1 | En Vercel, cada etapa al subir y al analizar, y los botones que dicen lo que hacen, en claro y oscuro |
| A25.2 | En Vercel, el aviso de servidor despertando (después de 15 minutos sin uso) en dos páginas distintas |
**No incluye:** cambiar los textos.

**SP9-A07 · AC-S8-04 a AC-S8-09 sobre lo desplegado (arrastre del Sprint 8)** — Francisco · M · `santiago-illoldi-ejecucion-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A07.1 | AC-S8-04 y AC-S8-05 (tiempos y «no medido») corridos en Vercel: pasa / falla / no se pudo, con la razón |
| A07.2 | AC-S8-06, 07 y 08 (API lenta, servicio de IA caído y servidor despertando) corridos en Vercel, con captura |
| A07.3 | AC-S8-09 (una corrección con sus tres revisiones) corrido en Vercel, con captura |
| A07.4 | Resumen «X de Y pasan» con la hora de cada corrida, la captura **tomada antes** de escribir el resultado y, de lo que falla, qué se vio y a quién le toca |
**No incluye:** corregir lo que falla.

### Escenarios, manual y documento

**SP9-A26 · Escenarios de aceptación del tablero completo y de la exportación (RF-25, RF-26)** — Francisco · S · `santiago-illoldi-aceptacion-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A26.1 | 3 o más escenarios de RF-25 (filtros, búsqueda, conteo = lista) con el criterio citado, los datos de prueba y el resultado esperado escrito |
| A26.2 | 3 o más escenarios de RF-26 (PDF con los mismos hallazgos que la pantalla, JSON que cumple el esquema, proyecto ajeno) con lo mismo |
**No incluye:** ejecutarlos (Sprint 10).

**SP9-A27 · Escenarios de aceptación del historial, la administración y la portada (RF-27, RF-28)** — Mariana · M · `flores-aceptacion-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A27.1 | 3 o más escenarios de RF-27 (nuevos, resueltos y persistentes entre dos análisis; un solo análisis; proyecto ajeno) con el criterio citado y el esperado escrito |
| A27.2 | 4 o más escenarios de RF-28 (apagar una regla; cuota M y consulta M + 1; cambiar el modelo; una cuenta que no es administradora recibe «sin permiso») |
| A27.3 | Un escenario de la portada: «Qué revisa» muestra los cuatro ejes y el texto de reglas de negocio no promete nada que el sistema no haga |
**No incluye:** ejecutarlos (Sprint 10).

**SP9-A28 · Glosario del Sprint 9** — Mariana · S · `flores-glosario-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A28.1 | 8 o más términos nuevos (por ejemplo, regla de negocio, requerimiento funcional, caso de uso, matriz de confusión, precisión, exportación, historial, administrador) con su definición en una línea |
| A28.2 | Cada término con su fuente en APA 7 |
**No incluye:** términos de sprints anteriores.

**SP9-A05 · Manual de usuario (RNF-15)** — Hannia · C · `ortiz-manual-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A05.1 | Índice y secciones, para alguien que programa en Python y nunca ha usado Sentinels: entrar; crear un proyecto (zip, GitHub y pegado); escribir y revisar el contexto; analizar y leer el tablero; el detalle, la explicación con IA y las alternativas («conserva», «rompe», «no se pudo validar»); el editor; la cuota y los errores comunes |
| A05.2 | Cada paso con una captura de la versión desplegada (Vercel) y lo que el usuario ve si algo falla |
| A05.3 | Una persona fuera del equipo hace tres tareas siguiendo solo el manual; tabla de dónde se atoró (sí / no y qué pasó) y lo que corregiste por eso |
| A05.4 | `ortiz-manual-s9.md` listo para pegarse en el documento (sin «yo», con los ids de requerimientos) |
**No incluye:** las funciones del Sprint 9 que no estén desplegadas al viernes 20-nov (entran al manual en el Sprint 10).

### Plan de calidad: planeación de las pruebas (profesora, 18-nov)

**SP9-A32 · Plan de pruebas de funcionalidad por caso de uso** — Francisco · M · `santiago-illoldi-plan-funcionalidad-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A32.1 | Tabla de los casos de uso del documento del Sprint 8 (id y nombre; di cuántos son), cada uno comparado con lo desplegado en Vercel: coincide / cambió (qué hay que corregir en su ficha) / ya no existe |
| A32.2 | Por cada caso de uso, las trayectorias que se van a probar (la principal y cada alternativa o excepción de su ficha), cada una con sus datos de prueba y su resultado esperado escrito, incluido «la recomendación de la IA es correcta» donde aplique, con el criterio para decir bien o mal |
| A32.3 | Cómo se califica, escrito antes de probar: % de cada caso de uso (por ejemplo, trayectorias que pasan ÷ trayectorias probadas), la calificación única del proyecto (promedio simple o ponderado, y por qué) y la plantilla de la tabla de resultados |
| A32.4 | Calendario de ejecución en el Sprint 10: quién prueba qué casos de uso y cuándo, repartido entre los 11 |
**No incluye:** ejecutar las pruebas (Sprint 10); corregir las fichas de los casos de uso (se listan en A32.1 y las corrige Luis en el documento).

**SP9-A33 · Plan de pruebas de usabilidad (encuesta)** — Mariana · M · `flores-plan-usabilidad-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A33.1 | Perfil de quién puede probar (personas que programan, el público de Sentinels; quién no cuenta y por qué) y cómo cada integrante consigue 2 o 3 personas: 22 a 33 en total. Sin nombres ni correos reales en el repo |
| A33.2 | La encuesta: 3 a 5 tareas que la persona hace en la web desplegada, cada una con su criterio de éxito, y las preguntas (facilidad e intuición en escala de 1 a 5, y abiertas: qué no quedó claro, qué cambiaría), basada en los ejemplos que dio la profesora |
| A33.3 | Cómo se registran y se resumen las respuestas (formulario y tabla), cómo se cuentan los resultados y la plantilla del informe de áreas de mejora (qué se observó, en qué pantalla, cómo lo cambiaríamos) |
| A33.4 | Calendario de aplicación en el Sprint 10: cada integrante con su número de personas y su fecha límite |
**No incluye:** aplicar la encuesta (Sprint 10); corregir la interfaz.

**SP9-A29 · Revisión de coherencia y estilo del documento del Sprint 9** — María Fernanda · M · `olivares-revision-sprint9.md` · **lunes 23-nov 18:00** (el borrador te llega el domingo 22-nov 18:00)
| Sub | Se da por hecho cuando… |
|---|---|
| A29.1 | Nombre exacto del archivo revisado y 1 o más hallazgos o «sin hallazgos» por sección, con cita de la línea |
| A29.2 | Cada % y cada ✓/✗ de la planeación coincide con la tabla de avance del documento (comprobado contra el PDF, con página), y ninguna frase del documento dice algo que el equipo no pueda explicar |
**No incluye:** reescribir secciones.

**SP9-A30 · Registro de reuniones del Sprint 9** — María Fernanda · S · `olivares-reuniones-s9.md`
| Sub | Se da por hecho cuando… |
|---|---|
| A30.1 | Tabla con **cada reunión que ocurrió** del 17 al 23-nov: fecha, tipo, medio, duración, quién convocó, asistentes (de 11) y acuerdos en una línea, cada una con su captura |
| A30.2 | El **% de asistencia por integrante**, listo para su reporte |
**No incluye:** registrar reuniones sin evidencia.

**SP9-A19 · Documento del Sprint 9, integración y presentación** — Luis · C
| Sub | Se da por hecho cuando… |
|---|---|
| A19.1 | Integración el sábado 21-nov de los PR en verde y despliegue de web y API a las 22:00, con la migración de A04 aplicada tras auditarla |
| A19.2 | Auditoría contra las subactividades y `medido-sp09.json`, con la tabla de los 11 proyectos de prueba (clasificación bien ÷ mostrados, reglas señaladas, defectos encontrados) |
| A19.3 | Borrador el domingo 22-nov 18:00; documento *Aprobado* y presentación con alcance y planeación detrás de la portada; documento en Teams antes del martes 24-nov 07:00 |
**No incluye:** el reporte individual de cada integrante (A31).

### Proyectos de prueba (uno por integrante)

Lo que tienen en común está en la guía, sección 8: cómo se arma el proyecto, qué va en cada archivo y el guion de las tres pruebas
con un ejemplo completo. Cada quien tiene un dominio distinto y un nivel de documentación distinto, para que juntos sean la «gama
de proyectos variados» que pidió la profesora.

**SP9-A08 · Proyecto de prueba «Biblioteca» y su prueba manual (profesora, 17-nov)** — Luis · M · rama `docs/proyectos/martinez` · carpeta `docs/insumos/sprint-09/proyectos/martinez-biblioteca/`
Dominio: Biblioteca: préstamos, devoluciones y multas. Documentación de **nivel A (completa)**: reglas de negocio, requerimientos funcionales y casos de uso.
| Sub | Se da por hecho cuando… |
|---|---|
| A08.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/martinez-biblioteca/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A08.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A08.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A08.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A08.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A09 · Proyecto de prueba «Estacionamiento» y su prueba manual (profesora, 17-nov)** — Sergio · M · rama `docs/proyectos/vera` · carpeta `docs/insumos/sprint-09/proyectos/vera-estacionamiento/`
Dominio: Estacionamiento: entradas, salidas y tarifas por tiempo. Documentación de **nivel B**: solo reglas de negocio.
| Sub | Se da por hecho cuando… |
|---|---|
| A09.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/vera-estacionamiento/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A09.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A09.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A09.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A09.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A10 · Proyecto de prueba «Cine» y su prueba manual (profesora, 17-nov)** — Mau · M · rama `docs/proyectos/santiago` · carpeta `docs/insumos/sprint-09/proyectos/santiago-cine/`
Dominio: Cine: funciones, asientos y boletos. Documentación de **nivel C**: solo requerimientos funcionales.
| Sub | Se da por hecho cuando… |
|---|---|
| A10.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/santiago-cine/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A10.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A10.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A10.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A10.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A11 · Proyecto de prueba «Tienda en línea» y su prueba manual (profesora, 17-nov)** — Jorge · M · rama `docs/proyectos/mendoza` · carpeta `docs/insumos/sprint-09/proyectos/mendoza-tienda/`
Dominio: Tienda en línea: carrito, cupones y envío. Documentación de **nivel A (completa)**: reglas de negocio, requerimientos funcionales y casos de uso.
| Sub | Se da por hecho cuando… |
|---|---|
| A11.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/mendoza-tienda/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A11.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A11.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A11.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A11.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A12 · Proyecto de prueba «Cajero de banco» y su prueba manual (profesora, 17-nov)** — Jessica · M · rama `docs/proyectos/toribio` · carpeta `docs/insumos/sprint-09/proyectos/toribio-cajero/`
Dominio: Cajero de banco: retiros, depósitos y límites diarios. Documentación de **nivel B**: solo reglas de negocio.
| Sub | Se da por hecho cuando… |
|---|---|
| A12.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/toribio-cajero/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A12.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A12.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A12.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A12.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A13 · Proyecto de prueba «Gimnasio» y su prueba manual (profesora, 17-nov)** — Juan José · M · rama `docs/proyectos/valois` · carpeta `docs/insumos/sprint-09/proyectos/valois-gimnasio/`
Dominio: Gimnasio: membresías, accesos y congelamientos. Documentación de **nivel D (sin documento)**: solo el `README.md`; las reglas que vas a probar las escribes tú en el contexto durante la prueba.
| Sub | Se da por hecho cuando… |
|---|---|
| A13.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/valois-gimnasio/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A13.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A13.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A13.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A13.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A14 · Proyecto de prueba «Cafetería» y su prueba manual (profesora, 17-nov)** — Diego · M · rama `docs/proyectos/gonzalez` · carpeta `docs/insumos/sprint-09/proyectos/gonzalez-cafeteria/`
Dominio: Cafetería: pedidos, combos y promociones. Documentación de **nivel C**: solo requerimientos funcionales.
| Sub | Se da por hecho cuando… |
|---|---|
| A14.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/gonzalez-cafeteria/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A14.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A14.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A14.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A14.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A15 · Proyecto de prueba «Inscripciones escolares» y su prueba manual (profesora, 17-nov)** — María Fernanda · M · rama `docs/proyectos/olivares` · carpeta `docs/insumos/sprint-09/proyectos/olivares-inscripciones/`
Dominio: Inscripciones escolares: cupos, horarios y requisitos previos. Documentación de **nivel A (completa)**: reglas de negocio, requerimientos funcionales y casos de uso.
| Sub | Se da por hecho cuando… |
|---|---|
| A15.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/olivares-inscripciones/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A15.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A15.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A15.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A15.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A16 · Proyecto de prueba «Hotel» y su prueba manual (profesora, 17-nov)** — Francisco · M · rama `docs/proyectos/santiago-illoldi` · carpeta `docs/insumos/sprint-09/proyectos/santiago-illoldi-hotel/`
Dominio: Hotel: reservaciones, cancelaciones y temporadas. Documentación de **nivel B**: solo reglas de negocio.
| Sub | Se da por hecho cuando… |
|---|---|
| A16.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/santiago-illoldi-hotel/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A16.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A16.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A16.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A16.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A17 · Proyecto de prueba «Renta de bicicletas» y su prueba manual (profesora, 17-nov)** — Mariana · M · rama `docs/proyectos/flores` · carpeta `docs/insumos/sprint-09/proyectos/flores-bicicletas/`
Dominio: Renta de bicicletas: estaciones, tiempo y cargos. Documentación de **nivel C**: solo requerimientos funcionales.
| Sub | Se da por hecho cuando… |
|---|---|
| A17.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/flores-bicicletas/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A17.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A17.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A17.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A17.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A18 · Proyecto de prueba «Veterinaria» y su prueba manual (profesora, 17-nov)** — Hannia · M · rama `docs/proyectos/ortiz` · carpeta `docs/insumos/sprint-09/proyectos/ortiz-veterinaria/`
Dominio: Veterinaria: citas, vacunas y recordatorios. Documentación de **nivel D (sin documento)**: solo el `README.md`; las reglas que vas a probar las escribes tú en el contexto durante la prueba.
| Sub | Se da por hecho cuando… |
|---|---|
| A18.1 | El proyecto está en `docs/insumos/sprint-09/proyectos/ortiz-veterinaria/` (Python 3.12, solo biblioteca estándar y `pytest`, sin red ni base de datos, 150 a 600 líneas en 3 o más archivos `.py`, al menos 5 reglas de negocio programadas) y **corre**: el `README.md` dice el comando; captura de la terminal con la salida de la demostración y de `pytest` con al menos 5 pruebas en verde |
| A18.2 | `DOCUMENTACION.md` con su nivel y `ESPERADO.md` escrito **antes** de subirlo a Sentinels: cada regla de negocio, requerimiento funcional y caso de uso que esperas, con su tipo correcto y la frase de la que sale (nivel D: las 5 o más reglas que vas a escribir en el contexto) |
| A18.3 | Prueba 1 en la web desplegada: subido como zip, con el contexto procesado; en `PRUEBA.md` una tabla por cada elemento que mostró Sentinels (tipo que dio, tipo correcto, ¿la frase existe?, ¿bien o mal?) y los totales «bien ÷ mostrados» y «esperados encontrados ÷ esperados», con captura |
| A18.4 | Prueba 2 en la web desplegada: una regla que el código **no** cumple, escrita en `PRUEBA.md` antes de probarla con lo que esperas que señale; resultado de «Probar una regla» (sí la señaló / no / a medias) con captura |
| A18.5 | Prueba 3: un defecto de la lista cerrada sembrado en una copia; ¿Sentinels lo encontró?; la alternativa recomendada aplicada a mano en la copia; la demostración y `pytest` corridos otra vez (¿sigue haciendo lo que debe?), con captura; y tres líneas de conclusión escritas por ti |
**No incluye:** corregir Sentinels si algo falla (se reporta); proyectos con red, base de datos o interfaz web; copiar un proyecto sin citar de dónde salió.

**SP9-A31 · Reporte individual del Sprint 9** — los 11: el lunes te llega en `.docx` con un espacio por subactividad y tu
**% de asistencia** (sale del registro de A30); pega tus capturas (sin correos ni llaves) y súbelo tú en PDF antes del martes 07:00.

## Rutas nuevas de la API del Sprint 9

Cada ruta la hace su dueño, de punta a punta. Todas piden `Authorization: Bearer <token de Supabase>`; cada usuario solo ve lo
suyo (RN-05). Los errores siguen el formato `{codigo, mensaje}` del Sprint 8.

| Método y ruta | Quién | Devuelve |
|---|---|---|
| `GET /proyectos/{id}/analisis` | Sergio (A03) | `[{analisis_id, creado_en, total, version_motor, version_codigo}]`, del más nuevo al más viejo |
| `GET /proyectos/{id}/analisis/comparar?a=&b=` | Sergio (A03) | `{a, b, nuevos: [hallazgo], resueltos: [hallazgo], persistentes: [hallazgo]}` |
| `GET /proyectos/{id}/analisis/{aid}/reporte` | Jessica (A02) | el reporte en JSON que cumple `api/app/reporte.schema.json` |
| `GET /admin/configuracion` · `PUT /admin/configuracion` | Juan José (A04) | `{consultas_ia_por_dia, reglas_apagadas: [regla], proveedor}`; `403 sin_permiso` a quien no es administrador |

## Demo del martes 24-nov (lo que se abre en clase)

1. Uno de los proyectos de prueba corriendo en la computadora de su autor: qué hace y sus reglas de negocio.
2. El mismo proyecto en Sentinels: la clasificación del contexto con su tabla de bien y mal, una regla que el código no cumple y
   lo que señaló el sistema, y un defecto corregido con la demostración corrida otra vez.
3. La tabla de Mau: qué tanto clasifica mal el modelo antes y después de corregir la instrucción.
4. El tablero con filtros, el reporte exportado en PDF y JSON, la comparación de dos análisis y la página de administración.
5. «Qué revisa» con reglas de negocio en la portada.
