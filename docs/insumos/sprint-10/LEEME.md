# Insumos del Sprint 10 — `docs/insumos/sprint-10/`

**Sprint 10: martes 24-nov al martes 1-dic de 2026. Es el último sprint de trabajo.** Tema: **dejar Sentinels listo para
producción y probado por personas de verdad.** Entran lo que faltó del Sprint 9, lo que el plan tenía para el Sprint 10
(estabilizar, instalación desde cero, precisión publicada, documento final, ensayo) y **lo que estaba guardado para el Sprint 11**
(ejecutar las pruebas de funcionalidad y usabilidad, manual, liberación y la estructura de la presentación final). Al cerrar este
sprint la plataforma queda congelada en `main` con la etiqueta `v1.0`; del 1 al 11 de diciembre solo se preparan las
diapositivas y se ensaya.

> **Versión 1 · lunes 23-nov (S038).** En este documento «Luis» es Luis Fernando Martínez González (líder). Los ids no se
> renumeran (R11): SP10-A01…A11 conservan el tema que planeó el documento del Sprint 9; lo nuevo empieza en SP10-A12. **Esta
> semana no hay clase con la profesora ni reuniones del equipo** (decisión de Luis): el avance se ve en GitHub y las dudas van al
> grupo de WhatsApp con el id de tu actividad. **Siguen las dos reglas del Sprint 9:** nadie espera a nadie, y **no hay prórroga**.

## Fechas

| Cuándo | Qué |
|---|---|
| **Lunes 23-nov (noche)** | Se publica este reparto y la guía. Ya puedes empezar |
| Martes 24 al jueves 26 | Funciones, defectos y arrastres de código. Las sesiones de usabilidad pueden empezar el miércoles 25 sobre lo desplegado (anota la fecha) |
| **Jueves 26-nov 20:00** | **Cierre de código, sin prórroga:** tu PR abierto con la CI en verde. Después de esta hora no entra ninguna función nueva |
| Jueves 26-nov 22:00 | Luis integra y despliega la **versión candidata**: sobre ella se prueba todo |
| Viernes 27-nov antes de las 12:00 | Francisco corre CU-09 y deja listas las dos cuentas de prueba |
| Viernes 27 y sábado 28 | Pruebas de funcionalidad sobre la versión candidata, y lo que falte de usabilidad |
| **Sábado 28-nov 20:00** | **Cierre de todo lo demás, sin prórroga:** tus `.md`, capturas y hojas de pruebas en GitHub |
| Domingo 29-nov 18:00 | Francisco y Mariana entregan los resultados consolidados; Luis manda el borrador del documento a María Fernanda; cada defecto grave llega a su dueño |
| Lunes 30-nov 14:00 | Correcciones de los defectos graves en un PR en verde (Mau las del motor; los demás, quien sea dueño y quiera). Revisión de María Fernanda |
| Lunes 30-nov 16:00 a 20:00 | Luis integra y despliega lo corregido; **cada quien re-prueba lo suyo que falló**; Juan José ensaya la demostración desde cero |
| Lunes 30-nov 22:00 | `develop` se libera a `main` con la etiqueta `v1.0`. Te llega tu reporte prellenado |
| **Martes 1 y miércoles 2-dic** | Presentación en clase con los tres proyectos de prueba en vivo. Documento y **tu reporte individual en Teams** (la tarea «Entregable Sprint 10» cierra el 1-dic 23:59) |
| 1 al 11-dic (Sprint 11) | Solo diapositivas y ensayo general. Ninguna función nueva |
| **Viernes 11-dic** | Presentación final de Sentinels. Asistencia obligatoria también el 15 y 16-dic |

**Sin prórroga.** Lo que llegue después de su hora vale **0 %** en esa subactividad, aunque esté bien hecho, y nadie lo termina por
ti. Si a la hora del cierre tu PR está en rojo, esa subactividad no cuenta.

## Lo que cambió para este sprint

1. **Es el último.** Lo que no quede en `v1.0` el lunes 30-nov no se presenta. Por eso hay **dos cierres**: el de código (jueves) y
   el de todo lo demás (sábado). Entre los dos se prueba una versión que ya no cambia, y el lunes solo entran correcciones de lo
   que encontraron las pruebas.
2. **Todos prueban.** La profesora pidió evaluar *«cada caso de uso exhaustivamente»* con *«una única calificación»* del proyecto,
   y probar la usabilidad con *«mínimo dos, máximo tres personas»* por integrante (`requerimientos/enunciado-de-la-maestra.md`
   §15). Los planes ya están hechos (SP9-A32 de Francisco y SP9-A33 de Mariana); ahora **cada quien ejecuta su parte** (SP10-A26
   a A36) y Francisco y Mariana juntan los resultados (A09 y A10). Tu hoja ya está creada en `pruebas/`, con tus trayectorias.
