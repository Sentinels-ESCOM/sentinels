# SP8-A04 · Pruebas de aceptación de la validación (correcta y saboteada), los tiempos antes y después, los estados de la aplicación, RF-33 y RF-17

- **Actividad:** SP8-A04 · Aceptación: correcta y saboteada, tiempos, estados, RF-33 y RF-17 (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 12 de noviembre de 2026 · entrega de los escenarios escritos: sábado 14-nov 20:00 · ejecución: domingo 15-nov 16:00
- **Archivo:** `docs/insumos/sprint-08/santiago-illoldi-aceptacion-s8.md`
- **Fuente de los criterios:** RF-17, RF-20, RF-22, RF-23 y RF-33: `Sentinels_Sprint-02_Documento-BORRADOR.pdf`, sección 4.1.1 (tablas de seguridad, optimización y capa de IA). Estados, códigos de error y tiempos: guía del Sprint 8 v1.1, secciones 1.1, 7, 7.1, 7.2, 8.2, 8.3 y 8.4, y sus actividades SP8-A07, A08, A09, A14, A15, A18 y A20. La fuente oficial es `docs/insumos/sprint-08/LEEME.md`: si algún texto de este archivo no coincide con él, manda el LEEME y se corrige aquí sin cambiar el resultado esperado.
- **Lo usa:** SP8-A21 (ejecución el domingo 15-nov en lo desplegado), María Fernanda (SP8-A24, métricas de funcionalidad) y la presentación del 11 de diciembre.

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A04.1 | Escenarios de RF-23 con el criterio citado: la corrección correcta sale «conserva» y la saboteada sale «rompe N» con sus nombres | ✓ | Sección 3, AC-S8-01 a AC-S8-03 |
| A04.2 | Escenarios de RF-20 (tiempos y «no medido») y de los estados de la profesora (API lenta, servicio de IA caído, servidor dormido) | ✓ | Sección 4, AC-S8-04 a AC-S8-08 |
| A04.3 | Un escenario propio para RF-33 (una corrección con sus tres revisiones) y para RF-17 (un `requirements.txt` con una versión vulnerable) | ✓ | Sección 5, AC-S8-09 y AC-S8-10 |
| A04.4 | Ejecutados el domingo 15-nov 16:00 sobre lo desplegado, desde una computadora que no es la del autor del código: pasa / falla / no se pudo, con captura tomada antes de escribir el resultado | pendiente | Sección 6 y `santiago-illoldi-ejecucion-s8.md` |

**No incluye:** corregir lo que falla; los escenarios del Sprint 3 y la repetición de AC-S7-07, AC-S7-08, AC-S7-10 y AC-S6-04 (SP8-A21, van en `santiago-illoldi-ejecucion-s8.md`); el escenario de RF-21 con contexto (Mariana, SP8-A23); la encuesta de usabilidad (Sprint 11).

**Alcance de los criterios.** RF-17, RF-20, RF-23 y RF-33 tienen su criterio de aceptación en el documento del Sprint 2; se citan tal cual. Los estados que pidió la profesora (guía del Sprint 8, sección 1.1) no tienen un RF propio: su criterio sale de la sección 8.3 de la guía y de las subactividades A08.2, A18.1, A18.2 y A20.1, y los textos exactos que ve el usuario los fija el diseño de Luis Fernando en `design/pantallas/sp08/` (A10.1). Si el diseño dice otra redacción, se usa la del diseño. Los resultados esperados se escribieron **antes** de correr nada (regla 13 de la guía).

**Dónde se corre cada escenario.** Todo en Vercel, con estas excepciones:

- AC-S8-01 a AC-S8-04 necesitan el entorno aislado. Mientras el servidor de SP8-A09 no esté aprobado y desplegado (el voto cierra el jueves 12-nov 20:00), se corren **en la computadora de Sergio** con `SANDBOX_ENABLED=true` y el script de validación local de SP8-A09.1; Francisco dirige los pasos y toma las capturas. Si el servidor se aprueba y está encendido, se corren en Vercel; en cualquiera de los dos casos se anota dónde corrió.
- AC-S8-07 necesita que Luis Fernando simule el servicio de IA caído en lo desplegado. Si no puede, es «No se pudo» con esa razón (guía del Sprint 8, SP8-A04, paso 2).
- AC-S8-08 necesita 15 minutos sin ninguna petición a la API (el servidor de Render se duerme tras 15 minutos sin uso).

**Seguridad de la prueba.** Una alternativa se muestra, nunca se aplica al proyecto del usuario. El código analizado y las pruebas solo se ejecutan dentro del entorno aislado; ningún escenario pide correr nada en la computadora de quien prueba ni en la API. Lo que escribe el modelo es una sugerencia: se marca [IA] con modelo y versión. Ninguna captura muestra correos, llaves ni tokens.

---

## 1 · Los proyectos de aceptación

### 1.1 · Conjunto de validación (RF-23, AC-S8-01 a AC-S8-03)

Se usan las mismas carpetas de `api/tests/corpus/validacion/` (Mariana, SP7-A23) que en AC-S7-04. Cada carpeta tiene `original.py`, `test_original.py` (salvo 2 de las 10), `correcta.diff`, `saboteada.diff` y `esperado.json`. Antes de la ejecución se completa esta tabla con el `LEEME.md` del conjunto y los `esperado.json`:

| Papel en los escenarios | Carpeta | Función y hallazgo sembrado | ¿Tiene `test_original.py`? | Pruebas en `test_original.py` (total) |
|---|---|---|---|---|
| **V-3** · correcta y saboteada (AC-S8-01, AC-S8-02) | | | Sí | |
| **V-4** · correcta y saboteada (AC-S8-01, AC-S8-02) | | | Sí | |
| **V-5** · sin pruebas (AC-S8-03) | | | No | 0 |

### 1.2 · Corpus de tiempos (RF-20, AC-S8-04 y AC-S8-05)

Se usan las funciones de `api/tests/corpus/tiempos/` (Mariana, SP8-A22): una función lenta con su versión optimizada a mano, una entrada fija y un `LEEME.md` con lo que Mariana espera **escrito antes de que Sergio midiera**. Antes de la ejecución se completa esta tabla con ese `LEEME.md`:

| Papel | Carpeta o archivo | Patrón (RF-18) | Línea del hallazgo | Entrada fija (tamaño) | Esperado de Mariana: cuál es más rápida y más o menos cuánto |
|---|---|---|---|---|---|
| **T-1** · medido (AC-S8-04) y «no medido» en Vercel (AC-S8-05) | | | | | |
| **T-2** · medido (AC-S8-04) | | | | | |

Reglas para elegir: T-1 y T-2 deben ser de patrones que el motor desplegado ya detecta (concatenación en bucle, `range(len(x))`, `in` sobre lista o `.append` en bucle); los bucles anidados no los detecta el motor, así que no sirven para pedir alternativas desde un hallazgo. Para la web, cada carpeta se sube como un zip con la función lenta; la versión optimizada, la entrada fija y el `LEEME.md` **no** se suben.

### 1.3 · Proyecto para RF-33 (AC-S8-09)

Un hallazgo de buenas prácticas o de seguridad que se corrija dentro de **una sola función** y que el motor desplegado ya detecte (por ejemplo, una consulta SQL por f-string, `eval` sobre `input()` o un nombre fuera de PEP 8, que son los ejemplos del propio RF-33). Se puede usar el proyecto `tienda` del conjunto v2 (`pedidos.py`) con el hallazgo que ya se usó en SP7-A26. Antes de la ejecución se completa:

| Papel | Proyecto y archivo | Hallazgo (regla, línea) | Eje | Función afectada |
|---|---|---|---|---|
| **P-1** (AC-S8-09) | | | | |

### 1.4 · Dependencias (RF-17, AC-S8-10)

Dos zips con un `.py` mínimo (por ejemplo `app.py` con `import yaml`, porque solo se procesan archivos `.py`) y un `requirements.txt`:

| Papel | Contenido de `requirements.txt` | Resultado esperado | Identificador esperado |
|---|---|---|---|
| **R-1** · versión vulnerable | Una dependencia fijada a una versión con aviso conocido (por ejemplo `PyYAML==5.3`, que tiene el CVE-2020-14343) | Un hallazgo de dependencia vulnerable | Se escribe **antes de correr**, comprobado en osv.dev o en la base de avisos de GitHub: `________` |
| **R-2** · control | La misma dependencia en una versión corregida (por ejemplo `PyYAML==6.0.x`, comprobada en osv.dev el día de la ejecución) | Ningún hallazgo de dependencias | Ninguno |

---

## 2 · Condiciones comunes para la ejecución (A04.4)

| Elemento | Valor |
|---|---|
| Web desplegada | https://sentinels-web-phi.vercel.app (despliegue del sábado 14-nov 22:00, Luis Fernando) |
| API | https://sentinels-gaa7.onrender.com (`/health` se comprueba **después** de AC-S8-08, porque despierta el servidor) |
| Computadora | Distinta de la de quien programó los estados, las vistas, los tiempos o la validación; excepción: AC-S8-01 a AC-S8-04 en la computadora de Sergio si el entorno aislado no está en el servidor |
| Cuenta | Cuenta **A** de prueba; ningún correo visible en capturas |
| Envío a la IA (RN-09) | En cada proyecto se acepta el envío al proveedor del modelo antes de pedir alternativas |
| Cuota (RN-04) | Tope de 20 consultas al día. AC-S8-05, 06 y 09 gastan 1 cada una, y AC-S8-04 gasta 1 por función medida. Antes de empezar debe haber al menos 6 en la cuenta A; se anota la cuota antes y después de cada consulta |
| Modelo | Se anota el modelo y la versión de la marca [IA]; si dice «simulado», se anota en el resultado |
| Versiones | Se anota la versión de la web y del motor que muestra el pie de la página (SP8-A31.3) |
| Captura | Una por escenario (o varias, con sufijo `-a`, `-b`…), con la barra de direcciones visible, sin editar, tomada **antes** de escribir el resultado: `AC-S8-xx.jpeg` en `capturas-aceptacion-s8/` |
| Simular espera | Chrome → herramientas de desarrollo (F12) → pestaña «Network» → «Throttling». «Slow 3G» para AC-S8-06; un perfil propio con latencia de 6 000 ms o más para las páginas simuladas de AC-S8-08 |
| Valores de «Resultado» | **Pasa** · **Falla** (qué se vio, exacto) · **No se pudo** (por qué) |

Pasos comunes de los proyectos en la web (se hacen una vez por proyecto, antes de su escenario):

1. Entrar con la cuenta **A** y crear el proyecto `Aceptación S8 · <nombre>` en `/proyectos`.
2. Pestaña «Archivo ZIP»: subir el zip del proyecto; pulsar «Aceptación de IA» y aceptar el envío.
3. Pulsar «Ir al tablero de análisis» y luego «Analizar código»; anotar el total de hallazgos.
4. Abrir el hallazgo de la tabla correspondiente y anotar la cuota del encabezado.

---

## 3 · Escenarios de la validación de recomendaciones (RF-23)

Criterio citado, común a AC-S8-01 a AC-S8-03. RF-23: «El sistema valida cada recomendación del modelo (RF-19, RF-33): aplica el diff en el entorno aislado, corre las pruebas del proyecto o las generadas (RF-22) y reporta "conserva el comportamiento", "rompe N pruebas" o "no se pudo validar" (sin pruebas o sin entorno aislado disponible).» Criterio de aceptación: «al menos 4 de 5 recomendaciones correctas con pruebas se marcan "conserva"; las 5 recomendaciones saboteadas cuyas pruebas detectan el sabotaje (comprobado a mano) se marcan "rompe"; una recomendación sin pruebas nunca se marca "conserva".» Estos tres escenarios comprueban el comportamiento sobre las carpetas V-3, V-4 y V-5; el porcentaje sobre las 10 funciones lo mide Luis Fernando en SP8-A06.

### AC-S8-01 · La corrección correcta sale «conserva el comportamiento»

| Campo | Contenido |
|---|---|
| Id | AC-S8-01 |
| RF/RN | RF-23 (RNF-01) |
| Criterio citado | RF-23, criterio de aceptación: «al menos 4 de 5 recomendaciones correctas con pruebas se marcan "conserva"». SP8-A09.1: el script corre con Docker la validación de las alternativas. Guía del Sprint 8, sección 8.1: «la corrección correcta sale "conserva"». |
| Precondición | En la computadora de Sergio, con el entorno aislado encendido (`SANDBOX_ENABLED=true`) y el script de validación local de SP8-A09.1. V-3 y V-4 de la tabla 1.1 con su `test_original.py` y su `correcta.diff`. |
| Pasos | 1. Con V-3, correr la validación con su `correcta.diff` (el comando exacto está en `vera-servidor-s8.md`).<br>2. Anotar las pruebas que pasan sobre el original y sobre el corregido.<br>3. Repetir los pasos 1 y 2 con V-4.<br>4. Tomar la captura de cada salida. |
| Resultado esperado | En V-3 y en V-4: «**conserva el comportamiento**», con las pruebas que pasan sobre el original iguales al total y las que pasan sobre el corregido iguales al total. Cualquier otro resultado en V-3 o V-4 (por ejemplo «rompe N pruebas» o «no se pudo validar» con el entorno encendido) es **Falla**. Si el contenedor no arrancó, no es «conserva»: es **No se pudo** con la razón. |
| Resultado | __ |

### AC-S8-02 · La corrección saboteada sale «rompe N pruebas» con sus nombres

| Campo | Contenido |
|---|---|
| Id | AC-S8-02 |
| RF/RN | RF-23 (RNF-01) |
| Criterio citado | RF-23, criterio de aceptación: «las 5 recomendaciones saboteadas cuyas pruebas detectan el sabotaje (comprobado a mano) se marcan "rompe"». Guía del Sprint 8, sección 8.1: «la saboteada sale "rompe"». Esta es la misma comprobación de AC-S7-04, que no se pudo correr el 8-nov. |
| Precondición | La de AC-S8-01. V-3 y V-4 con su `saboteada.diff`. Se comprobó a mano, antes de correr, qué pruebas de `test_original.py` deben fallar con cada saboteada: V-3 `____`, V-4 `____`. |
| Pasos | 1. Con V-3, correr la validación con su `saboteada.diff`.<br>2. Anotar el resultado, el número N y los nombres de las pruebas rotas.<br>3. Repetir los pasos 1 y 2 con V-4.<br>4. Comprobar que, en las dos, todas las pruebas pasan sobre el código original.<br>5. Tomar la captura de cada salida. |
| Resultado esperado | En V-3 y en V-4: «**rompe N pruebas**», con N de 1 o más y los **nombres** de las pruebas rotas, que coinciden con las que se escribieron antes de correr. Sobre el original pasan todas. Una saboteada que sale «conserva» es **Falla**. Si el contenedor no arrancó, no cuenta como detectada: es **No se pudo**. Si no hay acceso a la computadora de Sergio el domingo (y el servidor no está desplegado), es **No se pudo**. |
| Resultado | __ |

### AC-S8-03 · Sin pruebas, nunca «conserva»

| Campo | Contenido |
|---|---|
| Id | AC-S8-03 |
| RF/RN | RF-23 (RF-22) |
| Criterio citado | RF-23, criterio de aceptación: «una recomendación sin pruebas nunca se marca "conserva"». Guía del Sprint 7, sección 8.2: «Sin pruebas, nunca se dice "conserva"». |
| Precondición | La de AC-S8-01. V-5 de la tabla 1.1, sin `test_original.py`, con su `correcta.diff`. |
| Pasos | 1. Con V-5, correr la validación con su `correcta.diff`.<br>2. Leer el resultado y la razón.<br>3. Si el sistema generó pruebas con la IA (RF-22), anotar cuántas y si pasaron sobre el original. |
| Resultado esperado | «**no se pudo validar**» con la razón de que no hay pruebas. Si el sistema generó pruebas (RF-22) y pasaron sobre el original, el resultado puede ser «conserva» o «rompe N pruebas», pero entonces dice que las pruebas son generadas, marcadas [IA]. Un «conserva» sin ninguna prueba ejecutada es **Falla**. |
| Resultado | __ |

---

## 4 · Escenarios de los tiempos antes y después (RF-20) y de los estados de la aplicación

### AC-S8-04 · Tiempos antes y después medidos en el entorno aislado

| Campo | Contenido |
|---|---|
| Id | AC-S8-04 |
| RF/RN | RF-20 (RNF-01, RF-18) |
| Criterio citado | RF-20: «El sistema mide la mejora cuando es medible: ejecuta la versión original y la propuesta en el entorno aislado con la misma entrada y reporta los tiempos.» Criterio de aceptación: «Para el caso del corpus reporta tiempos antes y después». Guía del Sprint 8, secciones 7.1 y 8.2: la mediana de al menos 5 corridas de cada versión con la misma entrada fija, la mejora en % y las corridas, con la computadora donde se midió. |
| Precondición | Entorno aislado encendido (computadora de Sergio, o Vercel si SP8-A09 se aprobó y está encendido). T-1 y T-2 de la tabla 1.2, con el esperado de Mariana ya escrito. |
| Pasos | 1. Cargar T-1 y analizar (pasos comunes); abrir su hallazgo de optimización.<br>2. Pulsar «Proponer alternativas» y esperar; anotar la cuota.<br>3. En la alternativa, abrir «¿Por qué funciona?» y ver la vista de tiempos.<br>4. Anotar el tiempo original, el optimizado, la mejora en %, el número de corridas y dónde se midió.<br>5. Repetir los pasos 1 a 4 con T-2.<br>6. Tomar la captura (si los tiempos solo se miden en la computadora de Sergio, la captura es de ahí). |
| Resultado esperado | En T-1 y en T-2 el estado es «medido» y se ven **cuatro cosas**: el tiempo original, el tiempo optimizado, la mejora en % y **al menos 5 corridas**, con la computadora donde se midió. La optimizada es más rápida, como escribió Mariana antes de que se midiera, y la mejora es coherente con los dos tiempos mostrados. El tiempo del original queda entre 50 ms y 2 s (diseño del corpus, SP8-A22.2). Un tiempo sin número de corridas, un «0 ms», un «—%» o una mejora que no corresponde a los dos tiempos es **Falla**. Si el entorno aislado no corrió, no es Falla ni Pasa: ver AC-S8-05. |
| Resultado | __ |

### AC-S8-05 · Sin entorno aislado: «no medido» con su razón y ningún número

| Campo | Contenido |
|---|---|
| Id | AC-S8-05 |
| RF/RN | RF-20 (RF-23) |
| Criterio citado | RF-20, criterio de aceptación: «si no puede ejecutar, lo indica ("no medido") y nunca muestra un número inventado». Guía del Sprint 8, sección 7.1: «Si es no medido, la razón va en motivo y no hay ningún número» y sección 8.2: «Nunca un número estimado». SP8-A15.2: «Con "no medido" se ve su razón y ningún número». |
| Precondición | En Vercel, con el entorno aislado **no** disponible en el servidor. Si SP8-A09 se aprobó y el servicio está encendido, se le pide a Sergio apagarlo para este escenario; si no se puede, es **No se pudo**. T-1 cargado y con sus alternativas en pantalla (se reutiliza la consulta de AC-S8-04 si se hizo en Vercel, o se pide una). |
| Pasos | 1. En la alternativa de T-1, abrir «¿Por qué funciona?».<br>2. Buscar la vista de tiempos y leer su estado y su razón.<br>3. Buscar cualquier número de tiempo, mejora o corridas.<br>4. Leer la validación con pruebas de la misma alternativa. |
| Resultado esperado | La vista dice «**no medido**» con su razón (el entorno aislado no está disponible). **Ningún** número: ni «0 ms», ni «—%», ni mejora, ni corridas. La validación de la alternativa dice «no se pudo validar: el entorno aislado no está disponible», nunca «conserva» ni «rompe». El resto de la alternativa (diff y explicación) sigue visible. Cualquier número de tiempo en Vercel sin entorno aislado es **Falla**. |
| Resultado | __ |

### AC-S8-06 · API lenta: el usuario ve qué está pasando

| Campo | Contenido |
|---|---|
| Id | AC-S8-06 |
| RF/RN | Estados de la profesora (guía del Sprint 8, sección 1.1) · SP8-A08, A18, A19 |
| Criterio citado | La profesora, el 4-nov: «cosas tan sencillas como una etiqueta o […] el cargando, procesando o espera un momento». Guía del Sprint 8, sección 8.3: «Procesando, con su etapa: "subiendo", "revisando el archivo", "analizando N archivos", "listo"» y «Consultando a la IA: […] El botón queda deshabilitado: un doble clic no gasta dos consultas». SP8-A18.1: no se inventa un porcentaje. SP8-A19.1: los botones dicen «Analizar código», «Explicar con IA», «Proponer alternativas» y «Generar resumen». |
| Precondición | Cuenta **A**; zip pequeño con un hallazgo que el motor detecte (puede ser el de P-1). Herramientas de desarrollo con «Slow 3G». Cuota anotada. |
| Pasos | 1. Con «Slow 3G», crear el proyecto `Aceptación S8 · estados` y subir el zip; capturar cada etapa que aparezca.<br>2. Leer el texto del botón que inicia el análisis y pulsarlo; capturar la etapa mientras analiza.<br>3. Abrir un hallazgo; leer el texto de los botones de IA.<br>4. Pulsar «Proponer alternativas» y hacer **doble clic rápido**; capturar mientras espera.<br>5. Anotar la cuota antes y después. |
| Resultado esperado | Paso 1 y 2: se ve en qué etapa va, en orden (subiendo, revisando el archivo, analizando N archivos, listo), con texto y **sin un porcentaje de avance**; el botón que inicia el análisis dice «**Analizar código**». Paso 3: los botones de IA dicen «Explicar con IA», «Proponer alternativas» y «Generar resumen». Paso 4: mientras responde el modelo se lee «consultando a la IA» (texto, no solo un círculo girando) y el botón queda **deshabilitado**. Paso 5: la cuota subió **en 1**, no en 2. Una pantalla en blanco, un círculo sin texto, un porcentaje inventado o una cuota que sube en 2 es **Falla**. |
| Resultado | __ |

### AC-S8-07 · Servicio de IA caído: «no se conectó» y «Reintentar»

| Campo | Contenido |
|---|---|
| Id | AC-S8-07 |
| RF/RN | Estados de la profesora (guía del Sprint 8, sección 1.1) · RNF-12 · SP8-A14, A08.1, A18.2 |
| Criterio citado | La profesora, ante un error del proveedor: «se está intentando conectar […] no se conectó». Guía del Sprint 8, sección 7.2: `ia_no_responde` (503) → «No se conectó con el servicio de IA» y «Reintentar»; sección 8.3: «Reintentar lo decide el usuario: cada intento es una consulta». RNF-12: si el proveedor no responde, el sistema sigue disponible. SP8-A14.2: el texto crudo del proveedor nunca llega al usuario. |
| Precondición | Luis Fernando simula el servicio de IA caído en lo desplegado a una hora pactada con Francisco antes del domingo. Un hallazgo abierto en la cuenta **A**. Si no se puede simular, es **No se pudo** con esa razón. |
| Pasos | 1. Anotar la cuota. Pulsar «Proponer alternativas».<br>2. Capturar lo que se ve mientras espera y cuando termina.<br>3. En la pestaña «Network», contar las peticiones que salen sin pulsar nada más.<br>4. Pulsar «Reintentar» **una vez** y repetir el paso 2.<br>5. Probar la página: volver al tablero y abrir otro hallazgo.<br>6. Anotar la cuota después de cada intento. |
| Resultado esperado | Mientras espera se lee «consultando a la IA» (o «intentando conectar»); al fallar, «**No se conectó con el servicio de IA**» y el botón «**Reintentar**». No aparece texto crudo del proveedor (ni un JSON, ni un código técnico). No reintenta solo: una petición por cada clic. El resto de la aplicación sigue usable. La cuota no baja por una consulta que falló (guía del Sprint 8, v1.1). Un error sin mensaje, un mensaje crudo, un reintento automático o una pantalla en blanco es **Falla**. |
| Resultado | __ |

### AC-S8-08 · Servidor dormido: «el servidor está despertando» en todas las páginas

| Campo | Contenido |
|---|---|
| Id | AC-S8-08 |
| RF/RN | Estados de la profesora (guía del Sprint 8, sección 1.1) · RNF-12 · SP8-A20 |
| Criterio citado | Guía del Sprint 8, sección 8.3: «Servidor despertando: cuando la API tarda más de 5 s (el servidor gratuito se duerme tras 15 minutos sin uso)». Sección 7.2: sin red → «El servidor está despertando…» y, si no responde en 90 s, «Reintentar». SP8-A20.1: «el inicio, la lista de proyectos, el proyecto y el detalle del hallazgo» muestran el aviso. Regla 6: nunca datos de ejemplo ni una pantalla en blanco. |
| Precondición | **15 minutos sin ninguna petición** a la API (sin abrir la web, sin `/health`, sin otros escenarios que usen Render); se anota la hora de la última petición y la hora de la prueba. Es el primer escenario que usa Render. |
| Pasos | 1. Pasados los 15 minutos, abrir **directamente** la dirección de un proyecto (no el inicio); capturar a los 5 s o más con la hora visible.<br>2. Anotar cuántos segundos tarda en responder; si pasan 90 s, capturar el mensaje.<br>3. Con el servidor ya despierto, repetir el paso 1 para el inicio, la lista de proyectos y el detalle del hallazgo con el perfil de «Throttling» de 6 000 ms o más de latencia (**simulación**; se anota como tal).<br>4. Quitar el perfil de «Throttling» y comprobar que la página carga normal. |
| Resultado esperado | En las cuatro páginas, a los 5 s o más, se lee que el servidor está despertando, con el texto del diseño; no hay pantalla en blanco ni datos de ejemplo. Si la API no responde en 90 s, aparece el error con «Reintentar». Cuando responde, la página muestra su contenido real. Que el aviso salga solo en el inicio (como en el Sprint 7) o que una página quede en blanco es **Falla**. Si el servidor responde antes de 90 s, esa parte se anota «no aplica» y no cambia el resultado. |
| Resultado | __ |

---

## 5 · Escenarios de RF-33 y RF-17 (los RF sin escenario propio)

### AC-S8-09 · Una corrección de buenas prácticas o de seguridad con sus tres revisiones

| Campo | Contenido |
|---|---|
| Id | AC-S8-09 |
| RF/RN | RF-33 (RF-19, RF-24, RN-03) |
| Criterio citado | RF-33: «Para los hallazgos de buenas prácticas y de seguridad que se corrigen dentro de una sola función […] el sistema pide al modelo una propuesta de corrección como diff, con su justificación.» Criterio de aceptación: «Mismo criterio que RF-19»: el diff se aplica sin conflictos, produce Python válido y solo cambia la función del hallazgo (los que no, no se muestran); al volver a analizar el código cambiado, la regla ya no lo reporta y no aparece ningún hallazgo nuevo. Esas son las tres revisiones sin ejecutar de SP7-A11.2. RN-03: ninguna recomendación se aplica automáticamente. |
| Precondición | P-1 de la tabla 1.3 cargado, aceptado y analizado en Vercel; su hallazgo abierto (pasos comunes 1–4). |
| Pasos | 1. En el detalle del hallazgo, pulsar «Proponer alternativas» y esperar; anotar la cuota.<br>2. Leer el diff de la alternativa y comprobar qué líneas toca.<br>3. Leer la justificación y revisar su marca.<br>4. Leer las tres revisiones de la alternativa (se lee sin errores, la regla ya no salta, no aparece nada nuevo).<br>5. Volver al tablero y comparar el total de hallazgos con el anotado. |
| Resultado esperado | Aparece al menos una alternativa (hasta 3) con su diff y su justificación en español, marcadas [IA] con modelo y versión y «sin validar» (o «no se pudo validar: el entorno aislado no está disponible»). El diff solo toca líneas de la **función afectada** de la tabla 1.3. Se ven **las tres revisiones**, separadas de la explicación del modelo. La cuota subió en 1. El tablero conserva el mismo total de hallazgos: la alternativa no se aplicó. Un diff que cambia otra función, una alternativa sin alguna de las tres revisiones o un tablero que cambió es **Falla**. |
| Resultado | __ |

### AC-S8-10 · Dependencia con una versión vulnerable (RF-17)

| Campo | Contenido |
|---|---|
| Id | AC-S8-10 |
| RF/RN | RF-17 (RF-24, RN-06) |
| Criterio citado | RF-17: «El sistema detecta dependencias con vulnerabilidades conocidas a partir de requirements.txt.» Criterio de aceptación: «Con un requirements.txt que fija una versión vulnerable conocida, aparece el hallazgo con su identificador (CVE o GHSA).» Se agrega el control: sin versión vulnerable, ningún hallazgo (0 falsos positivos, como RF-07). |
| Precondición | R-1 y R-2 de la tabla 1.4, con el identificador esperado de R-1 escrito y comprobado antes de correr. Prioridad **baja** de RF-17: si no está desplegada (SP5-A03 decía «si cabe en el sprint»), los dos pasos son **No se pudo: la detección de dependencias no está desplegada**. |
| Pasos | 1. Crear `Aceptación S8 · dependencias R-1`, subir su zip, aceptar el envío y pulsar «Analizar código».<br>2. Buscar un hallazgo del eje de seguridad sobre `requirements.txt` y abrir su detalle.<br>3. Anotar el identificador, la línea, la severidad y el instrumento.<br>4. Crear `Aceptación S8 · dependencias R-2`, subir su zip y analizar.<br>5. Buscar hallazgos de dependencias. |
| Resultado esperado | R-1: aparece **un** hallazgo de dependencia vulnerable en `requirements.txt`, en la línea de la dependencia, con su **identificador (CVE o GHSA) igual al escrito antes de correr**, su severidad y su instrumento con versión; el estado dice «detectado por regla». R-2: **ningún** hallazgo de dependencias. Un hallazgo sin identificador, con uno distinto del esperado o un hallazgo en R-2 es **Falla**. |
| Resultado | __ |

---

## 6 · Hoja de resultados para A04.4 (se llena el domingo 15-nov)

| Id | RF/RN | Escenario | Resultado | Captura | Si falla: qué se vio · a quién le toca |
|---|---|---|---|---|---|
| AC-S8-01 | RF-23 | La corrección correcta sale «conserva» | | | |
| AC-S8-02 | RF-23 | La saboteada sale «rompe N» con sus nombres | | | |
| AC-S8-03 | RF-23 | Sin pruebas, nunca «conserva» | | | |
| AC-S8-04 | RF-20 | Tiempos antes y después medidos | | | |
| AC-S8-05 | RF-20 | «No medido» con su razón y ningún número | | | |
| AC-S8-06 | Estados | API lenta: etapas y «consultando a la IA» | | | |
| AC-S8-07 | Estados | Servicio de IA caído: «no se conectó» y «Reintentar» | | | |
| AC-S8-08 | Estados | Servidor despertando en todas las páginas | | | |
| AC-S8-09 | RF-33 | Una corrección con sus tres revisiones | | | |
| AC-S8-10 | RF-17 | Dependencia con versión vulnerable | | | |

**Resumen:** __ de 10 pasan · __ fallan · __ no se pudieron.
