# SP9-A32 · Plan de pruebas de funcionalidad por caso de uso

- **Actividad:** SP9-A32 · Plan de pruebas de funcionalidad por caso de uso (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 19 de noviembre de 2026 · entrega: sábado 21-nov 20:00
- **Archivo:** `docs/insumos/sprint-09/santiago-illoldi-plan-funcionalidad-s9.md`
- **Fuente:** guía del Sprint 9 (sección 1.6 y SP9-A32); fichas de los casos de uso del documento del Sprint 8 (`ortiz-casos-uso-s8.md`, SP8-A28, A28.1 y A28.2), de donde salen las trayectorias y los mensajes exactos; requerimientos y reglas de negocio del documento del Sprint 2.
- **Lo usa:** los 11 integrantes en el Sprint 10 (24-nov al 1-dic).

## Estado de las subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A32.1 | Tabla de los casos de uso del documento del Sprint 8 (id y nombre; cuántos son), cada uno comparado con lo desplegado: coincide / cambió / ya no existe | **Tabla hecha; falta la columna «Contra lo desplegado»** (la llena Francisco con Vercel abierto) | Sección 1 |
| A32.2 | Por caso de uso, las trayectorias (principal, alternativas y excepciones de su ficha), cada una con datos y resultado esperado, incluido el criterio para «la recomendación de la IA es correcta» | ✓ | Sección 2 |
| A32.3 | Cómo se califica, escrito antes de probar, y la plantilla de resultados | ✓ | Sección 3 |
| A32.4 | Calendario del Sprint 10: quién prueba qué y cuándo, entre los 11 | ✓ (propuesta; Luis la confirma) | Sección 4 |


**No incluye:** ejecutar las pruebas (Sprint 10); corregir las fichas (se listan en A32.1 y las corrige Luis en el documento); pruebas de usabilidad (SP9-A33, Mariana); pruebas de estrés o de carga.

---

## 1 · Casos de uso y estado contra lo desplegado (A32.1)

Total en el documento del Sprint 8: **16 casos de uso**: CU-01 a CU-10 y CU-12 a CU-17. **CU-11 no aparece** en el documento; hay que preguntarle a Luis si se descartó o falta (se conserva el identificador, como dice A28).

| Id | Caso de uso | Autor de la ficha | Versión | Revisión en el Sprint 8 (A28.1, Hannia) | Contra lo desplegado (coincide / cambió / ya no existe) |
|---|---|---|---|---|---|
| CU-01 | Registrarse, iniciar sesión y recuperar contraseña | Jorge | v2 | Sin cambios | ______ |
| CU-02 | Gestionar proyectos (crear, borrar) | Diego | v2 | Sin cambios | ______ |
| CU-03 | Cargar código (zip, GitHub, pegado) | Juan José | v2 | Se mantiene; **al conectar GitHub usa la cuenta abierta en el navegador y no se puede elegir otra** | ______ |
| CU-04 | Adjuntar contexto en lenguaje natural | Jessica | v2 | Sin cambios | ______ |
| CU-05 | Lanzar un análisis | Francisco | v2 | Espera «Comprobando el proyecto» y error de conexión; **sin archivos .py solo muestra «Este proyecto no tiene archivos Python que analizar.» y no ofrece subir código** | ______ |
| CU-06 | Consultar el tablero y el detalle de un hallazgo | Hannia | v2 | **No se alcanzó a ver el indicador de espera ni el error con «reintentar»** | ______ |
| CU-07 | Exportar el reporte | — | original | Fuera del alcance de S8 (Sprint 9) | ______ |
| CU-08 | Comparar dos análisis | — | original | Fuera del alcance de S8 (Sprint 9) | ______ |
| CU-09 | Administrar cuotas, reglas y proveedor del modelo | Luis | v2 | Fuera del alcance de S8 (Sprint 9) | ______ |
| CU-10 | Administrar cuentas | — | original | Fuera del alcance de S8 (Sprint 9) | ______ |
| CU-12 | Procesar el contexto con IA | Sergio | v2 | El mensaje de «sin aceptación» era otro; la ficha ya trae el texto observado | ______ |
| CU-13 | Explicar un hallazgo | Mauricio | v2 | «Generando explicación» sí se ve; **la falla del proveedor no se pudo provocar** | ______ |
| CU-14 | Proponer alternativas y medir la mejora | Hannia (S7) | S7 + S8 | Espera «Proponiendo y probando alternativas… hasta un minuto»; error 503 con «Reintentar» | ______ |
| CU-15 | Generar pruebas | — | original + nota | **No hay opción visible en la interfaz** para pedirlas o consultarlas | ______ |
| CU-16 | Validar una alternativa | Hannia (S7) | S7 + S8 | «No se pudo validar» por entorno aislado no disponible; a veces solo hay una alternativa y dice por qué | ______ |
| CU-17 | Resumir y priorizar el diagnóstico | — | original + espera | «Resumiendo» y tarjeta con modelo, versión, tokens y hallazgos; **el error del proveedor no se pudo provocar** | ______ |


## 2 · Trayectorias, datos y resultado esperado (A32.2)

Clave: **P** principal, **A** alterna, **E** excepción, tal como las nombra cada ficha. Una trayectoria **Pasa** solo si ocurre todo el resultado esperado; si ocurre una parte, es **Falla**. Los mensajes se comparan con el texto de la ficha: si el sistema dice otra cosa razonable, es **Cambió la ficha** (sección 3).

### 2.1 · CU-01 · Registrarse, iniciar sesión y recuperar contraseña (RF-01, RF-30)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T01.1 | P · Sin sesión, ir a /proyectos y registrarse | Abrir `/proyectos` sin sesión; «Regístrate»; correo inventado y contraseña de 12 caracteres con letras y números | Paso 1: redirige a `/entrar`. Después de «Crear cuenta», `/registro` dice «Registro recibido. Revisa tu correo para confirmar la cuenta; después podrás iniciar sesión.» El enlace del correo lleva por `/auth/callback` a `/proyectos` con sesión y lista vacía |
| T01.2 | A2 · Iniciar sesión | Cuenta de T01.1 en `/entrar` | Entra a `/proyectos` |
| T01.3 | A3 · Recuperar contraseña | «¿Olvidaste tu contraseña?», correo de la cuenta, enlace del correo | En `/recuperar` dice «Si el correo está registrado, recibirás un enlace para restablecer tu contraseña.»; tras fijar la nueva dice «Tu contraseña se actualizó. Ya puedes iniciar sesión.»; entra con la nueva y no con la anterior |
| T01.4 | E1 · Credenciales incorrectas | Correo correcto, contraseña distinta | No entra y dice «Correo o contraseña incorrectos, intenta de nuevo.» |
| T01.5 | E2 · Contraseña débil | Registrarse con la contraseña `abc` | Dice «La contraseña no cumple los requisitos mínimos de seguridad.»; no se crea la cuenta |
| T01.6 | E4 · Enlace de recuperación ya usado | Abrir otra vez el enlace de T01.3 | Dice «El enlace para restablecer la contraseña no es válido, ya venció o ya fue utilizado. Solicita uno nuevo.» |
| T01.7 | E3 · Enlace de confirmación inválido | Abrir otra vez el enlace de confirmación de T01.1 o uno alterado | Redirige a `/entrar` y dice «El enlace de confirmación no es válido o ya venció. Solicita uno nuevo.» |
| T01.8 | Postcondición · Aislamiento (criterio de RF-01) | A tiene un proyecto «Privado A»; entrar con B | La lista de B no lo contiene y abrir su dirección con B no muestra su contenido |

### 2.2 · CU-02 · Gestionar proyectos (RF-02, RF-29, RN-05, RN-07)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T02.1 | P · Crear proyecto | «+ Nuevo proyecto»; nombre «Prueba S10 A», descripción «Proyecto de prueba» | El modal se cierra, la lista se recarga y muestra el proyecto con su nombre y su fecha de creación |
| T02.2 | A1 · Cancelar la creación | Abrir el modal y «Cancelar» | El modal se cierra y en la pestaña «Red» no hay ningún `POST /proyectos` |
| T02.3 | A2 · Borrar con confirmación | «Borrar» en la tarjeta y confirmar | Aparece el diálogo de confirmación; al confirmar se envía `DELETE /proyectos/{id}` y la tarjeta desaparece; el reporte del proyecto ya no abre |
| T02.4 | E1 · Nombre vacío | Dejar el nombre vacío y «Crear proyecto» | No se envía y dice «El nombre del proyecto es obligatorio» |
| T02.5 | E2 · Sesión expirada | Borrar las cookies del sitio con la lista abierta y recargar o pulsar una acción | Redirige a `/entrar` con «Tu sesión ha expirado; por favor inicia sesión nuevamente» |
| T02.6 | E3 · Proyecto no encontrado | Abrir dos pestañas con la lista; borrar un proyecto en una y «Borrar» el mismo en la otra | Dice «No encontramos ese proyecto» |
| T02.7 | E4 · Sin servicio | Con el navegador «Sin conexión», pulsar «Crear proyecto» | Dice «El servicio no respondió; por favor intenta más tarde» |
| T02.8 | Criterio de RF-29 · Otra cuenta no puede borrar | B pide `DELETE /proyectos/{id}` de un proyecto de A | Responde 404 («No encontramos ese proyecto») y el proyecto de A sigue existiendo |

### 2.3 · CU-03 · Cargar código (RF-03, RF-04, RF-05, RN-01, RN-05, RNF-12)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T03.1 | P · Zip válido | Zip de HOTEL (menos de 5 MB, menos de 200 archivos) | La lista muestra los 8 `.py` (`hotel/__init__.py`, `modelos.py`, `tarifas.py`, `cancelaciones.py`, `reservas.py`, `demo.py`, `tests/test_reservas.py`, `tests/test_tarifas.py`) con su conteo de líneas |
| T03.2 | A3 · Zip con texto que no es Python | El mismo zip con `README.md` y `DOCUMENTACION.md` dentro | Esos archivos aparecen como «no analizado» y el zip se acepta; los `.py` quedan analizables |
| T03.3 | E1 · Zip Slip | Zip con una entrada `../fuera.py` | La pantalla muestra «El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).» y no se guarda nada |
| T03.4 | E1 · Binario | Zip con un `.png` o `.exe` junto a un `.py` | Muestra «Se ha detectado contenido binario no permitido.» y no se guarda nada |
| T03.5 | E1 · Enlaces simbólicos | Zip con un enlace simbólico (por ejemplo, creado con `ln -s` y comprimido con `zip -y`) | Muestra «El ZIP contiene enlaces simbólicos.» |
| T03.6 | E1 · Demasiados archivos | Zip con más de 200 archivos pequeños | Muestra «Demasiados archivos en el ZIP.» |
| T03.7 | A2 · Pegar código | Pestaña «Pegar Código» con el contenido de `hotel/tarifas.py` | Se crea un archivo `.py` en el proyecto con su conteo de líneas |
| T03.8 | A2/Paso 4 · Pegado vacío o enorme | Pegar texto vacío; pegar más de 200 KB | Se rechaza en ambos casos con un mensaje que lo explica; no se guarda nada |
| T03.9 | A1 · Conectar GitHub | «Conectar GitHub», autorizar un repositorio, «Cargar» | Lista solo los repositorios autorizados; al cargar se descarga el zip de la rama principal (tope 5 MB) y aparecen sus `.py`. Se anota si se puede elegir otra cuenta de GitHub (el Sprint 8 observó que no) |
| T03.10 | A1 · URL de un repositorio público | URL `https://github.com/<dueño>/<repo>` de un repositorio público pequeño con `.py` | Se descargan y se listan sus `.py` |
| T03.11 | E2 · URL inválida | `https://ejemplo.test/repo` | Dice «La URL debe tener la forma https://github.com/<dueño>/<repo>.» |
| T03.12 | E3 · Repositorio inexistente o privado | `https://github.com/usuario-inventado/no-existe` | Dice «El repositorio no existe o no es público.» |
| T03.13 | E6 · Sin sesión | Con la sesión cerrada en otra pestaña, cargar un zip | Dice «Inicia sesión para continuar.» y manda a «Entrar» |

