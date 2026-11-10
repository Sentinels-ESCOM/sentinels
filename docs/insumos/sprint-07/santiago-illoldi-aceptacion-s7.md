# SP7-A25 · Pruebas de aceptación de las alternativas de corrección y de la optimización

- **Actividad:** SP7-A25 · Pruebas de aceptación de las alternativas y de la optimización (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 6 de noviembre de 2026 · entrega: sábado 7-nov 20:00
- **Archivo:** `docs/insumos/sprint-07/santiago-illoldi-aceptacion-s7.md`
- **Fuente de los criterios:** RF-35: el texto de Luis Fernando en el documento del Sprint 7 (SP7-A13.2); mientras no esté, `docs/insumos/sprint-07/LEEME.md` («Lo que cambió para este sprint», punto 1) y la guía del Sprint 7, secciones 1.1, 7.1, 8.2, 8.3 y 8.4. RF-18: `Sentinels_Sprint-02_Documento-BORRADOR.pdf`, sección 4.1.1 (RF-18 y RF-07). Contrato: guía del Sprint 7, sección 7 (Jessica, SP7-A14).
- **Lo usa:** SP7-A26 (ejecución el domingo 8-nov en la web desplegada) y la demo del martes 10-nov.

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A25.1 | Escenarios de RF-35 con su criterio citado: varias alternativas, una sola con su razón, ninguna recomendable, una saboteada que debe salir «rompe», sin entorno aislado («no se pudo validar») | ✓ | Sección 3, AC-S7-01 a AC-S7-05 |
| A25.2 | Escenarios de RF-18 con el corpus de A24: cada patrón y el archivo limpio | ✓ | Sección 4, AC-S7-06 a AC-S7-10 |
| A25.3 | Columna «resultado» vacía, lista para A26 | ✓ | Todas las tablas y la sección 5 |
| A25.4 | Guion de pruebas de aceptación del cierre del curso, con P-03 y P-14 completas y la lista de las demás con quién la escribe | ✓ | Sección 6 (y `base-guion-aceptacion.md` complementado) |

**No incluye:** escenarios del resumen (RF-34); la repetición de AC-S5-06, AC-S6-03 y AC-S6-04 (SP7-A26.2, va en el archivo de A26); los tiempos antes y después (RF-20, Sprint 8); bucles anidados (fuera de SP7-A01 y SP7-A24).

**Alcance de los criterios.** RF-35 es un requisito nuevo del 3-nov y no está en el documento del Sprint 2. Sus criterios se citan del `LEEME.md` y de la guía del Sprint 7; cuando Luis Fernando publique el texto de RF-35 con su criterio medible (SP7-A13.2), se sustituye el texto citado sin cambiar los resultados esperados. Los escenarios de RF-35 usan el conjunto de validación de Mariana (SP7-A23), cuyos esperados (`esperado.json`) se escribieron antes de correr el modelo. Para RF-18, el criterio es «Mismo criterio de corpus que RF-07», es decir, «al menos el 90 % de los casos sembrados y 0 falsos positivos en el archivo limpio»; con 4 patrones sembrados, el 90 % exige detectar los 4.

**Dónde se corre cada escenario.** Todo se corre en Vercel, salvo la validación con pruebas que sí se ejecutan («conserva» y «rompe»): Render no ejecuta Docker, así que en Vercel la validación debe decir «no se pudo validar: el entorno aislado no está disponible en el servidor» (AC-S7-03 y AC-S7-05), y AC-S7-04 se corre en la computadora de Sergio con el entorno aislado encendido, como indica el `LEEME.md` del Sprint 7 (punto 3). En ese escenario Francisco dirige los pasos y toma las capturas.

**Seguridad de la prueba.** Una alternativa se muestra, nunca se aplica al proyecto del usuario. Las pruebas del conjunto de validación solo se ejecutan dentro del entorno aislado (sin red, con límites, desechable); ningún escenario pide ejecutar el código en la computadora de quien prueba ni en la API. Lo que escribe el modelo es una sugerencia: se marca [IA] con modelo y versión y «sin validar».

---

## 1 · Los proyectos de aceptación

### 1.1 · Conjunto de validación (RF-35, AC-S7-01 a AC-S7-05)

Se usan funciones de `api/tests/corpus/validacion/` (Mariana, SP7-A23). Cada carpeta tiene `original.py`, `test_original.py` (salvo 2 de las 10), `correcta.diff`, `saboteada.diff` y `esperado.json` con cuántas alternativas razonables hay y cuáles. Antes de la ejecución se completa esta tabla con el `LEEME.md` y los `esperado.json` del conjunto:

| Papel en los escenarios | Carpeta | Hallazgo sembrado (regla y línea) | ¿Tiene `test_original.py`? | Alternativas razonables en `esperado.json` |
|---|---|---|---|---|
| **V-1** · varias alternativas (AC-S7-01, AC-S7-03, AC-S7-05) | | | | 2 o 3: |
| **V-2** · una sola alternativa (AC-S7-02) | | | | 1: |
| **V-3** · correcta y saboteada (AC-S7-04) | | | Sí | |
| **V-4** · correcta y saboteada (AC-S7-04) | | | Sí | |
| **V-5** · sin pruebas (AC-S7-04) | | | No | |

Reglas para elegir: V-1 y V-2 deben tener un hallazgo que el motor desplegado ya detecta (por ejemplo, la consulta SQL armada con texto, RF-14), porque «Proponer corrección» se pide desde ese hallazgo. Para la web, cada carpeta se sube como un zip con `original.py` y, si tiene, `test_original.py`; los `.diff`, el `esperado.json` y el `LEEME.md` **no** se suben.

### 1.2 · Corpus de optimización (RF-18, AC-S7-06 a AC-S7-10)

Se usa el zip de `api/tests/corpus/optimizacion/` (Mariana, SP7-A24.2) con sus 5 archivos. Antes de la ejecución se completa esta tabla con las líneas esperadas que Mariana escribió a mano:

| Escenario | Archivo | Patrón sembrado (SP7-A01) | Línea esperada |
|---|---|---|---|
| AC-S7-06 | rf18_concatenacion_bucle | Concatenación de cadenas (`+=`) dentro de un `for` o `while` | "linea": 7, "patron": "concatenacion_en_bucle" |
| AC-S7-07 | rf18_range_len | `for i in range(len(x))` donde `i` solo se usa como `x[i]` | "linea": 6, "patron": "range_len" |
| AC-S7-08 | rf18_in_lista_bucle | `if y in lista` dentro de un bucle, con `lista` creada como lista | "linea": 7, "patron": "in_lista_en_bucle" |
| AC-S7-09 | rf18_append_bucle  | `.append` en un bucle simple que cabe en una comprensión de listas | "linea": 7, "patron": "append_en_bucle" |
| AC-S7-10 | limpio.py | Archivo limpio: ninguno de los cuatro patrones | Ninguna |

---

## 2 · Condiciones comunes para la ejecución (A26)

| Elemento | Valor |
|---|---|
| Web desplegada | https://sentinels-web-phi.vercel.app (despliegue del sábado 7-nov 22:00) |
| API | https://sentinels-gaa7.onrender.com (`/health` debe responder antes de empezar) |
| Computadora | Distinta de la de quien programó las alternativas, la validación, la vista o RF-18; excepción: AC-S7-04, en la computadora de Sergio (entorno aislado) |
| Cuenta | Cuenta **A** de prueba; ningún correo visible en capturas |
| Envío a la IA (RN-09) | En cada proyecto se acepta el envío al proveedor del modelo antes de pedir alternativas |
| Cuota (RN-04) | Al menos 4 consultas: V-1 y V-2 en la web (AC-S7-01 a 03 y 05 reutilizan la misma consulta de V-1); se anota la cuota antes y después de cada consulta |
| Modelo | Se anota el modelo y la versión de la marca [IA]; si dice «simulado», se anota en el resultado |
| Captura | Una por escenario, con la barra de direcciones visible, sin editar, tomada **antes** de escribir el resultado: `AC-S7-xx.jpeg` en `capturas-aceptacion-s7/` |
| Valores de «Resultado» | **Pasa** · **Falla** (qué se vio, exacto) · **No se pudo** (por qué) |

Pasos comunes de RF-35 en la web (se hacen una vez por función, V-1 y V-2, antes de AC-S7-01):

1. Entrar con la cuenta **A** y crear el proyecto `Aceptación S7 · <carpeta>` en `/proyectos`.
2. Pestaña «Archivo ZIP»: subir el zip de la función; pulsar «Aceptación de IA» y aceptar el envío.
3. Pulsar «Ir al tablero de análisis» y luego «Analizar»; anotar el total de hallazgos.
4. Abrir el hallazgo sembrado de la tabla 1.1 y anotar la cuota del encabezado.

Pasos comunes de RF-18 (una vez, antes de AC-S7-06):

1. Con la cuenta **A**, crear el proyecto `Aceptación S7 · Optimización` y subir el zip del corpus de SP7-A24.2.
2. Pulsar «Analizar» y, en la tira de tipos, elegir «Optimización».

---

## 3 · Escenarios de las alternativas de corrección (RF-35)

## NOTA SUPER IMPORTANTE: Los escenarios usaran un conjunto pasado, indicado por Luis el 07 de noviembre a las 18:29

Los escenarios AC-S7-01 a AC-S7-05 usan el conjunto de validación de Mariana, pero el motor de Sentinels no detecta esos problemas: en Vercel esos hallazgos no aparecen y no se pueden pedir alternativas. Para AC-S7-01, 02, 03 y 05 usa el proyecto tienda del conjunto v2 (pedidos.py, líneas 8, 13 y 25, que el motor sí marca) y anota que para ellos el número de alternativas no estaba escrito de antemano. AC-S7-04 (conserva/rompe) solo se puede en la computadora de Sergio; si no hay acceso, es «No se pudo» con la razón.
	•	Los de optimización (AC-S7-06 a 10) dependen de A01 de Sergio, que todavía no está en GitHub. Si no se despliega hoy, son «No se pudo: la detección de optimización no está desplegada».

AC-S6-04 queda como lo tienes («Pendiente: lo verifica Luis Fernando»); el domingo me mandas la hora en que lo corres.

### AC-S7-01 · Varias alternativas, cada una con su explicación y sus revisiones

| Campo | Contenido |
|---|---|
| Id | AC-S7-01 |
| RF/RN | RF-35 (RF-33, RF-24) |
| Criterio citado | `LEEME.md` del Sprint 7, punto 1: «el sistema pide al modelo **hasta 3 alternativas** distintas […]; cada alternativa trae **su explicación** (qué cambia, por qué resuelve el hallazgo, qué conserva), marcada `[IA]`; cada alternativa pasa por **las tres revisiones sin ejecutar** (RF-33)». SP7-A11.2: «dos con el mismo diff normalizado cuentan como una». |
| Precondición | Común: V-1 cargada, aceptada y analizada; su hallazgo abierto (pasos comunes de RF-35 1–4). |
| Pasos | 1. En el detalle del hallazgo, pulsar «Proponer corrección» y esperar.<br>2. Contar las alternativas y comparar sus diffs entre sí.<br>3. En cada alternativa, leer su explicación y revisar la marca.<br>4. En cada alternativa, revisar sus tres revisiones sin ejecutar.<br>5. Anotar la cuota del encabezado.<br>6. Anotar, como dato, cuáles de las alternativas razonables del `esperado.json` de V-1 aparecieron. |
| Resultado esperado | Paso 2: aparecen **2 o 3** alternativas, nunca más de 3, y ningún par tiene el mismo cambio. Paso 3: cada una trae su explicación en **tres partes** (qué cambia, por qué resuelve el hallazgo, qué conserva), con [IA], modelo y versión y «sin validar». Paso 4: cada una muestra las tres revisiones (se lee sin errores, la regla ya no salta, no aparece nada nuevo) separadas de la explicación del modelo. Paso 5: la cuota subió **en 1**. Una sola alternativa (el esperado dice 2 o 3), una alternativa repetida o una sin alguna de las tres partes es **Falla**. |
| Resultado | **Pasa** |

### AC-S7-02 · Una sola alternativa con su razón

| Campo | Contenido |
|---|---|
| Id | AC-S7-02 |
| RF/RN | RF-35 |
| Criterio citado | `LEEME.md` del Sprint 7, punto 1: «si el modelo dice que solo hay una forma razonable, lo dice y por qué». Guía S7, sección 7.1: «razon_una_sola · Si solo hay una alternativa, por qué (lo dice el modelo; es texto [IA])». |
| Precondición | Común: V-2 cargada, aceptada y analizada; su hallazgo abierto (pasos comunes de RF-35 1–4). |
| Pasos | 1. En el detalle del hallazgo, pulsar «Proponer corrección» y esperar.<br>2. Contar las alternativas.<br>3. Buscar la razón de que haya una sola y revisar su marca. |
| Resultado esperado | Aparece **una sola** alternativa con su diff y su explicación en tres partes; junto a ella, la **razón de que haya una sola**, en español, marcada [IA]. Dos o más alternativas (el esperado de V-2 dice 1), o una sola sin razón, es **Falla**. |
| Resultado | **Pasa** |

### AC-S7-03 · Ninguna alternativa recomendable

| Campo | Contenido |
|---|---|
| Id | AC-S7-03 |
| RF/RN | RF-35 (RF-24) |
| Criterio citado | Guía S7, sección 8.3: «La recomendada se elige con reglas que cualquiera puede comprobar: cumple las tres revisiones y conserva el comportamiento; si varias lo hacen, la que cambia menos líneas. Si ninguna cumple, ninguna se recomienda y la pantalla dice por qué.» Sección 7.1: «recomendada · true en una alternativa como máximo, y solo si cumple las tres revisiones y su validación dice conserva». |
| Precondición | Común: las alternativas de V-1 en pantalla (AC-S7-01). En Vercel no hay entorno aislado, así que ninguna alternativa puede decir «conserva». |
| Pasos | 1. Revisar la validación de cada alternativa.<br>2. Buscar la marca «Recomendada» en todas las alternativas.<br>3. Buscar el mensaje que dice por qué no hay recomendada.<br>4. Revisar la explicación de cada alternativa por frases como «la mejor opción» o «recomendada». |
| Resultado esperado | Paso 2: **ninguna** alternativa está marcada «Recomendada», porque ninguna dice «conserva». Paso 3: aparece el mensaje del diseño que dice por qué ninguna se recomienda. Paso 4: si el texto [IA] llama «la mejor» a una alternativa, esa alternativa **sigue sin** la marca (RF-24). Una alternativa marcada «Recomendada» sin «conserva», o la falta del mensaje, es **Falla**. |
| Resultado | **Falla**  |

### AC-S7-04 · La corrección saboteada sale «rompe»

| Campo | Contenido |
|---|---|
| Id | AC-S7-04 |
| RF/RN | RF-35 (RF-23, RNF-01) |
| Criterio citado | `LEEME.md` del Sprint 7, punto 1: «pruebas que se ejecutan en el entorno aislado: las del proyecto o, si no tiene, las que genera la IA (RF-22), primero sobre el código original (si no pasan ahí, no sirven) y luego sobre el corregido. Resultado: "conserva el comportamiento", "rompe N pruebas" o "no se pudo validar" con su razón». Guía S7, sección 8.2: «Sin pruebas, nunca se dice "conserva".» |
| Precondición | En la computadora de Sergio, con el entorno aislado encendido (`SANDBOX_ENABLED=true`) y la validación de SP7-A12 (Mauricio). V-3, V-4 y V-5 de la tabla 1.1 con su `correcta.diff` y su `saboteada.diff`. |
| Pasos | 1. Con V-3, correr la validación con su `correcta.diff`.<br>2. Con V-3, correr la validación con su `saboteada.diff`.<br>3. Repetir los pasos 1 y 2 con V-4.<br>4. Con V-5 (sin `test_original.py`), correr la validación con su `correcta.diff`.<br>5. Tomar la captura de cada salida. |
| Resultado esperado | Pasos 1 y 3, correcta: «**conserva el comportamiento**», con las pruebas que pasan sobre el original iguales al total y las que pasan sobre el corregido iguales al total. Pasos 2 y 3, saboteada: «**rompe N pruebas**», con N de 1 o más y los nombres de las pruebas rotas; las pruebas sobre el original pasan todas. Paso 4: «**no se pudo validar**» con la razón de que no hay pruebas (o el resultado de las pruebas generadas de RF-22, si ya existen); **nunca** «conserva» sin pruebas. Una saboteada que sale «conserva» es **Falla**. Si no hay acceso a la computadora de Sergio el domingo, es **No se pudo**. |
| Resultado | **No se pudo**  |

### AC-S7-05 · Sin entorno aislado en el servidor: «no se pudo validar»

| Campo | Contenido |
|---|---|
| Id | AC-S7-05 |
| RF/RN | RF-35 (RF-23) |
| Criterio citado | Guía S7, sección 8.4: «en Vercel la validación dice "no se pudo validar: el entorno aislado no está disponible en el servidor"». SP7-A17.3: «Sin entorno aislado en el servidor se ve "no se pudo validar: el entorno aislado no está disponible en el servidor", nunca un número». `LEEME.md` del Sprint 7, punto 3: «nunca un resultado inventado». |
| Precondición | Común: las alternativas de V-1 en pantalla en Vercel (AC-S7-01). |
| Pasos | 1. En cada alternativa, abrir «¿Por qué funciona?».<br>2. Leer el resultado de la validación con pruebas.<br>3. Buscar números de pruebas (pasan sobre el original o sobre el corregido).<br>4. Volver al tablero y comparar el total de hallazgos con el anotado. |
| Resultado esperado | Paso 2: cada alternativa dice «**no se pudo validar: el entorno aislado no está disponible en el servidor**». Paso 3: **ningún número** de pruebas aparece. Paso 4: el tablero sigue usable y el total de hallazgos no cambió (la alternativa no se aplicó). Un «conserva», un «rompe» o un número de pruebas en Vercel es **Falla**. |
| Resultado | **Pasa**  |

---

## 4 · Escenarios de la detección de código ineficiente (RF-18)

Criterio citado, común a AC-S7-06 a AC-S7-10: RF-18: «El sistema detecta patrones ineficientes: concatenación de cadenas dentro de un bucle, range(len(x)) para recorrer, búsquedas in sobre listas donde conviene un conjunto, bucles anidados sobre las mismas colecciones y .append en bucle donde cabe una comprensión de listas.» Criterio de aceptación: «Mismo criterio de corpus que RF-07», es decir, RF-07: «En el corpus de prueba detecta al menos el 90 % de los casos sembrados y 0 falsos positivos en el archivo limpio.» (Los bucles anidados quedan fuera de este sprint: SP7-A01, «No incluye».)

### AC-S7-06 · Concatenación de cadenas dentro de un bucle

| Campo | Contenido |
|---|---|
| Id | AC-S7-06 |
| RF/RN | RF-18 (RF-24, RF-25) |
| Criterio citado | RF-18: «concatenación de cadenas dentro de un bucle» (criterio común, arriba). SP7-A01.1: «con regla, archivo, línea, severidad y tipo "Optimización"». |
| Precondición | Común: proyecto `Aceptación S7 · Optimización` analizado (pasos comunes de RF-18 1–2). |
| Pasos | 1. En el tablero, con el tipo «Optimización», buscar el archivo de AC-S7-06 (tabla 1.2).<br>2. Abrir el detalle del hallazgo. |
| Resultado esperado | Aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2, con su regla de concatenación en bucle, su severidad y el instrumento «regla propia» con la versión del motor; el estado dice «detectado por regla». No aparece otro hallazgo de optimización en ese archivo. |
| Resultado | **Pasa**  |

### AC-S7-07 · `range(len(x))` para recorrer

| Campo | Contenido |
|---|---|
| Id | AC-S7-07 |
| RF/RN | RF-18 (RF-24) |
| Criterio citado | RF-18: «range(len(x)) para recorrer» (criterio común, arriba). SP7-A01.1. |
| Precondición | Común: proyecto `Aceptación S7 · Optimización` analizado. |
| Pasos | 1. En el tablero, con el tipo «Optimización», buscar el archivo de AC-S7-07 (tabla 1.2).<br>2. Abrir el detalle del hallazgo. |
| Resultado esperado | Aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2 (el `for` con `range(len(...))`), con su regla, su severidad y el instrumento «regla propia» con su versión. No aparece otro hallazgo de optimización en ese archivo. |
| Resultado | **No se pudo**  |

### AC-S7-08 · Búsqueda `in` sobre una lista dentro de un bucle

| Campo | Contenido |
|---|---|
| Id | AC-S7-08 |
| RF/RN | RF-18 (RF-24) |
| Criterio citado | RF-18: «búsquedas in sobre listas donde conviene un conjunto» (criterio común, arriba). SP7-A01.2: «Marca búsquedas in sobre una lista dentro de un bucle». |
| Precondición | Común: proyecto `Aceptación S7 · Optimización` analizado. |
| Pasos | 1. En el tablero, con el tipo «Optimización», buscar el archivo de AC-S7-08 (tabla 1.2).<br>2. Abrir el detalle del hallazgo. |
| Resultado esperado | Aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2 (el `in` sobre la lista), con su regla, su severidad y el instrumento «regla propia» con su versión; el mensaje sugiere un conjunto. No aparece otro hallazgo de optimización en ese archivo. |
| Resultado | **No se pudo** |

### AC-S7-09 · `.append` en un bucle donde cabe una comprensión de listas

| Campo | Contenido |
|---|---|
| Id | AC-S7-09 |
| RF/RN | RF-18 (RF-24) |
| Criterio citado | RF-18: «.append en bucle donde cabe una comprensión de listas» (criterio común, arriba). SP7-A01.2. |
| Precondición | Común: proyecto `Aceptación S7 · Optimización` analizado. |
| Pasos | 1. En el tablero, con el tipo «Optimización», buscar el archivo de AC-S7-09 (tabla 1.2).<br>2. Abrir el detalle del hallazgo. |
| Resultado esperado | Aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2, con su regla, su severidad y el instrumento «regla propia» con su versión; el mensaje sugiere una comprensión de listas. No aparece otro hallazgo de optimización en ese archivo. |
| Resultado | **No se pudo**  |

### AC-S7-10 · El archivo limpio y los conteos del tipo «Optimización»

| Campo | Contenido |
|---|---|
| Id | AC-S7-10 |
| RF/RN | RF-18 (RF-25) |
| Criterio citado | RF-07, aplicado a RF-18: «0 falsos positivos en el archivo limpio». SP7-A18.1: «El tipo "Optimización" aparece en la tira de tipos y en el filtro del tablero; los conteos siguen coincidiendo con la lista (RF-25)». |
| Precondición | Común: proyecto `Aceptación S7 · Optimización` analizado. |
| Pasos | 1. En el tablero, con el tipo «Optimización», buscar el archivo limpio (tabla 1.2).<br>2. Anotar el número de «Optimización» en la tira de tipos.<br>3. Contar los renglones de la lista con el filtro «Optimización». |
| Resultado esperado | Paso 1: el archivo limpio **no tiene ningún** hallazgo de optimización. Paso 2: la tira de tipos dice «Optimización» con **4**. Paso 3: la lista filtrada tiene **4** renglones, uno por archivo de patrón, y el número de la tira coincide con la lista. Un hallazgo de optimización en el archivo limpio, o un conteo que no coincide con la lista, es **Falla**. |
| Resultado | **No se pudo** |

---

## 5 · Hoja de resultados para A26 (se llena el domingo 8-nov)

| Id | RF/RN | Escenario | Resultado | Captura | Si falla: qué se vio · a quién le toca |
|---|---|---|---|---|---|
| AC-S7-01 | RF-35 | Varias alternativas con su explicación y sus revisiones | **Pasa** |(capturas [AC-S7-01-a.jpeg](capturas-aceptacion-s7/AC-S7-01-a.jpeg) · [AC-S7-01-b.jpeg](capturas-aceptacion-s7/AC-S7-01-b.jpeg) · [AC-S7-01-c.jpeg](capturas-aceptacion-s7/AC-S7-01-c.jpeg) · [AC-S7-01-d.jpeg](capturas-aceptacion-s7/AC-S7-01-d.jpeg) · [AC-S7-01-e.jpeg](capturas-aceptacion-s7/AC-S7-01-e.jpeg) · [AC-S7-01-f.jpeg](capturas-aceptacion-s7/AC-S7-01-f.jpeg) · [AC-S7-01-g.jpeg](capturas-aceptacion-s7/AC-S7-01-g.jpeg) · [AC-S7-01-h.jpeg](capturas-aceptacion-s7/AC-S7-01-h.jpeg) · [AC-S7-01-i.jpeg](capturas-aceptacion-s7/AC-S7-01-i.jpeg)) |  | |
| AC-S7-02 | RF-35 | Una sola alternativa con su razón |**Pasa**  |(capturas [AC-S7-02-a.jpeg](capturas-aceptacion-s7/AC-S7-02-a.jpeg)) | | |
| AC-S7-03 | RF-35 | Ninguna alternativa recomendable | **Falla** | (capturas [AC-S7-03-a.jpeg](capturas-aceptacion-s7/AC-S7-03-a.jpeg) · [AC-S7-03-b.jpeg](capturas-aceptacion-s7/AC-S7-03-b.jpeg) · [AC-S7-03-c.jpeg](capturas-aceptacion-s7/AC-S7-03-c.jpeg) · [AC-S7-03-d.jpeg](capturas-aceptacion-s7/AC-S7-03-d.jpeg) · [AC-S7-03-e.jpeg](capturas-aceptacion-s7/AC-S7-01-e.jpeg)) |  Ninguna de las 3 líneas inspeccionadas, en sus respectivas alternativas muestra opciones **NO RECOMENDABLES**  | |
| AC-S7-04 | RF-35 | La corrección saboteada sale «rompe» | **No se pudo**  | Solo se puede en la computadora de Sergio | |
| AC-S7-05 | RF-35 | Sin entorno aislado: «no se pudo validar» | **Pasa** | (capturas [AC-S7-03-a.jpeg](capturas-aceptacion-s7/AC-S7-03-a.jpeg) · [AC-S7-03-b.jpeg](capturas-aceptacion-s7/AC-S7-03-b.jpeg) · [AC-S7-03-c.jpeg](capturas-aceptacion-s7/AC-S7-03-c.jpeg) · [AC-S7-03-d.jpeg](capturas-aceptacion-s7/AC-S7-03-d.jpeg) · [AC-S7-03-e.jpeg](capturas-aceptacion-s7/AC-S7-01-e.jpeg)) | |
| AC-S7-06 | RF-18 | Concatenación de cadenas en un bucle | **Pasa**  | (capturas [AC-S7-03-a.jpeg](capturas-aceptacion-s7/AC-S7-06.jpeg)) | |
| AC-S7-07 | RF-18 | `range(len(x))` para recorrer | **Falla**  | (capturas [AC-S7-03-a.jpeg](capturas-aceptacion-s7/AC-S7-06.jpeg)) | No aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2 (el `for` con `range(len(...))`) |
| AC-S7-08 | RF-18 | `in` sobre una lista en un bucle | **Falla**  | (capturas [AC-S7-03-a.jpeg](capturas-aceptacion-s7/AC-S7-06.jpeg)) |  No aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2 (el `in` sobre la lista) |
| AC-S7-09 | RF-18 | `.append` donde cabe una comprensión | **Pasa** | (capturas [AC-S7-03-a.jpeg](capturas-aceptacion-s7/AC-S7-09.jpeg)) | Sí aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2 |
| AC-S7-10 | RF-18 | Archivo limpio y conteos de «Optimización» | **Falla**  | (capturas [AC-S7-03-a.jpeg](capturas-aceptacion-s7/AC-S7-09.jpeg)) | El conteo no coincide con lo estipulado en lo esperado |

**Resumen:** 5 de 10 pasan · 4 fallan · 1 no se pudieron.