3. **Lo que faltó del Sprint 9 se termina,** con su responsable: historial (A12 Sergio), proyecto «Estacionamiento» (A13 Sergio),
   manual (A25 Hannia), la prueba 3 de «Tienda» (A14 Jorge), la evidencia de exportar y las capturas del «Cajero» (A16 Jessica) y
   la administración con capturas y el «Gimnasio» (A18 Juan José). Lo que el Sprint 9 contó como fuera de fecha se queda en su %;
   aquí solo se termina lo que faltaba.
4. **Calidad de producción:** errores claros en toda la web (A17), páginas de error y títulos (A15), accesibilidad de las pantallas
   nuevas (A20), un barrido de autorización con dos cuentas en todas las rutas (A19), los defectos conocidos del motor (A01) y un
   README con el que alguien ajeno instala el proyecto desde cero (A02).
5. **Para el 1 y 2 de diciembre:** tres proyectos de prueba listos para intercambiarse (A11 Diego) y un guion de demostración con
   datos fijos, ensayado desde cero (A05 Juan José). *«Eso puede pasar en un sprint, pero no en una presentación final»*
   (profesora, 27-oct).
6. **Lo que estaba en el Sprint 11 se adelanta:** SP11-A01 (ejecución de funcionalidad) → A09 y A26–A36 · SP11-A02 (usabilidad) →
   A10 y A26–A36 · SP11-A03 (manual y README) → A25 y A02 · SP11-A04 (código final en la rama de liberación) → A04 · SP11-A05
   (presentación y ensayo) → A22 y A05; las diapositivas y el ensayo general se quedan en el Sprint 11.
7. **SP10-A06 (prueba de carga y simulacro de recuperación) no entra:** la profesora dijo que las pruebas de estrés *«no es el
   objetivo»* (27-oct) y el simulacro necesita cuentas de pago. **SP10-A08** (arrastres) se reparte en A12, A13, A14, A16, A18 y
   A25, cada una con su dueño.
8. **Sigue vigente:** el código del usuario jamás se ejecuta ni se importa en la API; cero `dark:` y cero colores escritos a mano;
   `globals.css` no se edita a mano; dos cuentas = dos navegadores; capturas con la barra de direcciones y sin editar; los
   esperados se escriben antes de probar; cada `.md` termina con **«Qué hice, con mis palabras»**.

## Cómo se repartió (carga)

**S** sencilla (≈ 1–2 h) = 1 punto · **M** media (≈ 2–4 h) = 2 · **C** compleja (≈ 4–8 h) = 3. Como es el último sprint, la meta
sube a **7–9 puntos por persona**; las pruebas valen C para todos. Luis lleva además la coordinación y la integración; el manual de
Hannia cuenta como C y es grande.

| Persona | Subequipo | Actividades (carga) | Puntos |
|---|---|---|---|
| Luis | Núcleo | A04 (C) · A26 (C) | 6 |
| Sergio | Núcleo | A12 (C) · A13 (M) · A27 (C) | 8 |
| Mau | Núcleo | A01 (C) · A03 (M) · A07 (M) · A28 (C) | 10 |
| Jorge | Plataforma | A15 (M) · A02 (M) · A14 (S) · A29 (C) | 8 |
| Jessica | Plataforma | A17 (C) · A16 (M) · A30 (C) | 8 |
| Juan José | Plataforma | A19 (M) · A05 (M) · A18 (M) · A31 (C) | 9 |
| Diego | Plataforma | A20 (M) · A11 (C) · A32 (C) | 8 |
| María Fernanda | Análisis y doc. | A22 (M) · A21 (M) · A33 (C) | 7 |
| Francisco | Análisis y doc. | A23 (M) · A09 (C) · A34 (C) | 8 |
| Mariana | Análisis y doc. | A24 (M) · A10 (C) · A35 (C) | 8 |
| Hannia | Análisis y doc. | A25 (C) · A36 (C) | 6 |

**No entra en este sprint:** funciones nuevas después del jueves 26-nov · bloquear o eliminar cuentas (RF-31) · cuota de análisis
por día · el servidor del entorno aislado (sin el voto del equipo por el costo) · aplicar una corrección al proyecto del usuario
desde la web: nunca · pruebas de carga y de estrés · el simulacro de recuperación (SP10-A06).

## Reglas de esta carpeta

1. Tu archivo va en `docs/insumos/sprint-10/` con **exactamente** el nombre que dice tu actividad; tus hojas de pruebas, en
   `docs/insumos/sprint-10/pruebas/` (ya están creadas: llénalas, no las renombres).
2. **Ni boletas, ni correos reales, ni nombres de las personas de la encuesta, ni llaves, ni contraseñas, ni tokens** en archivos,
   capturas ni mensajes. Antes de cada commit: `git grep -nE "AIza|AQ\.|sk-ant" -- docs api web` debe salir vacío.
