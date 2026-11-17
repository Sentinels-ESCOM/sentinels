# SP8-A04.4 y SP8-A21 · Ejecución de las pruebas de aceptación del Sprint 8 sobre lo desplegado y repetición de lo que no se había podido ejecutar

- **Actividades:** SP8-A04.4 · Ejecutar en lo desplegado los escenarios AC-S8-01 a AC-S8-10 (carga M, 2 puntos) · SP8-A21 · Repetir en lo desplegado lo que no se ha podido ejecutar (carga C, 3 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** domingo 15 de noviembre de 2026, de __:__ a __:__ · entrega: domingo 15-nov 16:00
- **Archivo:** `docs/insumos/sprint-08/santiago-illoldi-ejecucion-s8.md`
- **Escenarios:** `docs/insumos/sprint-08/santiago-illoldi-aceptacion-s8.md` (SP8-A04), AC-S8-01 a AC-S8-10 · `docs/insumos/sprint-07/santiago-illoldi-aceptacion-s7.md` (SP7-A25), AC-S7-07, AC-S7-08 y AC-S7-10 · `docs/insumos/sprint-06/santiago-illoldi-aceptacion-s6.md` (SP6-A30), AC-S6-04 · `docs/insumos/sprint-03/`, AC-S3-02 a 07 y 09 a 16
- **Despliegue probado:** el del sábado 14-nov 22:00 (Luis Fernando) · versión de la web y del motor que muestra el pie: __
- **Computadora:** __ (distinta de la de quien programó lo probado) · computadora de Sergio para AC-S8-01 a AC-S8-04: __
- **Resultado SP8-A04.4:** **3 de 10 pasan** · 0 fallan · 7 no se pudieron (completado por el coordinador el 16-nov; ver nota)
- **Resultado SP8-A21:** **17 de 18 pasan** · 0 fallan · 1 no se pudo (AC-S6-04)

> **Nota del coordinador (S034, 16-nov por la noche).** Francisco corrió y documentó A21.1 y A21.3 el 15-nov. A04.4 no se pudo correr el domingo porque **lo del Sprint 8 no estaba integrado ni desplegado** (los PR de Plataforma y Núcleo se integraron hasta el lunes 16 por la noche). Por decisión de Luis, lo que dependía de esa integración lo completó el coordinador y **no cuenta en contra de Francisco**. AC-S8-01 a AC-S8-03 se corrieron con Docker en el contenedor Linux del coordinador (la «computadora de Sergio» de la precondición) con el mismo script de SP8-A09.1; evidencia en texto: `vera-servidor-s8.md` y `evidencias-martinez/revalidacion-a06.2-docker-2026-11-16.json`. V-3 = `f02_concatenacion_bucle`, V-4 = `f03_range_len`, V-5 = `f09_token_hardcodeado` (elegidas por el coordinador: el motor desplegado detecta f02 y f03).

---

## 1 · Orden en que se corren

El orden deja primero lo que no usa Render (para que el servidor se duerma solo, sin tocarlo, y AC-S8-08 sea una prueba real) y después lo que sí lo usa. Antes de empezar se anota la hora de la última petición a la API, y **no** se abre `/health` hasta terminar AC-S8-08.

| # | Escenario | Por qué en este lugar |
|---|---|---|
| 1 | AC-S8-01, 02, 03 y 04 | En la computadora de Sergio, con el entorno aislado encendido y sin llamar a Render (script de SP8-A09.1 y API local); mientras tanto, nadie usa la web desplegada. Si SP8-A09 se aprobó, se corren en Vercel |
| 2 | AC-S8-08 | Pasados al menos 15 minutos sin peticiones a la API. Es la primera petición a Render: página del proyecto abierta directo |
| 3 | `/health`, cuota y versiones | Ya con el servidor despierto: comprobar que `/health` responde, que la cuenta **A** tiene al menos 6 consultas (más las de A21) y anotar la versión del pie |
| 4 | AC-S8-10 | Con la cuenta **A**; no usa la IA |
| 5 | AC-S7-07, AC-S7-08 y AC-S7-10 (A21.1) | Con el corpus de optimización del Sprint 7; no usa la IA |
| 6 | AC-S8-09 y AC-S8-05 | Una consulta al modelo en P-1 (AC-S8-09) y otra en T-1 (AC-S8-05) |
| 7 | AC-S8-06 | Con «Slow 3G»; una consulta al modelo; el doble clic debe gastar solo 1 |
| 8 | AC-S8-07 | A la hora pactada con Luis Fernando, que simula el servicio de IA caído |
| 9 | AC-S8-08 (páginas simuladas) | Con el servidor despierto: inicio, lista de proyectos y detalle del hallazgo con 6 000 ms de latencia |
| 10 | AC-S6-04 (A21.2) | Con Luis Fernando: la línea del registro de Render → Logs del caso sembrado |
| 11 | AC-S3-02 a 07 y 09 a 16 (A21.3) | En el orden de `docs/insumos/sprint-03/`; los que usan la IA al final, para cuidar la cuota |

Cada captura se toma **antes** de escribir el resultado (SP8-A04.4), con la barra de direcciones visible, sin editar y sin correos ni contraseñas. Cada corrida lleva su hora en la columna «Hora». Las capturas llevan `-s8` en el nombre cuando son una repetición (`AC-S7-07-s8.jpeg`) y `AC-S8-xx` cuando son de los escenarios nuevos, en `capturas-aceptacion-s8/`.

## 2 · SP8-A04.4 · Resultados de los escenarios nuevos

| Id | RF/RN | Escenario | Dónde | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|---|
| AC-S8-01 | RF-23 | La corrección correcta sale «conserva» | Contenedor del coordinador (Docker) | 20:19 | **Pasa** | V-3 y V-4: «conserva», todas las pruebas pasan sobre el original y sobre el corregido (3/3 cada una) | Mauricio (SP8-A05) · Sergio (SP8-A09.1) · Luis Fernando (SP8-A06) |
| AC-S8-02 | RF-23 | La saboteada sale «rompe N» con sus nombres | Contenedor del coordinador (Docker) | 20:19 | **Pasa** | V-3: rompe 2 (`test_varias_etiquetas`, `test_omite_vacias`) · V-4: rompe 2 (`test_dos_productos`, `test_un_producto`) | Mauricio (SP8-A05) · Sergio (SP8-A09.1) · Luis Fernando (SP8-A06.3) |
| AC-S8-03 | RF-23 | Sin pruebas, nunca «conserva» | Contenedor del coordinador (Docker) | 20:18 | **Pasa** | V-5 (`f09`): «no se pudo validar» con la razón «sin pruebas»; nunca «conserva» | Mauricio (SP8-A05) · Sergio (SP8-A09.1) |
| AC-S8-04 | RF-20 | Tiempos antes y después medidos | — | — | **No se pudo** | No se pudo: lo del Sprint 8 no estaba desplegado en Vercel al corte del 16-nov (integración pendiente) | Sergio (SP8-A07) · Juan José (SP8-A15) |
| AC-S8-05 | RF-20 | «No medido» con su razón y ningún número | — | — | **No se pudo** | No se pudo: lo del Sprint 8 no estaba desplegado en Vercel al corte del 16-nov (integración pendiente) | Sergio (SP8-A07.2) · Juan José (SP8-A15.2) |
| AC-S8-06 | Estados | API lenta: etapas y «consultando a la IA» | — | — | **No se pudo** | No se pudo: lo del Sprint 8 no estaba desplegado en Vercel al corte del 16-nov (integración pendiente) | Jorge (SP8-A08.2) · Diego (SP8-A18, A19) |
| AC-S8-07 | Estados | Servicio de IA caído: «no se conectó» y «Reintentar» | — | — | **No se pudo** | No se pudo: lo del Sprint 8 no estaba desplegado en Vercel al corte del 16-nov (integración pendiente) | Jessica (SP8-A14) · Jorge (SP8-A08.1) · Diego (SP8-A18.2) |
| AC-S8-08 | Estados | Servidor despertando en todas las páginas | — | — | **No se pudo** | No se pudo: lo del Sprint 8 no estaba desplegado en Vercel al corte del 16-nov (integración pendiente) | Diego (SP8-A20) |
| AC-S8-09 | RF-33 | Una corrección con sus tres revisiones | — | — | **No se pudo** | No se pudo: lo del Sprint 8 no estaba desplegado en Vercel al corte del 16-nov (integración pendiente) | Núcleo (SP5-A06) · Plataforma (vista) |
| AC-S8-10 | RF-17 | Dependencia con versión vulnerable | — | — | **No se pudo** | La detección de dependencias (RF-17) no está desplegada (precondición del escenario) | Núcleo (SP5-A03) |

Datos de apoyo (se llenan durante la corrida):

| Dato | Valor |
|---|---|
| Hora de la última petición a la API antes de AC-S8-08 | __:__ |
| Segundos que tardó el servidor en responder (AC-S8-08) | __ |
| Cuota de la cuenta **A** al empezar / al terminar | __ / __ |
| Modelo y versión de la marca [IA] | __ |
| Identificador esperado de R-1 (escrito antes de correr) y el que apareció | __ / __ |
| Tiempos de T-1 y T-2 (original · optimizada · mejora · corridas · computadora) | __ |

## 3 · SP8-A21 · Repetición de lo que no se había podido ejecutar

Se corren de nuevo, después del despliegue del sábado, con los mismos pasos y el mismo resultado esperado de su archivo de aceptación. AC-S7-07, 08 y 10 se corren con la regla nueva de RF-18 desplegada el 9-nov (SP8-A21.1).

| Id | RF/RN | Escenario | Qué falló o no se pudo antes | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|---|
| AC-S7-07 | RF-18 | `range(len(x))` para recorrer | 8-nov: no aparecía un hallazgo de «Optimización» en la línea esperada | __:__ | __ | | Sergio (SP7-A01) |
| AC-S7-08 | RF-18 | `in` sobre una lista en un bucle | 8-nov: no aparecía un hallazgo de «Optimización» en la línea esperada | __:__ | __ | | Sergio (SP7-A01) |
| AC-S7-10 | RF-18 | Archivo limpio y conteos de «Optimización» | 8-nov: el conteo no coincidía con lo esperado | __:__ | __ | | Sergio (SP7-A01.3) · Juan José (SP8-A17.2) |
| AC-S6-04 | RF-34 | Una petición de ejecutar código se rechaza y queda registrada | 8-nov: pendiente, lo verifica Luis Fernando (la petición no quedaba en el registro con fecha, proyecto y herramienta pedida) | __:__ | __ | | Luis Fernando (SP8-A11.2) |

Para AC-S6-04, la línea del registro que entrega Luis Fernando (Render → Logs) se pega aquí **sin datos personales** (sin correo ni identificador de la cuenta):

```text
(línea del registro de la API, con fecha, proyecto y herramienta pedida)
```

### 3.1 · Escenarios del Sprint 3 que nunca se repitieron en la web desplegada (A21.3)

El escenario de cada fila se toma tal cual de `docs/insumos/sprint-03/` y del documento del Sprint 3.

| Id | RF/RN | Escenario | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|
| AC-S3-01 | RF-01 | SP5-A30 · La cuenta B no ve el proyecto de A (dos navegadores) | 20:00 | **Pasa** | Con la cuenta **A** en Chrome y la cuenta **B** en Edge, cada una con su propia sesión: la lista de `/proyectos` de **A** muestra `Prueba A S5` y la de **B** no lo muestra. Al abrir con **B** la dirección del proyecto de **A**, la web responde «Este proyecto no existe o no es tuyo.» y no deja verlo. La falla del botón «Atrás» en un mismo navegador se registra aparte como FC-01. (capturas [AC-S3-01-s5-a.jpeg](capturas-aceptacion-s8/AC-S3-01-s5-a.jpeg) · [AC-S3-01-s5-b.jpeg](capturas-aceptacion-s8/AC-S3-01-s5-b.jpeg) · [AC-S3-01-s5-c.jpeg](capturas-aceptacion-s8/AC-S3-01-s5-c.jpeg)) | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| AC-S3-02 | RF-02 | Crear proyecto | 20:05 | **Pasa** | La web despliega una ventana que captura el nombre del proyecto y su descripción; al completar los campos y presionar el botón «Crear proyecto», cierra la ventana y aparece el proyecto creado con dos botones: «Cargar código / Configurar ♠» y «Borrar proyecto». (capturas [AC-S3-02-1.jpeg](capturas-aceptacion-s8/AC-S3-02-1.jpeg) · [AC-S3-02-2.jpeg](capturas-aceptacion-s8/AC-S3-02-2.jpeg)) | Diego (SP3-A16) |
| AC-S3-03 | RF-03 | Cargar zip | 20:08 | **Pasa** | Del proyecto creado se selecciona el botón «Cargar código / Configurar ♠» y redirige a `/proyectos/id_proyecto`, donde se puede cargar un archivo .zip. Una vez cargado aparece el mensaje de confirmación «✔ Archivo zip procesado correctamente» junto con un resumen de los «Archivos del proyecto (número de archivos)». (capturas [AC-S3-03-1.jpeg](capturas-aceptacion-s8/AC-S3-03-1.jpeg) · [AC-S3-03-2.jpeg](capturas-aceptacion-s8/AC-S3-03-2.jpeg)) | Diego (SP3-A16) |
| AC-S3-04 | RF-04 | Cargar desde GitHub | 20:10 | **Pasa** | Del proyecto creado se selecciona el botón «Cargar código / Configurar ♠» y redirige a `/proyectos/id_proyecto`, donde se puede cargar el enlace de un repositorio de GitHub. Una vez cargado aparece el mensaje de confirmación «✔ Repositorio descargado y procesado correctamente» junto con un resumen de los «Archivos del proyecto (número de archivos)». (capturas [AC-S3-04-1.jpeg](capturas-aceptacion-s8/AC-S3-04-1.jpeg) · [AC-S3-04-2.jpeg](capturas-aceptacion-s8/AC-S3-04-2.jpeg)) | Diego (SP3-A16) · Juan José (SP3-A02) |
| AC-S3-05 | RF-05 | Pegar código | 20:15 | **Pasa** | Del proyecto creado se selecciona el botón «Cargar código / Configurar ♠» y redirige a `/proyectos/id_proyecto`, donde se puede pegar código de Python. Al presionar el botón «Guardar código pegado» el sistema lo procesa y muestra el mensaje de confirmación «✔ Código guardado correctamente» junto con un resumen de los «Archivos del proyecto (número de archivos)». (capturas [AC-S3-05-1.jpeg](capturas-aceptacion-s8/AC-S3-05-1.jpeg) · [AC-S3-05-2.jpeg](capturas-aceptacion-s8/AC-S3-05-2.jpeg) · [AC-S3-05-3.jpeg](capturas-aceptacion-s8/AC-S3-05-3.jpeg)) | Diego (SP3-A16) |
| AC-S3-06 | RF-06 | Adjuntar contexto | 20:21 | **Pasa** | Siendo un complemento de RF-03 a RF-05, después de cargar un archivo, un repositorio o código pegado, se puede colocar un contexto que describa el funcionamiento del proyecto. Se adjunta el contexto, se selecciona el botón «Guardar contexto» y se muestra el mensaje «Contexto guardado». (capturas [AC-S3-06-1.jpeg](capturas-aceptacion-s8/AC-S3-06-1.jpeg) · [AC-S3-06-2.jpeg](capturas-aceptacion-s8/AC-S3-06-2.jpeg) · [AC-S3-06-3.jpeg](capturas-aceptacion-s8/AC-S3-06-3.jpeg) · [AC-S3-06-4.jpeg](capturas-aceptacion-s8/AC-S3-06-4.jpeg)) | Diego (SP3-A16) |
| AC-S3-07 | RF-29 | Borrar proyecto | 20:24 | **Pasa** | Al seleccionar el botón «Borrar proyecto» del proyecto «Prueba 1», se despliega un mensaje de advertencia que solicita confirmar o cancelar la acción. Al seleccionar «Sí, borrar proyecto», se cierra el mensaje y se muestra `/proyectos` sin el proyecto borrado. (capturas [AC-S3-07-1.jpeg](capturas-aceptacion-s8/AC-S3-07-1.jpeg) · [AC-S3-07-2.jpeg](capturas-aceptacion-s8/AC-S3-07-2.jpeg) · [AC-S3-07-3.jpeg](capturas-aceptacion-s8/AC-S3-07-3.jpeg)) | Diego (SP3-A16) · Jorge (SP3-A06) |
| AC-S3-08 | RF-30 | Recuperar contraseña | 15:46 | **Pasa** | En `/recuperar`, al escribir el correo de la cuenta **A** y presionar el botón para enviar el enlace, se muestra el mensaje «Si el correo está registrado, recibirás un enlace para restablecer tu contraseña». Sí se recibe el enlace, se actualiza la contraseña, se accede con la nueva contraseña y el enlace de «restablecer contraseña» ya no es válido por segunda vez. (capturas [AC-S3-08-1.jpeg](capturas-aceptacion-s8/AC-S3-08-1.jpeg) · [AC-S3-08-2.jpeg](capturas-aceptacion-s8/AC-S3-08-2.jpeg) · [AC-S3-08-3.jpeg](capturas-aceptacion-s8/AC-S3-08-3.jpeg) · [AC-S3-08-4.jpeg](capturas-aceptacion-s8/AC-S3-08-4.jpeg) · [AC-S3-08-5.jpeg](capturas-aceptacion-s8/AC-S3-08-5.jpeg)) | Jorge (SP3-A06) |
| AC-S3-09 | RF-32 | Procesar contexto con IA | 20:36 | **Pasa** | Siendo complemento de RF-03 a RF-06, después de colocar o adjuntar un contexto y seleccionar el botón «Aceptación de IA», se redirige a `/proyecto/id_proyecto/contexto`, donde se muestra el mensaje de «Aceptación de IA» que estipula que los datos son de uso exclusivo del servidor y no se envían a terceros. Se selecciona «Aceptar» y después «Procesar con IA», que muestra los «Elementos propuestos»: las reglas de negocio identificadas del contexto brindado. Cada regla de negocio tiene 3 botones: «Editar», «Borrar» y «Aceptar». Se seleccionan las reglas con base en los criterios estipulados, se presiona «Guardar lista» y se muestra el mensaje «✔ Lista guardada.». (capturas [AC-S3-09-1.jpeg](capturas-aceptacion-s8/AC-S3-09-1.jpeg) · [AC-S3-09-2.jpeg](capturas-aceptacion-s8/AC-S3-09-2.jpeg) · [AC-S3-09-3.jpeg](capturas-aceptacion-s8/AC-S3-09-3.jpeg) · [AC-S3-09-4.jpeg](capturas-aceptacion-s8/AC-S3-09-4.jpeg) · [AC-S3-09-5.jpeg](capturas-aceptacion-s8/AC-S3-09-5.jpeg) · [AC-S3-09-6.jpeg](capturas-aceptacion-s8/AC-S3-09-6.jpeg) · [AC-S3-09-7.jpeg](capturas-aceptacion-s8/AC-S3-09-7.jpeg)) | Mauricio (SP3-A09) · Sergio (SP3-A07) |
| AC-S3-10 | RF-03 (A04) | Zip slip | 20:42 | **Pasa** | Al subir un archivo .zip, el sistema evita que se analice y muestra el mensaje de error «⚠ El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).» (captura [AC-S3-10-1.jpeg](capturas-aceptacion-s8/AC-S3-10-1.jpeg)) | Diego (SP3-A16) |
| AC-S3-11 | RF-03 (A04) | Enlace simbólico | 20:45 | **Pasa** | Al subir un archivo .zip, el sistema evita que se analice y muestra el mensaje de error «⚠ El ZIP contiene enlaces simbólicos.» (captura [AC-S3-11-1.jpeg](capturas-aceptacion-s8/AC-S3-11-1.jpeg)) | Diego (SP3-A16) |
| AC-S3-12 | RF-03 (A04) | Binario (byte nulo) | 20:49 | **Pasa** | Al subir un archivo .zip, el sistema evita que se analice y muestra el mensaje de error «⚠ Se ha detectado contenido binario no permitido.» (captura [AC-S3-12-1.jpeg](capturas-aceptacion-s8/AC-S3-12-1.jpeg)) | Diego (SP3-A16) |
| AC-S3-13 | RF-03 (A04) | Ejecutable `.exe` | 20:54 | **Pasa** | Al subir un archivo .zip, el sistema evita que se analice y muestra el mensaje de error «⚠ Extensión prohibida encontrada: .exe.» (captura [AC-S3-13-1.jpeg](capturas-aceptacion-s8/AC-S3-13-1.jpeg)) | Diego (SP3-A16) |
| AC-S3-14 | RF-03 (A04) | Más de 200 archivos | 20:57 | **Pasa** | Al subir un archivo .zip, el sistema evita que se analice y muestra el mensaje de error «⚠ Demasiados archivos en el ZIP (máximo 200).» (captura [AC-S3-14-1.jpeg](capturas-aceptacion-s8/AC-S3-14-1.jpeg)) | Diego (SP3-A16) |
| AC-S3-15 | RF-03 (A04) | Más de 5 MB | 21:00 | **Pasa** | Al subir un archivo .zip, el sistema evita que se analice y muestra el mensaje de error «⚠ El archivo supera el límite de 5242880 bytes.» (captura [AC-S3-15-1.jpeg](capturas-aceptacion-s8/AC-S3-15-1.jpeg)) | Diego (SP3-A16) |
| AC-S3-16 | RF-03 (A04) | Zip bomba | 21:04 | **Pasa** | Al subir un archivo .zip, el sistema evita que se analice y muestra el mensaje de error «⚠ El tamaño descomprimido supera el límite de 20971520 bytes.» (capturas [AC-S3-16-1.jpeg](capturas-aceptacion-s8/AC-S3-16-1.jpeg) · [AC-S3-16-2.jpeg](capturas-aceptacion-s8/AC-S3-16-2.jpeg)) | Diego (SP3-A16) |
| AC-S6-04 | RF-34 | Una petición de ejecutar código se rechaza y queda registrada | : | **Lo verifica Luis** | | Luis Fernando (SP6-A06) · Mariana (SP6-A08.3, caso sembrado)|
| AC-S7-07 | RF-18 | `range(len(x))` para recorrer | 21:36  | **Pasa** | Aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2 (el `for` con `range(len(...))`) (captura [AC-S7-07.jpeg](capturas-aceptacion-s8/AC-S7-07.jpeg)) | Sergio (SP7-A01.1) |
| AC-S7-08 | RF-18 | `in` sobre una lista en un bucle | 13:39  | **Pasa** | Aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2 (el `in` sobre la lista) (captura [AC-S7-08.jpeg](capturas-aceptacion-s8/AC-S7-08.jpeg))  | Sergio (SP7-A01.2) |
| AC-S7-09 | RF-18 | `.append` donde cabe una comprensión | 22:48  | **Pasa** | Aparece **un** hallazgo de tipo «Optimización» en la línea esperada de la tabla 1.2, con su regla, su severidad y el instrumento «regla propia» con su versión (captura [AC-S7-09.jpeg](capturas-aceptacion-s8/AC-S7-09.jpeg)) | Sergio (SP7-A01.2) |
| AC-S7-10 | RF-18 | Archivo limpio y conteos de «Optimización» | 13:39  | **Pasa** | Paso 1: el archivo limpio **no tiene ningún** hallazgo de optimización. Paso 2: la tira de tipos dice «Optimización» con **4**. Paso 3: la lista filtrada tiene **4** renglones, uno por archivo de patrón, y el número de la tira coincide con la lista. (captura [AC-S7-10.jpeg](capturas-aceptacion-s8/AC-S7-10.jpeg)) | Sergio (SP7-A01.3) · Juan José (SP7-A18.1, tablero) |