### 2.4 · CU-04 · Adjuntar contexto (RF-06, RN-05, RN-07, RN-08)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T04.1 | P · Escribir y guardar | Escribir «Los pedidos de más de 500 pesos llevan envío gratis» y «Guardar» | Se muestra el contexto guardado con su fecha de última actualización |
| T04.2 | A1 · Subir un archivo | Archivo `DOCUMENTACION.md` del HOTEL | El texto aparece en el cuadro; al guardar queda como contexto |
| T04.3 | A2 · Editar un contexto guardado | Cambiar una frase y guardar | El cuadro traía el texto y su fecha; el nuevo texto reemplaza al anterior |
| T04.4 | A3 · Sin contexto | Proyecto sin contexto; cargar código y analizar | El proyecto funciona igual |
| T04.5 | E1 · Demasiado largo | Texto de 20 001 caracteres | Dice «El contexto supera los 20 000 caracteres.»; el contexto anterior no cambia |
| T04.6 | E2 · Caracteres no permitidos | Archivo `.txt` con un byte nulo (`\0`) | Dice «El contexto contiene caracteres no permitidos.»; no se guarda |
| T04.7 | E4 · Proyecto ajeno | B abre la dirección del proyecto de A y guarda contexto | Dice «Proyecto no encontrado.» |
| T04.8 | E5 · Sin servicio | Con el navegador «Sin conexión», «Guardar» | Dice «El servicio externo no respondió; lo demás sigue funcionando.»; el contexto guardado antes sigue igual |