3. **Código: una rama por actividad** y PR a `develop`. **Nadie empuja directo a `develop`.** Integra Luis, **con la CI en verde**.
   Un conflicto se resuelve en tu rama y en tu computadora. El PR lleva la salida de `pytest` o de `npm run build`.
4. **Ninguna actividad espera a otra persona.** Si necesitas algo que no existe, lo haces tú dentro de tu actividad o lo dices en tu
   `.md` antes del cierre.
5. **Después del jueves 26-nov 20:00 solo entran correcciones** de defectos que encontraron las pruebas, en un PR que diga qué
   trayectoria o qué área de mejora corrige.
6. **El código que suben los usuarios jamás se ejecuta ni se importa en la API.** Los proyectos de prueba los corres tú, en tu
   computadora.
7. **Todo lo que solo una cuenta debe poder hacer lleva su prueba con dos cuentas.** Lo de administrador da 403 a quien no lo es.
8. **Una migración de base de datos va en tu rama y la aplica Luis después de auditarla**; nadie la aplica por su cuenta.
9. **Los esperados se escriben antes de probar.** En las pruebas de funcionalidad, el resultado esperado ya está escrito en el plan
   SP9-A32: tu captura se toma **antes** de escribir el resultado.
10. **Una captura cuenta si muestra la barra de direcciones y no está editada.**
11. **Un número medido lleva con qué se midió, cuándo y dónde** (modelo, computadora o servidor, fecha y hora).
12. Cada `.md` termina con **«Qué hice, con mis palabras»** (3 a 5 líneas tuyas). Si una subactividad no se pudo, **escribe por
    qué** antes de su cierre.

## Qué entrega cada quien

### Funciones y defectos — código, cierre jueves 26-nov 20:00

**SP10-A12 · Historial y comparación de dos análisis (RF-27, arrastre de SP9-A03)** — Sergio · C · rama `feat/nucleo/historial` (ponla al día con `develop` antes de seguir) · `vera-historial-s10.md` · **jue 26-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A12.1 | `GET /proyectos/{id}/analisis` lista los análisis del proyecto del más nuevo al más viejo (fecha, total, versión del motor, versión del código); otra cuenta recibe 404 (prueba con dos cuentas) |
| A12.2 | `GET /proyectos/{id}/analisis/comparar?a=…&b=…` devuelve los hallazgos **nuevos**, **resueltos** y **persistentes** entre dos análisis (por la clave del hallazgo), con una prueba sobre dos análisis cuyo resultado escribiste a mano antes |
| A12.3 | En la página del proyecto, «Historial»: la lista de análisis y la comparación de dos, con las tres listas y sus conteos; con un solo análisis dice que hace falta otro; `npm run build` y `tsc` sin errores con el sistema de diseño de hoy (en el Sprint 9 falló por una variante que no existe) y sus pruebas (vitest) |
| A12.4 | `vera-historial-s10.md` con capturas en claro y oscuro de un proyecto analizado, corregido en el editor y analizado otra vez |
**No incluye:** borrar análisis; las versiones de un archivo del editor; comparar proyectos distintos.