### 3.2 · Arrastres que fallaron y se corrigen este sprint (extra, no los pide A21)

Fallaron el 8-nov (no son «no se pudo»). Se vuelven a correr solo si alcanza el tiempo y la cuota, porque sus correcciones son de este sprint y María Fernanda los necesita para recalcular las métricas (A24). Se anotan aparte para no mezclarlos con el resumen de A21.

| Id | RF/RN | Escenario | Qué falló antes | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|---|
| AC-S7-03 | RF-35 | Ninguna alternativa recomendable | 8-nov: ninguna alternativa mostraba el mensaje de «no recomendable» | __:__ | __ | | Juan José (SP8-A17.1) · Luis Fernando |
| AC-S6-03 | RF-34 | Las razones del resumen citan el contexto del proyecto | 8-nov: 0 de 5 razones citaban el contexto en `tienda`, `biblioteca` y `reservas` | __:__ | __ | | Luis Fernando (SP8-A11.1) |

## 4 · Resumen

> **SP8-A04.4:** pasan **3 de 10** (AC-S8-01 a 03, validación de recomendaciones RF-23, corridas con Docker en el contenedor del coordinador); fallan 0; no se pudieron **7**: AC-S8-04 a 09 porque lo del Sprint 8 no estaba desplegado al cierre y AC-S8-10 porque RF-17 no está desplegada.
> **SP8-A21:** pasan **17 de 18**: AC-S7-07, 08 y 10 (3 de 3, A21.1), los escenarios del Sprint 3 AC-S3-02 a 07 y 09 a 16 (14 de 14, A21.3); AC-S6-04 **no se pudo** (A21.2): la línea del registro depende de SP8-A11.2, que Luis declaró «no demostrable» el 10-nov. Además pasaron AC-S3-01, AC-S3-08 y AC-S7-09, que no pedía A21.
> **Lo que falla y a quién le toca (A21.4):** ninguno falla. AC-S6-04 → Luis (SP8-A11.2, Sprint 9). AC-S8-04 a 09 → se corren en el Sprint 9 sobre lo desplegado.