### 2.5 · CU-05 · Lanzar un análisis (RF-07 a RF-18, RN-01, RN-04, RN-08, RNF-02)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T05.1 | P · Análisis completo | HOTEL-COPIA; «Iniciar Análisis» | Se ve el progreso en la misma pantalla y, al terminar, se abre el Tablero con el reporte |
| T05.2 | Postcondición · Cuota | Anotar la cuota diaria de análisis antes y después de T05.1 | Baja en una unidad |
| T05.3 | A1 · Con contexto y sin contexto | Analizar con el contexto de T04.1 y otro proyecto sin contexto | Con contexto el análisis lo usa; sin contexto el reporte dice «Este proyecto no tiene contexto; el análisis se hizo solo con el código» |
| T05.4 | A2 · Servidor despertando | Analizar después de 15 minutos sin usar la API (si se durmió) | Se muestra «Comprobando el proyecto» y, cuando responde, continúa el análisis |
| T05.5 | E1 · Cuota agotada | Cuenta con cuota de análisis en 0 (la fija el administrador, ver T09.3) | No inicia y dice «Llegaste a tu cuota diaria de análisis. Podrás lanzar otro mañana.» |
| T05.6 | E2 · Sin archivos analizables | Proyecto sin ningún `.py` o solo con `README.md` | No inicia y dice «Este proyecto no tiene archivos Python que analizar. Sube código antes de lanzar un análisis.» Se anota si hay una opción para subir código desde esa pantalla (el Sprint 8 vio que no) |
| T05.7 | E3 · Error de conexión | Navegador «Sin conexión» al pulsar «Iniciar Análisis» | Informa que no fue posible completar la solicitud, permite reintentar cuando haya opción, y el proyecto y su código siguen ahí |

### 2.6 · CU-06 · Consultar el tablero y el detalle de un hallazgo (RF-25, RN-02, RN-03, RN-06)