**SP10-A01 · Defectos conocidos del motor y de la IA** — Mau · C · rama `fix/nucleo/defectos-sp10` · `santiago-defectos-s10.md` · **jue 26-nov 20:00 (A01.4: lun 30-nov 14:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A01.1 | El motor deja de reportar como «código muerto» las funciones de prueba (`tests/`, `test_*.py`, funciones `test_*`) (PA-036.5), con una prueba que se pone roja sin el arreglo |
| A01.2 | Una alternativa de corrección (RF-33) que llama a una función que no está definida ni importada en el archivo se descarta y dice por qué, en vez de inventarla (PA-027.6, `correccion.py`), con su prueba |
| A01.3 | «Probar una regla» da el mismo resultado con los mismos datos (PA-037.3): tabla de 5 corridas seguidas con el mismo proyecto y la misma regla, antes y después del arreglo |
| A01.4 | Los defectos del motor o de la IA que salgan de las pruebas del sábado, corregidos en un PR en verde el **lunes 30-nov 14:00**, o «ninguno del motor» dicho así en `santiago-defectos-s10.md` |
**No incluye:** cambiar el modelo desplegado; reglas nuevas del motor; defectos de la web (son de A17).

**SP10-A17 · Errores claros en toda la web y sesión que no se pierde** — Jessica · C · rama `fix/plataforma/errores-sesion` · `toribio-errores-s10.md` · **jue 26-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A17.1 | Toda pantalla que llama a la API muestra el `mensaje` del formato `{codigo, mensaje}`: hoy `reglas-probar.ts`, `explicaciones.ts` y `contexto/page.tsx` solo leen `detail` (PA-036.4); una prueba (vitest) por cada lector corregido |
| A17.2 | En la portada (`/`) la sesión renovada se guarda y no se pierde al recargar (PA-036.6), con su prueba |
| A17.3 | Ninguna pantalla muestra texto crudo del servidor (traza, `detail` en inglés, JSON): barrido con `grep` de los lugares que leen errores, con la lista en tu `.md` |
| A17.4 | `toribio-errores-s10.md` con capturas de antes y después de cada error corregido |
**No incluye:** cambiar los mensajes de la API (si falta uno, se avisa a su dueño); rediseñar pantallas.

**SP10-A15 · Acabado de producción de la web: páginas de error, títulos y metadatos** — Jorge · M · rama `feat/plataforma/acabado-produccion` · `mendoza-acabado-s10.md` · **jue 26-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A15.1 | Página 404 propia (`not-found.tsx`) y pantalla de error (`error.tsx` y `global-error.tsx`) con el sistema de diseño, un camino de regreso y sin el mensaje crudo, con su prueba |
| A15.2 | Cada página tiene su título en la pestaña («Proyectos · Sentinels», «Administración · Sentinels»…) y su descripción, y la pestaña lleva el ícono de Sentinels |
| A15.3 | `mendoza-acabado-s10.md` con capturas en claro y oscuro, en teléfono y computadora |
**No incluye:** cambiar el diseño de las pantallas que ya existen; analítica o rastreo de usuarios.

**SP10-A20 · Accesibilidad de las pantallas nuevas (RNF-09)** — Diego · M · rama `fix/plataforma/accesibilidad-s10` · `gonzalez-accesibilidad-s10.md` · **jue 26-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A20.1 | Lighthouse (Accesibilidad) medido **antes** en `/admin`, la vista del reporte para imprimir, el editor y la página del contexto, con fecha, dirección y computadora |
| A20.2 | Corregido lo que baja el puntaje sin cambiar el diseño: **90 o más en las cuatro**, con la captura del después |
| A20.3 | Las cuatro sin desbordarse a 390 px, en claro y oscuro, con captura |
**No incluye:** cambiar colores del sistema de diseño (tokens); pantallas medidas en el Sprint 9.

**SP10-A19 · Barrido de autorización con dos cuentas en todas las rutas (RN-05)** — Juan José · M · rama `test/plataforma/autorizacion` · `valois-autorizacion-s10.md` · **jue 26-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A19.1 | Tabla de **todas** las rutas de la API, sacada de `/openapi.json` (no a mano), con lo que debe pasar con la cuenta dueña, con otra cuenta y sin sesión |
| A19.2 | Una prueba (pytest) por ruta que recibe un proyecto: otra cuenta recibe 404 y sin sesión 401; las de `/admin` dan 403 a quien no es administrador; todas en verde en la CI |
| A19.3 | Si alguna ruta deja ver o cambiar algo ajeno: aviso a Luis **en privado** el mismo día, con la ruta y la prueba roja (no en el grupo); o «ninguna» dicho así |
**No incluye:** cambiar políticas de la base (las escribe su dueño y las aplica Luis tras auditarlas).

### Mediciones, instalación y demostración

**SP10-A03 · Tabla de precisión por regla (RNF-04)** — Mau · M · `santiago-precision-s10.md` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A03.1 | Con el corpus etiquetado (`api/tests/corpus/`) y el código de la versión candidata, tabla por regla: detectados ÷ sembrados y falsos positivos en archivos limpios, **generada por un comando** (no a mano), con fecha y SHA |
| A03.2 | Las mismas columnas con los defectos sembrados en la prueba 3 de los proyectos de prueba del Sprint 9 (¿lo encontró?) |
| A03.3 | Cada regla por debajo de 90 % o con falsos positivos, con su causa dicha tal cual |
**No incluye:** agregar reglas; tocar el corpus para que suba el número.

**SP10-A07 · Métricas de la IA con el modelo final (RNF-17)** — Mau · M · `santiago-metricas-ia-s10.md` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A07.1 | La tabla de métricas de la IA medida otra vez con el modelo y las instrucciones de la versión candidata: modelo, fecha, tokens, tiempo y respuestas válidas ÷ pedidas |
| A07.2 | La clasificación del contexto (`contexto-v2`) medida con 5 o más proyectos de prueba del Sprint 9 (sus `ESPERADO.md`) además de tus 3 contextos: bien ÷ mostrados por tipo (PA-038.6) |
| A07.3 | Antes (Sprint 9) y después, y lo que sigue fallando, dicho tal cual |
**No incluye:** cambiar de proveedor; gastar más consultas de las que dé el administrador.

**SP10-A02 · Instalación desde cero con el README en una computadora ajena (RNF-07)** — Jorge · M · rama `docs/plataforma/readme-final` · `mendoza-instalacion-s10.md` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A02.1 | `README.md` de la raíz al día: qué es Sentinels, la dirección desplegada, requisitos (Node, Python 3.12), las variables de `.env.example` (solo nombres), cómo correr `api/` y `web/`, cómo correr las pruebas y cómo se despliega; sin llaves |
| A02.2 | En una computadora que nunca ha tenido el proyecto, clonar y seguir **solo** el README hasta ver la web en `localhost` hablando con la API local: tabla paso a paso con tiempo, sí o no y qué hubo que corregir |
| A02.3 | Lo que falló en A02.2 corregido en el README (PR en verde) y una segunda corrida limpia, con captura |
**No incluye:** desplegar; cambiar el stack; poner llaves reales en cualquier archivo.

**SP10-A11 · Tres proyectos de prueba listos para el 1 y 2 de diciembre** — Diego · C · `gonzalez-proyectos-demo-s10.md` · carpeta `docs/insumos/sprint-10/proyectos-demo/` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A11.1 | Biblioteca (nivel A), Cafetería (nivel C) y Veterinaria (nivel D) del Sprint 9, cada uno corrido desde cero en tu computadora con solo su `README.md` (demostración y `pytest` en verde), con captura |
| A11.2 | Cada uno empacado para intercambiarse con otro equipo: su zip **sin** `ESPERADO.md`, `PRUEBA.md` ni capturas, y su documentación, en `docs/insumos/sprint-10/proyectos-demo/` |
| A11.3 | Las tres pruebas (clasificación, regla que no se cumple y defecto con la alternativa aplicada) corridas otra vez en la versión candidata, comparadas con el resultado del Sprint 9 |
**No incluye:** cambiar el código de los proyectos (si algo no corre, se avisa a su autor); proyectos nuevos.

**SP10-A05 · Demostración controlada: guion, datos fijos y ensayo desde cero** — Juan José · M · `valois-demo-s10.md` · **sáb 28-nov 20:00 (A05.3: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A05.1 | Guion de la demostración de 10 a 15 minutos (base del 1–2 de diciembre y del 11 de diciembre): pasos en orden, qué se abre y qué debe verse en cada uno |
| A05.2 | Datos fijos: una cuenta de demostración y los proyectos que usa, ya cargados en lo desplegado y nombrados en el guion (la contraseña la guarda Luis; **nunca** en el repo) |
| A05.3 | Ensayo desde cero el **lunes 30-nov** sobre lo desplegado, en una computadora que no es de Núcleo: cronometrado, tabla de cada paso con sí o no, y lo que falló avisado a su dueño con la hora |
**No incluye:** las diapositivas (A22 y Sprint 11); cambiar el código.

### Arrastres del Sprint 9

**SP10-A13 · Proyecto de prueba «Estacionamiento» y su prueba manual (arrastre de SP9-A09)** — Sergio · M · rama `docs/proyectos/vera` · carpeta `docs/insumos/sprint-10/proyectos/vera-estacionamiento/` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A13.1 | El proyecto corre (Python 3.12, solo biblioteca estándar y `pytest`, 150 a 600 líneas en 3 o más archivos `.py`, 5 o más reglas de negocio programadas): captura de la demostración y de `pytest` con 5 o más pruebas en verde |
| A13.2 | `DOCUMENTACION.md` de **nivel B** (solo reglas de negocio) y `ESPERADO.md` con hora de commit **anterior** a la prueba 1 |
| A13.3 | Pruebas 1 y 2 en la web desplegada, en `PRUEBA.md` con la misma plantilla del Sprint 9 y captura |
| A13.4 | Prueba 3: un defecto de la lista cerrada sembrado en una copia, la alternativa aplicada a mano, la demostración y `pytest` corridos otra vez, con captura y tres líneas de conclusión |
**No incluye:** corregir Sentinels si algo falla; proyectos con red o base de datos.

**SP10-A14 · Prueba 3 del proyecto «Tienda en línea» completa (arrastre de SP9-A11.5)** — Jorge · S · `docs/insumos/sprint-09/proyectos/mendoza-tienda/PRUEBA.md` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A14.1 | En una copia del proyecto, la alternativa recomendada aplicada a mano y la demostración y `pytest` corridos otra vez, con captura |
| A14.2 | La conclusión de tres líneas en `PRUEBA.md`: ¿la alternativa era correcta y el proyecto sigue haciendo lo que debe? |
**No incluye:** cambiar la prueba 1 o la 2.

**SP10-A16 · Evidencia real de la exportación y capturas del «Cajero» (arrastres de SP9-A02.4 y A12.3–A12.5)** — Jessica · M · `toribio-exportar-s10.md` · `docs/insumos/sprint-09/proyectos/toribio-cajero/` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A16.1 | `toribio-exportar-s10.md` con el PDF y el JSON de un **análisis real** de la versión desplegada y la comprobación: mismos hallazgos que la pantalla (criterio de RF-26) |
| A16.2 | Las capturas de las pruebas 1, 2 y 3 del «Cajero» tomadas otra vez en lo desplegado, guardadas en `toribio-cajero/capturas/` y citadas en su `PRUEBA.md`; si un resultado cambió, se dice |
**No incluye:** cambiar la exportación.

**SP10-A18 · Administración con capturas, «no medido» en claro y la prueba 3 del «Gimnasio» (arrastres de SP9-A04.4, A24.1 y A13.5)** — Juan José · M · `valois-admin-s10.md` · `docs/insumos/sprint-09/proyectos/valois-gimnasio/` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A18.1 | `valois-admin-s10.md` con capturas: `/admin` con la cuenta administradora (Luis te da acceso) y el 403 con una que no lo es, y el antes y después de apagar una regla |
| A18.2 | La captura que faltaba de «no medido» en modo claro, en Vercel |
| A18.3 | La prueba 3 del «Gimnasio» corrida otra vez (en el Sprint 9 falló el proveedor), con su resultado y conclusión en `PRUEBA.md` |
**No incluye:** cambiar la administración.

### Documentos finales

**SP10-A25 · Manual de usuario (RNF-15, arrastre de SP9-A05)** — Hannia · C · `ortiz-manual-s10.md` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A25.1 | Índice y secciones, para alguien que programa en Python y nunca ha usado Sentinels: entrar; crear un proyecto (zip, GitHub y pegado); el contexto; analizar y leer el tablero con sus filtros; el detalle, la explicación y las alternativas; exportar; el historial; el editor; la administración |
| A25.2 | Cada paso con una captura de lo desplegado y lo que el usuario ve si algo falla |
| A25.3 | Una persona fuera del equipo hace tres tareas siguiendo solo el manual; tabla de dónde se atoró y lo que corregiste por eso |
| A25.4 | Listo para pegarse en el documento final: sin «yo», con los ids de requerimientos |
**No incluye:** las funciones que no estén en la versión candidata del jueves 26-nov.

**SP10-A23 · Fichas de los casos de uso al día con la versión final** — Francisco · M · `santiago-illoldi-fichas-s10.md` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A23.1 | Tus tres archivos del Sprint 9 movidos de la raíz del repositorio a `docs/insumos/sprint-09/` con `git mv` (PA-038.3) |
| A23.2 | Cada ficha que SP9-A32.1 marcó «cambió» corregida con lo que hace la versión candidata, y lo que pasa con CU-11 dicho |
| A23.3 | CU-07 y CU-08 (exportar y comparar) escritas contra lo desplegado, y CU-10 marcado fuera de alcance con su motivo |
**No incluye:** cambiar el sistema para que coincida con una ficha.

**SP10-A24 · Glosario final del proyecto** — Mariana · M · `flores-glosario-final.md` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A24.1 | Los glosarios de los Sprints 1 a 9 unidos en uno, sin duplicados, en orden alfabético, con su definición en una línea |
| A24.2 | Cada término con su fuente en APA 7, y los que ya no aplican quitados con su motivo |
**No incluye:** términos que el sistema no usa.

**SP10-A22 · Estructura y guion de la presentación final del 11 de diciembre** — María Fernanda · M · `olivares-presentacion-final-s10.md` · **sáb 28-nov 20:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A22.1 | Estructura de una hora con lo que pidió la profesora (introducción y enfoque, arquitectura, cómo se resolvió, seguridad, pruebas, demostración controlada, resultados de funcionalidad y usabilidad): bloque, minutos y quién presenta; **los 11 participan** |
| A22.2 | Por bloque, qué se dice en 3 a 5 viñetas y qué se muestra, con su fuente en el documento |
| A22.3 | Las preguntas probables de la profesora o de un invitado, con quién responde cada una |
**No incluye:** las diapositivas finales (las arma Luis en el Sprint 11 sobre esta estructura).

### Pruebas de funcionalidad y usabilidad — una por integrante

**SP10-A26 · Pruebas de funcionalidad (CU-07 y CU-10) y de usabilidad** — Luis · C · `docs/insumos/sprint-10/pruebas/martinez-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/martinez-usabilidad.md` · **sáb 28-nov 20:00 (A26.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A26.1 | Las 9 trayectorias de CU-07 y CU-10 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A26.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`martinez-01`, `martinez-02`) y sin nombres ni correos |
| A26.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A26.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A27 · Pruebas de funcionalidad (CU-13 y CU-16) y de usabilidad** — Sergio · C · `docs/insumos/sprint-10/pruebas/vera-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/vera-usabilidad.md` · **sáb 28-nov 20:00 (A27.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A27.1 | Las 9 trayectorias de CU-13 y CU-16 (T16.3 y T16.4 en tu computadora con el entorno aislado) corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A27.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`vera-01`, `vera-02`) y sin nombres ni correos |
| A27.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A27.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A28 · Pruebas de funcionalidad (CU-14 y CU-08) y de usabilidad** — Mau · C · `docs/insumos/sprint-10/pruebas/santiago-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/santiago-usabilidad.md` · **sáb 28-nov 20:00 (A28.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A28.1 | Las 11 trayectorias de CU-14 y CU-08 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A28.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`santiago-01`, `santiago-02`) y sin nombres ni correos |
| A28.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A28.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A29 · Pruebas de funcionalidad (CU-02) y de usabilidad** — Jorge · C · `docs/insumos/sprint-10/pruebas/mendoza-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/mendoza-usabilidad.md` · **sáb 28-nov 20:00 (A29.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A29.1 | Las 8 trayectorias de CU-02 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A29.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`mendoza-01`, `mendoza-02`) y sin nombres ni correos |
| A29.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A29.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A30 · Pruebas de funcionalidad (CU-03) y de usabilidad** — Jessica · C · `docs/insumos/sprint-10/pruebas/toribio-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/toribio-usabilidad.md` · **sáb 28-nov 20:00 (A30.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A30.1 | Las 13 trayectorias de CU-03 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A30.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`toribio-01`, `toribio-02`) y sin nombres ni correos |
| A30.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A30.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A31 · Pruebas de funcionalidad (CU-06) y de usabilidad** — Juan José · C · `docs/insumos/sprint-10/pruebas/valois-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/valois-usabilidad.md` · **sáb 28-nov 20:00 (A31.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A31.1 | Las 11 trayectorias de CU-06 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A31.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`valois-01`, `valois-02`) y sin nombres ni correos |
| A31.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A31.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A32 · Pruebas de funcionalidad (CU-05 y CU-15) y de usabilidad** — Diego · C · `docs/insumos/sprint-10/pruebas/gonzalez-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/gonzalez-usabilidad.md` · **sáb 28-nov 20:00 (A32.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A32.1 | Las 9 trayectorias de CU-05 y CU-15 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A32.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`gonzalez-01`, `gonzalez-02`) y sin nombres ni correos |
| A32.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A32.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A33 · Pruebas de funcionalidad (CU-04) y de usabilidad** — María Fernanda · C · `docs/insumos/sprint-10/pruebas/olivares-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/olivares-usabilidad.md` · **sáb 28-nov 20:00 (A33.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A33.1 | Las 8 trayectorias de CU-04 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A33.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`olivares-01`, `olivares-02`) y sin nombres ni correos |
| A33.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A33.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A34 · Pruebas de funcionalidad (CU-09) y de usabilidad** — Francisco · C · `docs/insumos/sprint-10/pruebas/santiago-illoldi-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/santiago-illoldi-usabilidad.md` · **sáb 28-nov 20:00 (A34.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A34.1 | Las 9 trayectorias de CU-09 (**primero, el viernes 27-nov antes de las 12:00**, con la cuenta administradora: deja las dos cuentas de prueba que piden T05.5, T12.6 y T13.5) corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A34.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`santiago-illoldi-01`, `santiago-illoldi-02`) y sin nombres ni correos |
| A34.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A34.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A35 · Pruebas de funcionalidad (CU-12 y CU-17) y de usabilidad** — Mariana · C · `docs/insumos/sprint-10/pruebas/flores-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/flores-usabilidad.md` · **sáb 28-nov 20:00 (A35.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A35.1 | Las 10 trayectorias de CU-12 y CU-17 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A35.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`flores-01`, `flores-02`) y sin nombres ni correos |
| A35.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A35.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

**SP10-A36 · Pruebas de funcionalidad (CU-01) y de usabilidad** — Hannia · C · `docs/insumos/sprint-10/pruebas/ortiz-funcionalidad.md` y `docs/insumos/sprint-10/pruebas/ortiz-usabilidad.md` · **sáb 28-nov 20:00 (A36.4: lun 30-nov 20:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A36.1 | Las 8 trayectorias de CU-01 corridas en la **versión candidata** (del viernes 27 al sábado 28), una fila por trayectoria en tu hoja de funcionalidad: resultado (Pasa, Falla, No se pudo o Cambió la ficha), fecha y hora, computadora y captura con la barra de direcciones; ninguna fila vacía |
| A36.2 | Dos sesiones de usabilidad (o tres) con personas que programan y no son del equipo, con las 5 tareas y el cuestionario de SP9-A33, registradas en tu hoja de usabilidad con código anónimo (`ortiz-01`, `ortiz-02`) y sin nombres ni correos |
| A36.3 | De cada sesión, 1 o más áreas de mejora con su evidencia: qué se vio, en qué pantalla y cómo lo cambiarías |
| A36.4 | **Re-prueba del lunes 30-nov (16:00 a 20:00):** cada trayectoria tuya que quedó Falla o Cambió la ficha, corrida otra vez sobre lo desplegado ese día, con su fila nueva; o «ninguna falló» dicho así |
**No incluye:** corregir lo que falla (se anota a quién le toca); probar lo que tú programaste o la ficha que tú escribiste.

### Consolidación, revisión e integración

**SP10-A09 · Resultados de funcionalidad: consolidación y calificación (ejecución del plan SP9-A32)** — Francisco · C · `santiago-illoldi-resultados-funcionalidad-s10.md` · **dom 29-nov 18:00 (A09.4: lun 30-nov 22:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A09.1 | La tabla de resumen por caso de uso de SP9-A32 §3 llena con las 11 hojas de `pruebas/`: % de cada caso de uso y cuántas trayectorias pasan, fallan, no se pudieron o cambió la ficha; las que nadie corrió, dichas así |
| A09.2 | La calificación única del proyecto (promedio simple, como se fijó **antes** de probar) y el control pasan ÷ probadas |
| A09.3 | Recomendaciones de la IA correctas ÷ evaluadas (T12.1, T13.1, T14.2 y T17.2), y la lista de fallas con su dueño |
| A09.4 | Después de la re-prueba del lunes 30-nov, la calificación final con su antes y después |
**No incluye:** cambiar los criterios después de ver resultados; correr las pruebas de otros.

**SP10-A10 · Resultados de usabilidad: consolidación e informe de áreas de mejora (ejecución del plan SP9-A33)** — Mariana · C · `flores-resultados-usabilidad-s10.md` · **dom 29-nov 18:00**
| Sub | Se da por hecho cuando… |
|---|---|
| A10.1 | Cuántas sesiones válidas hubo (programa, no es del equipo, no repetida) de las 22 a 33 esperadas, por integrante |
| A10.2 | Las cinco tareas: completadas sin ayuda ÷ intentadas; las ocho escalas con su media y su mediana |
| A10.3 | El informe de áreas de mejora: cada una con su evidencia anónima, la pantalla, personas afectadas ÷ sesiones válidas, cómo la cambiaríamos y su prioridad |
| A10.4 | Las tres áreas de mayor prioridad entregadas a su dueño el domingo, y el lunes 30-nov 22:00 lo que se corrigió y lo que queda como trabajo futuro |
**No incluye:** corregir la interfaz; sumar participantes después del sábado.

**SP10-A21 · Revisión de coherencia y estilo del documento del Sprint 10 y del documento final** — María Fernanda · M · `olivares-revision-sprint10.md` · **lun 30-nov 14:00 (el borrador te llega el dom 29-nov 18:00)**
| Sub | Se da por hecho cuando… |
|---|---|
| A21.1 | Nombre exacto del archivo revisado y 1 o más hallazgos o «sin hallazgos» por sección, con cita de la línea |
| A21.2 | Cada % y cada calificación de las pruebas coincide con las hojas de `pruebas/` y con los resultados de Francisco y Mariana, comprobado contra el PDF con su página |
**No incluye:** reescribir secciones.

**SP10-A04 · Integración, liberación v1.0, documento final y entrega** — Luis · C · `entregables/sprint-10/` · **jue 26-nov 22:00 · lun 30-nov 22:00 · mar 1-dic**
| Sub | Se da por hecho cuando… |
|---|---|
| A04.1 | **Jueves 26-nov 22:00:** los PR en verde integrados en orden y la **versión candidata** desplegada en Render y Vercel, con la lista de lo que entró y lo que no |
| A04.2 | **Lunes 30-nov:** las correcciones de defectos graves de las pruebas integradas y desplegadas, y `develop` liberado a `main` con la etiqueta `v1.0` |
| A04.3 | Documento del Sprint 10 con los resultados de funcionalidad y usabilidad, y documento final del proyecto, aprobados y en Teams el martes 1-dic |
| A04.4 | Presentación del Sprint 10 con alcance y planeación detrás de la portada |
**No incluye:** el reporte individual de cada integrante; terminar trabajo de otro después del corte.

**SP10-A37 · Reporte individual del Sprint 10** — los 11: el lunes 30-nov te llega en `.docx` con un espacio por subactividad;
pega tus capturas (sin correos ni llaves) y súbelo tú en PDF a Teams antes del martes 1-dic 23:59. En este sprint no hay reuniones:
el % de asistencia no aplica.

## Demo del martes 1-dic (lo que se abre en clase)

1. Los tres proyectos de prueba corriendo, con su documentación; uno de ellos metido en Sentinels en vivo, con la alternativa
   recomendada aplicada al código y la demostración corrida otra vez.
2. El historial con la comparación de dos análisis, el tablero con filtros y el reporte exportado.
3. La calificación de funcionalidad por caso de uso y del proyecto, y las tres áreas de mejora más importantes de la encuesta.
4. La tabla de precisión por regla y las métricas de la IA con el modelo final.