La parte de filtros, búsqueda, orden y conteos tiene sus escenarios en `santiago-illoldi-aceptacion-s9.md` (AC-S9-01 a AC-S9-04); aquí se prueba el flujo de la ficha y que los hallazgos sean correctos.

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T06.1 | P · Abrir el tablero | Desde la lista, el proyecto HOTEL-COPIA ya analizado | Pasos 2 y 3: resumen con conteos por eje y severidad, lista con severidad, regla, archivo y línea, y las reglas evaluadas |
| T06.2 | P · Detalle de un hallazgo | Seleccionar un hallazgo | Paso 5: explicación, diff y resultado de validación cuando corresponda; y se puede volver a la lista |
| T06.3 | A · Sin hallazgos | Analizar LIMPIO | La lista queda vacía y dice «Este análisis no tiene hallazgos registrados.» |
| T06.4 | E1 · Reporte no disponible | Navegador «Sin conexión» al abrir el tablero | Dice «No se pudo cargar el reporte de este proyecto. Intenta consultarlo de nuevo.» |
| T06.5 | E2 · Detalle no disponible | Abrir el tablero y, con el navegador «Sin conexión», seleccionar un hallazgo | Dice «No se pudo cargar el detalle de este hallazgo. Intenta seleccionarlo de nuevo.» |
| T06.6 | Corrección del motor · Import sin uso (RF-09) | HOTEL-COPIA | Un hallazgo de import sin uso en `hotel/cancelaciones.py`, línea 3, con regla, severidad y qué lo produjo |
| T06.7 | Corrección del motor · `eval` sobre `input()` (RF-13) | PELIGROS | Hallazgo de seguridad de `leer()` con severidad **crítica** |
| T06.8 | Corrección del motor · `eval` de un valor fijo (RF-13) | PELIGROS | `fijo()` aparece con severidad **baja**, distinta a la de T06.7 |
| T06.9 | Corrección del motor · Secreto (RF-15) | PELIGROS | Hallazgo de secreto escrito en `CLAVE_ADMIN`; el reporte no muestra el valor completo |
| T06.10 | Corrección del motor · Dependencia vulnerable (RF-17) | `requirements.txt` con `PyYAML==5.3` | Hallazgo con un identificador CVE o GHSA |
| T06.11 | Corrección del motor · Sin falsos positivos | HOTEL (original) | **0** hallazgos de seguridad y ningún hallazgo de import sin uso; todo hallazgo de otro eje existe de verdad en el código |

### 2.7 · CU-07 · Exportar el reporte (RF-26)

Pasos completos en `santiago-illoldi-aceptacion-s9.md` (AC-S9-05 a AC-S9-09). Se usa el análisis de HOTEL-COPIA con T hallazgos.

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T07.1 | P · JSON | «Exportar JSON» | Archivo `sentinels-<proyecto>-<fecha>.json` con **T** hallazgos y 0 errores contra `api/app/reporte.schema.json` |
| T07.2 | P · PDF | «Exportar PDF» y «Guardar como PDF» | PDF con **T** filas, igual primer y último hallazgo que la pantalla, sin barra ni botones |
| T07.3 | E · Proyecto ajeno | B pide el reporte de A | 404, sin datos de A |
| T07.4 | E · Análisis de otro proyecto | `GET /proyectos/P1/analisis/A2/reporte` con A2 de otro proyecto | 404 |
| T07.5 | A · No gasta cuota | Cuota de IA antes y después | La misma cifra |
| T07.6 | Ficha vs. pantalla | La ficha dice «elige el formato: PDF o JSON» | Se anota si la pantalla ofrece dos botones en lugar de un selector; si es así, **Cambió la ficha** (no cuenta como falla del sistema) |

### 2.8 · CU-08 · Comparar dos análisis (RF-27)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T08.1 | P · Hallazgo corregido | HOTEL-COPIA analizado; borrar la línea 3 en el editor; guardar y analizar; comparar los dos análisis | Muestra **1 resuelto** (`cancelaciones.py`, línea 3) y **0 nuevos** |
| T08.2 | P · Persistentes | Los mismos dos análisis | Todos los demás hallazgos aparecen como persistentes: nuevos + resueltos + persistentes cuadra con los totales de cada análisis |
| T08.3 | Precondición · Un solo análisis | Proyecto con un único análisis | No ofrece comparar o lo explica con un mensaje; sin error |
| T08.4 | E · Proyecto ajeno | B abre el historial del proyecto de A | No muestra análisis de A (404 o «no encontrado») |

### 2.9 · CU-09 · Administrar cuotas, reglas y proveedor (RF-28, RN-04, RN-09, RNF-05)

Con la cuenta administradora.

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T09.1 | P · Ver y guardar | «Cuotas y modelo»; cambiar la cuota de análisis por día de 5 a 6 y «Guardar» | Paso 2: muestra tamaño máximo, análisis por día, consultas al modelo por día, tope de tokens, reglas activas con umbrales y proveedor. Al guardar dice «Configuración guardada. Se aplica a partir del siguiente análisis.» |
| T09.2 | A · Cancelar | Cambiar un valor y «Cancelar» | No guarda; al volver a abrir, el valor es el de antes |
| T09.3 | B · Cuota en 0 | Poner la cuota de consultas en 0 | Advierte «Con 0, nadie podrá usar la IA; los análisis darán solo el resultado estático» y deja continuar |
| T09.4 | C · Cambio de proveedor | Elegir otro proveedor con llave | Muestra cuántas aceptaciones dejan de valer y pide confirmar; después, a un usuario que había aceptado se le vuelve a pedir la aceptación antes de su siguiente consulta |
| T09.5 | E1 · Valor inválido | Cuota `-1` y otra `2.5` | No guarda y dice «La cuota debe ser un número entero mayor o igual a 0.» |
| T09.6 | E2 · Proveedor sin llave | Elegir un proveedor sin llave en el servidor | No cambia y dice «El servidor no tiene una llave para este proveedor; el proveedor no se cambió.» |
| T09.7 | E3 · Usuario agota su cuota de consultas | Cuota de consultas de una cuenta en 1; pedir dos explicaciones | La segunda dice «Llegaste al límite de consultas a la IA de hoy; el análisis estático sigue disponible. El límite se renueva a las 00:00, hora del centro de México.» (CU-12 y CU-13 dicen «Llegaste al límite de hoy; intenta mañana.»; si el sistema usa uno solo, se anota **Cambió la ficha** en la que no coincida) |
| T09.8 | Criterio de RF-28 · Apagar una regla | Apagar la regla de import sin uso; analizar HOTEL-COPIA | El hallazgo de T06.6 ya no aparece y el reporte dice que esa regla no se evaluó |
| T09.9 | Criterio de RF-28 · Cuenta normal | Cuenta B abre `/admin` | Dice «sin permiso» y no muestra datos de administración |

### 2.10 · CU-10 · Administrar cuentas (RF-31, RN-07)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T10.1 | P · Buscar y bloquear | Buscar la cuenta C y «Bloquear» | La cuenta cambia de estado y C ya no puede iniciar sesión |
| T10.2 | P · Eliminar | Eliminar la cuenta D, que tiene un proyecto | La cuenta desaparece y sus proyectos se borran (RN-07) |
| T10.3 | E · Cuenta normal | B abre la gestión de usuarios | Dice «sin permiso» y no hay datos |

### 2.11 · CU-12 · Procesar el contexto con IA (RF-32, RN-08, RN-09, RNF-05, RNF-12, RNF-16)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T12.1 | P · Procesar el contexto (criterio de «la IA clasificó bien») | HOTEL con `DOCUMENTACION.md` como contexto, aceptación dada, «Procesar con IA» | Lista marcada [IA] con la frase de origen y el número de elementos descartados. **Correcta** si de las 10 reglas esperadas (`ESPERADO.md` del Hotel) al menos 8 aparecen como «Regla de negocio» y cada frase de origen existe tal cual en el texto. Se anotan bien ÷ mostrados y esperados encontrados ÷ esperados |
| T12.2 | P · Revisar y guardar | Corregir un tipo, eliminar un elemento y aceptar los demás; guardar; recargar | La lista revisada queda ligada al proyecto y se conserva al recargar |
| T12.3 | A · Sin contexto | Proyecto sin contexto, «Procesar con IA» | Dice «Este proyecto no tiene contexto; no hay nada que procesar» y deja seguir con el análisis solo con código |
| T12.4 | B · Elementos sin respaldo | Revisar cada frase de origen de T12.1 contra el texto | Ninguna frase inventada; si se descartaron, la pantalla dice cuántos |
| T12.5 | E1 · Sin aceptación | Proyecto nuevo sin aceptar el envío | No se consulta al modelo y dice «Para usar la IA primero acepta el envío al proveedor. La aceptación es por proyecto: la das una vez en este proyecto y en cada proyecto nuevo se vuelve a pedir.» |
| T12.6 | E2 · Consultas agotadas | Cuenta sin consultas (ver T09.3) | No consulta y dice «Llegaste al límite de hoy; intenta mañana.» |

### 2.12 · CU-13 · Explicar un hallazgo (RF-21, RF-24, RN-04, RN-09)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T13.1 | P · Explicar con IA (criterio de «la explicación es correcta») | Hallazgo de T06.6 en HOTEL-COPIA, aceptación dada, «Explicar con IA» | Se muestra «Generando explicación» y después la explicación (máximo 120 palabras) en el panel, con el hallazgo estático a la vista. **Correcta** si nombra la construcción real (el `import os` de la línea 3), dice que no se usa y no afirma nada falso sobre el código (se verifica leyendo el archivo) |
| T13.2 | A1 · Reintentar | Pedir otra vez la explicación | Se genera de nuevo con el mismo contexto |
| T13.3 | A2 · Cerrar antes de terminar | Cerrar el detalle mientras dice «Generando explicación» | La explicación ya no se muestra y la cuota consumida no se restituye |
| T13.4 | E3 · Sin aceptación | Proyecto sin aceptar | Dice «Debes aceptar los términos de IA para usar esta función.» |
| T13.5 | E2 · Cuota agotada | Cuenta sin consultas | Dice «Llegaste al límite de hoy; intenta mañana.» |

### 2.13 · CU-14 · Proponer alternativas (RF-19, RF-33, RF-35, RN-03, RNF-12)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T14.1 | P · Alternativas | Hallazgo de T06.6, «Proponer alternativas» | Mientras espera dice «Proponiendo y probando alternativas… puede tardar hasta un minuto»; después aparecen hasta 3 diffs con explicación [IA] (qué cambia, por qué resuelve, qué conserva), cada uno «sin validar» al inicio |
| T14.2 | P · Criterio de «la recomendación es correcta» | La alternativa recomendada, o la primera si ninguna lo está, aplicada a mano en una copia de HOTEL-COPIA | `python -m pytest -q` da **21 passed** y `python demo.py` imprime lo mismo que el original. Si falla una prueba o cambia la demostración, la recomendación es incorrecta |
| T14.3 | F · Una sola alternativa | Un hallazgo donde el modelo proponga una sola | Muestra la razón por la que solo propone esa |
| T14.4 | H/G · Entorno aislado no disponible | Las mismas alternativas en lo desplegado | Cada una queda «sin validar» con «no se pudo validar» y su causa; **ninguna** aparece como «validada» o «recomendada» y se informa que ninguna cumple las condiciones |
| T14.5 | A · Sin aceptación o sin cuota | Proyecto sin aceptar el envío | No consulta al proveedor, informa el motivo y conserva el hallazgo sin propuesta |
| T14.6 | Postcondición · No se modifica el proyecto | Comparar `cancelaciones.py` antes y después de pedir alternativas | El archivo del proyecto sigue igual |
| T14.7 | E · Medición | Hallazgo de optimización | Si no se puede medir muestra «no medido» y nunca un tiempo inventado |

### 2.14 · CU-15 · Generar pruebas (RF-22, RN-09)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T15.1 | P · Buscar cómo generarlas | Recorrer detalle del hallazgo, alternativas y menús de una función sin pruebas | Debe existir una opción visible o un resultado que muestre pruebas pytest marcadas [IA] y su ejecución sobre el original. **Si no existe ninguna, resultado «Cambió la ficha»** (el Sprint 8 ya observó que no se ve) y se lista para que Luis decida si la ficha se corrige o se pide la opción |
| T15.2 | A · Sin aceptación | Proyecto sin aceptar el envío | No consulta e informa que no generó pruebas (solo si T15.1 encontró la opción) |

### 2.15 · CU-16 · Validar una alternativa (RF-23, RN-03, RNF-01)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T16.1 | C · Entorno aislado no disponible (web desplegada) | Una alternativa de T14.1 en Vercel | Dice «El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo» y el resultado «No se pudo validar» con la causa; la propuesta queda «sin validar» |
| T16.2 | C · Sin números ni etiquetas falsas | La misma pantalla | No aparece ningún número de pruebas ni «conserva» ni «rompe» ni «validada» |
| T16.3 | P · Conserva el comportamiento | En la computadora de Sergio con el entorno aislado encendido: HOTEL-COPIA con su alternativa correcta | Resultado «conserva el comportamiento» y la propuesta pasa a «validada» |
| T16.4 | F · Rompe N pruebas | En la misma computadora: una carpeta saboteada del conjunto de validación de Mariana | Dice «rompe N pruebas» con el número real; no queda «validada» ni recomendada |

### 2.16 · CU-17 · Resumir y priorizar el diagnóstico (RF-34, RN-09, RNF-12, RNF-16)

| Id | Trayectoria | Datos de prueba | Resultado esperado |
|---|---|---|---|
| T17.1 | P · Resumen y prioridades | Análisis de PELIGROS con IA aceptada; pedir el resumen | Mientras tarda dice «Resumiendo»; después, resumen en español de máximo 200 palabras, hasta 5 prioridades con identificadores que existen y la tarjeta con modelo, versión, tokens y hallazgos analizados; todo marcado [IA] |
| T17.2 | P · Criterio de «la priorización es correcta» | Las prioridades de T17.1 | Si hay hasta 5 hallazgos críticos, **todos** están incluidos y van primero; cada razón corresponde a lo que dice el hallazgo, sin inventar defectos |
| T17.3 | A · Lista vacía | LIMPIO | Resumen sin defectos ni prioridades inventados; lista priorizada vacía |
| T17.4 | B · Sin aceptación o cuota | Proyecto sin aceptar el envío | No consulta y muestra el reporte estático con aviso |

### 2.17 · No se pueden provocar desde la web: «No se pudo (planeado)»

No cuentan en el denominador; se listan para que quede escrito que la profesora pidió ver todas las trayectorias y por qué estas no se probaron.

| Caso de uso | Trayectoria de la ficha | Por qué no se puede provocar |
|---|---|---|
| CU-01 | A1 · Registro con sesión inmediata; E5 · error inesperado | Depende de la configuración de Supabase (confirmación por correo siempre exigida) y de un fallo del servidor |
| CU-03 | E4 · GitHub no responde en 15 s; E5 · base de datos no responde al guardar; E1 · Zip bomba | Fallos de servicios externos; el zip bomba no se arma con seguridad |
| CU-12 | E3 · proveedor no responde; E4 · respuesta con formato inválido | Los controla el proveedor de IA |
| CU-13 | E1 · falla de conexión con el proveedor; E4 · respuesta inválida o de más de 120 palabras | Los controla el proveedor de IA |
| CU-14 | B · proveedor sin respuesta (error 503 con «Reintentar»); C · esquema o sintaxis inválidos | Los controla el proveedor de IA |
| CU-17 | C · el agente pide ejecutar código; D · proveedor sin respuesta; E · respuesta que incumple el esquema | Los controla el proveedor de IA |

---

## 3 · Cómo se califica (A32.3, escrito antes de probar)

Esto se fija ahora y no se cambia después de ver resultados.

1. **Resultado de cada trayectoria.** Solo hay cuatro:
   - **Pasa:** ocurre todo el resultado esperado.
   - **Falla:** ocurre algo distinto o solo una parte («a medias» no existe).
   - **No se pudo:** algo fuera del sistema lo impidió (API caída, sin cuota, sin correo, sin entorno aislado donde se necesitaba); se repite una vez al día siguiente y si sigue, se queda así.
   - **Cambió la ficha:** el sistema hace algo razonable pero distinto de lo que dice la ficha (otro texto de mensaje, dos botones en lugar de un selector, falta de una opción que la ficha describe). Cuenta como **Falla** para la calificación y se lista para que Luis corrija la ficha o el equipo decida arreglar el sistema.
2. **% de cada caso de uso** = trayectorias que **pasan** ÷ trayectorias **probadas** (Pasa + Falla + Cambió la ficha). Las «No se pudo» no entran en el denominador, pero se anotan. Si más de una cuarta parte de las trayectorias de un caso de uso quedó «No se pudo», su porcentaje se marca **provisional**. Ejemplo: CU-02 con 8 trayectorias, 7 pasan y 1 falla = 7 ÷ 8 = 88 %.
3. **Calificación del proyecto** = **promedio simple** de los porcentajes de los casos de uso. Se eligió simple porque la profesora pidió una calificación por caso de uso y una sola del proyecto, y porque ponderar exigiría pesos que el equipo no ha acordado. Si el equipo decide ponderar, se acuerda con Luis **antes del 24-nov** y los pesos se escriben aquí, no después.
4. **Recomendaciones de la IA.** Se reporta aparte, no entra en el promedio: **recomendaciones correctas ÷ evaluadas**, con los criterios de T12.1 (clasificación), T13.1 (explicación), T14.2 (alternativa aplicada a mano: pytest 21 passed y demo igual) y T17.2 (priorización). Así se responde si las recomendaciones salen bien o mal sin mezclar una falla del modelo con una falla del sistema.
5. **Control, no calificación:** también se anota el total de trayectorias que pasan ÷ probadas del proyecto entero, para compararlo con el promedio.

### Plantilla de resultados (una fila por trayectoria; se llena en el Sprint 10)

| Id | Caso de uso | Probó | Fecha y hora | Computadora | Resultado (Pasa / Falla / No se pudo / Cambió la ficha) | Qué pasó, con captura (barra de direcciones visible) | Quién lo corrige |
|---|---|---|---|---|---|---|---|
| T01.1 | CU-01 | | | | | | |
| T01.2 | CU-01 | | | | | | |
| T01.3 | CU-01 | | | | | | |
| T01.4 | CU-01 | | | | | | |
| T01.5 | CU-01 | | | | | | |
| T01.6 | CU-01 | | | | | | |
| T01.7 | CU-01 | | | | | | |
| T01.8 | CU-01 | | | | | | |
| T02.1 | CU-02 | | | | | | |
| T02.2 | CU-02 | | | | | | |
| T02.3 | CU-02 | | | | | | |
| T02.4 | CU-02 | | | | | | |
| T02.5 | CU-02 | | | | | | |
| T02.6 | CU-02 | | | | | | |
| T02.7 | CU-02 | | | | | | |
| T02.8 | CU-02 | | | | | | |
| T03.1 | CU-03 | | | | | | |
| T03.2 | CU-03 | | | | | | |
| T03.3 | CU-03 | | | | | | |
| T03.4 | CU-03 | | | | | | |
| T03.5 | CU-03 | | | | | | |
| T03.6 | CU-03 | | | | | | |
| T03.7 | CU-03 | | | | | | |
| T03.8 | CU-03 | | | | | | |
| T03.9 | CU-03 | | | | | | |
| T03.10 | CU-03 | | | | | | |
| T03.11 | CU-03 | | | | | | |
| T03.12 | CU-03 | | | | | | |
| T03.13 | CU-03 | | | | | | |
| T04.1 | CU-04 | | | | | | |
| T04.2 | CU-04 | | | | | | |
| T04.3 | CU-04 | | | | | | |
| T04.4 | CU-04 | | | | | | |
| T04.5 | CU-04 | | | | | | |
| T04.6 | CU-04 | | | | | | |
| T04.7 | CU-04 | | | | | | |
| T04.8 | CU-04 | | | | | | |
| T05.1 | CU-05 | | | | | | |
| T05.2 | CU-05 | | | | | | |
| T05.3 | CU-05 | | | | | | |
| T05.4 | CU-05 | | | | | | |
| T05.5 | CU-05 | | | | | | |
| T05.6 | CU-05 | | | | | | |
| T05.7 | CU-05 | | | | | | |
| T06.1 | CU-06 | | | | | | |
| T06.2 | CU-06 | | | | | | |
| T06.3 | CU-06 | | | | | | |
| T06.4 | CU-06 | | | | | | |
| T06.5 | CU-06 | | | | | | |
| T06.6 | CU-06 | | | | | | |
| T06.7 | CU-06 | | | | | | |
| T06.8 | CU-06 | | | | | | |
| T06.9 | CU-06 | | | | | | |
| T06.10 | CU-06 | | | | | | |
| T06.11 | CU-06 | | | | | | |
| T07.1 | CU-07 | | | | | | |
| T07.2 | CU-07 | | | | | | |
| T07.3 | CU-07 | | | | | | |
| T07.4 | CU-07 | | | | | | |
| T07.5 | CU-07 | | | | | | |
| T07.6 | CU-07 | | | | | | |
| T08.1 | CU-08 | | | | | | |
| T08.2 | CU-08 | | | | | | |
| T08.3 | CU-08 | | | | | | |
| T08.4 | CU-08 | | | | | | |
| T09.1 | CU-09 | | | | | | |
| T09.2 | CU-09 | | | | | | |
| T09.3 | CU-09 | | | | | | |
| T09.4 | CU-09 | | | | | | |
| T09.5 | CU-09 | | | | | | |
| T09.6 | CU-09 | | | | | | |
| T09.7 | CU-09 | | | | | | |
| T09.8 | CU-09 | | | | | | |
| T09.9 | CU-09 | | | | | | |
| T10.1 | CU-10 | | | | | | |
| T10.2 | CU-10 | | | | | | |
| T10.3 | CU-10 | | | | | | |
| T12.1 | CU-12 | | | | | | |
| T12.2 | CU-12 | | | | | | |
| T12.3 | CU-12 | | | | | | |
| T12.4 | CU-12 | | | | | | |
| T12.5 | CU-12 | | | | | | |
| T12.6 | CU-12 | | | | | | |
| T13.1 | CU-13 | | | | | | |
| T13.2 | CU-13 | | | | | | |
| T13.3 | CU-13 | | | | | | |
| T13.4 | CU-13 | | | | | | |
| T13.5 | CU-13 | | | | | | |
| T14.1 | CU-14 | | | | | | |
| T14.2 | CU-14 | | | | | | |
| T14.3 | CU-14 | | | | | | |
| T14.4 | CU-14 | | | | | | |
| T14.5 | CU-14 | | | | | | |
| T14.6 | CU-14 | | | | | | |
| T14.7 | CU-14 | | | | | | |
| T15.1 | CU-15 | | | | | | |
| T15.2 | CU-15 | | | | | | |
| T16.1 | CU-16 | | | | | | |
| T16.2 | CU-16 | | | | | | |
| T16.3 | CU-16 | | | | | | |
| T16.4 | CU-16 | | | | | | |
| T17.1 | CU-17 | | | | | | |
| T17.2 | CU-17 | | | | | | |
| T17.3 | CU-17 | | | | | | |
| T17.4 | CU-17 | | | | | | |

### Resumen por caso de uso (lo llena Luis al juntar)

| Caso de uso | Probadas | Pasan | Fallan | Cambió la ficha | No se pudo | % del caso de uso | ¿Provisional? |
|---|---|---|---|---|---|---|---|
| CU-01 | | | | | | | |
| CU-02 | | | | | | | |
| CU-03 | | | | | | | |
| CU-04 | | | | | | | |
| CU-05 | | | | | | | |
| CU-06 | | | | | | | |
| CU-07 | | | | | | | |
| CU-08 | | | | | | | |
| CU-09 | | | | | | | |
| CU-10 | | | | | | | |
| CU-12 | | | | | | | |
| CU-13 | | | | | | | |
| CU-14 | | | | | | | |
| CU-15 | | | | | | | |
| CU-16 | | | | | | | |
| CU-17 | | | | | | | |
| **Proyecto** | | | | | | **promedio simple = ___ %** | |

Recomendaciones de la IA correctas ÷ evaluadas = ___ ÷ ___ = ___ %. Trayectorias que pasan ÷ probadas del proyecto = ___ ÷ ___ = ___ %.

---

## 4 · Calendario de ejecución en el Sprint 10 (A32.4)

Propuesta; Luis la confirma. Total: **105 trayectorias** probables en 16 casos de uso, repartidas de 8 a 13 por persona. La regla es que **nadie prueba el caso de uso cuya ficha escribió ni lo que programó**, y que cada quien usa una computadora distinta de la de quien lo programó; si algún reparto choca con eso, se cambia entre los dos. Ejecución del miércoles 25 al viernes 27; el sábado 28 hasta las 20:00 se llenan las tablas; Luis junta el domingo 29 para la presentación del martes 1-dic.

| Quién prueba | Casos de uso | Trayectorias | Fecha límite |
|---|---|---|---|
| Hannia Maybelline Ortiz Santillán | CU-01 | 8 | Mié 25-nov |
| Jorge Samuel Mendoza Domínguez | CU-02 | 8 | Mié 25-nov |
| María Fernanda Olivares Morales | CU-04 | 8 | Mié 25-nov |
| Francisco Javier Santiago Illoldi | CU-09 (con la cuenta administradora que le da Luis) | 9 | Mié 25-nov |
| Alma Jessica Toribio Segura | CU-03 | 13 | Jue 26-nov |
| Diego González Hernández | CU-05 y CU-15 | 9 | Jue 26-nov |
| Juan José Valois Domínguez | CU-06 | 11 | Jue 26-nov |
| Luis Fernando Martínez González | CU-07 y CU-10 | 9 | Jue 26-nov |
| Mariana Flores López | CU-12 y CU-17 | 10 | Vie 27-nov |
| Sergio Alejandro Vera Martínez | CU-13 y CU-16 (T16.3 y T16.4 en su computadora con el entorno aislado) | 9 | Vie 27-nov |
| Mauricio Santiago de Luis | CU-14 y CU-08 | 11 | Vie 27-nov |

Orden y dependencias:

- **CU-09 va primero** (miércoles): Francisco, con la cuenta administradora, deja listas dos cuentas de prueba: una con cuota de consultas en 0 y otra con cuota de análisis en 0, que usan T05.5, T12.6 y T13.5. Luego devuelve la configuración original.
- CU-07, CU-08 y CU-14 usan HOTEL-COPIA: quien los prueba arma la copia desde la sección 1.
- CU-12, CU-13, CU-14 y CU-17 gastan consultas de IA (unas 3 o 4 cada quien): se pide al administrador cuota suficiente.
- Sábado 28-nov, 20:00: tablas de resultados en GitHub. Domingo 29-nov: Luis llena el resumen de la sección 3 y la lista de fichas que hay que corregir (incluye lo marcado «Cambió la ficha»).

## Qué hice, con mis palabras

Para esta actividad realicé un plan de funcionabilidad el cual es un plan de pruebas por caso de uso, en este caso se tienen 16 casos de uso (uno aún queda pendiente ya que Maybelline no agregó el CU-11), de esos casos de uso, en total se derivaron 105 trayectorias, la manera en que se califican los resultados y también cómo repartí los 16 casos de uso entre los 11 integrantes.