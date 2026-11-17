# SP3-A30 · Ejecución de las pruebas de aceptación sobre lo desplegado

- **Actividad:** SP3-A30 · Ejecutar las pruebas de aceptación sobre lo desplegado (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** lunes 12 de octubre de 2026, desde las 15:06 · entrega: lunes 12-oct 16:00
- **Archivo:** `docs/insumos/sprint-03/santiago-illoldi-ejecucion-s3.md`
- **Escenarios:** `docs/insumos/sprint-03/santiago-illoldi-aceptacion-s3.md` (SP3-A05), AC-S3-01 a AC-S3-17
- **Resultado:** **0 de 17 pasan** · 2 fallan · 15 no se pudieron ejecutar

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A30.1 | Cada escenario corrido en la web desplegada desde otra computadora: pasa / falla / no se pudo, con captura | ✓ | Sección 3 y carpeta `docs/insumos/sprint-03/capturas-aceptacion-s3/` |
| A30.2 | Lo que falla, con lo que se vio y a quién le toca; resumen «X de Y pasan» | ✓ | Secciones 4 y 5 |

---

## 1 · Datos de la corrida

| Dato | Valor |
|---|---|
| Web desplegada (Vercel) | https://sentinels-web-phi.vercel.app (`docs/entornos.md`) |
| API (Render) | https://sentinels-gaa7.onrender.com · `/health` respondió: ☐ sí ☐ no (la capa gratuita «despierta» en ~1 min si estaba dormida) |
| Versión probada | Commit de `develop` desplegado: `_______`. Vercel se despliega a mano con `vercel --prod` (no está conectado a Git), así que hay que preguntar a Juan José o Luis Fernando qué commit se subió y a qué hora |
| Computadora | De ______________________ (no programó ninguna de las partes probadas) |
| Sistema y navegador | Windows · Microsoft Edge |
| Cuentas de prueba | **A** y **B**, creadas para esta corrida; sus correos no aparecen en ninguna captura |
| Zips | Los 8 de `zips-aceptacion/` (anexo A de A05); solo se seleccionan desde la pestaña «Zip», nunca se descomprimen |
| Contexto de prueba | Contexto corto de `flores-evaluacion-ia-v1/` (SP3-A10.1) |
| Repositorio público para RF-04 | `https://github.com/________/________` |

---

## 2 · Orden en que se corren

El orden reutiliza lo que deja cada escenario (cuentas, proyectos, contexto) y deja para el final lo que borra datos o cambia la contraseña.

| # | Escenario | Por qué en este lugar |
|---|---|---|
| 1 | AC-S3-01, pasos 1–6 | Crea la cuenta **A** |
| 2 | AC-S3-02 | Crea `Prueba AC S3` |
| 3 | AC-S3-01, pasos 7–8 | Crea **B** y comprueba que no ve el proyecto de **A** |
| 4 | AC-S3-03 | Carga `zip_valido.zip` en `Prueba AC S3` |
| 5 | AC-S3-06 | Guarda el contexto (lo usa AC-S3-09) |
| 6 | AC-S3-05 | Crea `Prueba pegado` (lo borra AC-S3-07) |
| 7 | AC-S3-04 | Crea `Prueba GitHub` |
| 8 | AC-S3-10 a AC-S3-16 | Crea `Prueba rechazos` y sube los 7 zips hostiles |
| 9 | AC-S3-09 | Acepta y procesa con IA el contexto de `Prueba AC S3` |
| 10 | AC-S3-17 | Con la cuenta **B**, sin aceptación |
| 11 | AC-S3-07 | Borra `Prueba pegado`; **B** intenta abrir el proyecto de **A** |
| 12 | AC-S3-08 | Cambia la contraseña de **A** (al final para no afectar lo anterior) |

Captura: una por escenario, con la barra de dirección visible, guardada como `AC-S3-xx.png` (si hace falta más de una, `AC-S3-xx-b.png`). Antes de guardarla, revisar que no se vea ningún correo.

---

## 3 · Resultados

Valores: **Pasa** · **Falla** (se ejecutó y el resultado no coincide con lo esperado) · **No se pudo** (no fue posible ejecutarlo en la web desplegada; se indica la causa). La columna «Responsable» indica a quién corresponde la corrección, según las actividades del Sprint 3.

| Id | RF/RN | Escenario | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|
| AC-S3-01 | RF-01 | Registro e inicio de sesión (cuenta **A**) | **Falla** | La cuenta **A** se creó, llegó el correo de confirmación y el inicio de sesión se completó con éxito, mandándonos a /proyectos (capturas [AC-S3-01-1: Registro recibido](capturas-aceptacion-s3/AC-S3-01-1.jpeg) · [AC-S3-01-2: correo recibido](capturas-aceptacion-s3/AC-S3-01-2.jpeg) · [AC-S3-01-3: registro recibido](capturas-aceptacion-s3/AC-S3-01-3.jpeg)) | Diego (SP3-A16, pantalla de proyectos no integrada) |
| AC-S3-01 | RF-01 | Registro de la segunda cuenta (**B**) | **Falla** | Al registrar la cuenta **B**, la web muestra «No se pudo completar la solicitud» (captura AC-S3-01-c). La causa probable es el límite de envío de correos de Supabase. | Jorge (SP3-A06, cuentas) |
| AC-S3-02 | RF-02 | Crear proyecto | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) |
| AC-S3-03 | RF-03 | Cargar zip | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) |
| AC-S3-04 | RF-04 | Cargar desde GitHub | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) · Juan José (SP3-A02) |
| AC-S3-05 | RF-05 | Pegar código | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) |
| AC-S3-06 | RF-06 | Adjuntar contexto | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) |
| AC-S3-07 | RF-29 | Borrar proyecto | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) · Jorge (SP3-A06) |
| AC-S3-08 | RF-30 | Recuperar contraseña | **Falla** | La recuperación de contraseña desde `/recuperar` con la cuenta **A** no funcionó dentro del tiempo de la corrida. [Completar: qué se vio, por ejemplo «no llegó el correo» o el mensaje mostrado; captura AC-S3-08.] | Jorge (SP3-A06) |
| AC-S3-09 | RF-32 | Procesar contexto con IA | **No se pudo** | La pantalla de contexto (SP3-A09) no está integrada en la web desplegada. | Mauricio (SP3-A09) · Sergio (SP3-A07) |
| AC-S3-10 | A04 | Zip slip | **No se pudo** | La carga de zip no está disponible en la web desplegada (falta la pantalla `/proyectos`). | Diego (SP3-A16) |
| AC-S3-11 | A04 | Enlace simbólico | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-12 | A04 | Binario (byte nulo) | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-13 | A04 | Ejecutable `.exe` | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-14 | A04 | Más de 200 archivos | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-15 | A04 | Más de 5 MB | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-16 | A04 | Zip bomba | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-17 | RN-09 | Sin aceptación no consulta | **No se pudo** | La pantalla de contexto (SP3-A09) no está integrada en la web desplegada. | Mauricio (SP3-A09) · Luis Fernando (SP3-A08) |

Nota: la validación de zips (SP3-A04) sí está en `develop` y se comprobó con los 8 zips de prueba fuera de la web (ver `santiago-illoldi-aceptacion-s3.md`); lo que no se pudo comprobar es su funcionamiento desde la web desplegada.

---

## 4 · Detalle de las fallas

### AC-S3-01 · Registro e inicio de sesión

- **Paso en que falló:** 3 (inicio de sesión con la cuenta **A**) y 7 (registro de la cuenta **B**). Los pasos 4 a 6 y 8 no se pudieron ejecutar porque después de iniciar sesión no hay pantalla disponible.
- **Qué se esperaba:** al iniciar sesión, redirección a `/proyectos` con la lista de proyectos (vacía); registro de una segunda cuenta sin error.
- **Qué se observó:**
  - Paso 2 (`/registro`, 15:06): la cuenta **A** se creó; apareció «Registro recibido. Revisa tu correo para confirmar la cuenta; después podrás iniciar sesión.» y llegó el correo de confirmación.
  - Paso 3 (`/entrar`, 15:11): la web redirigió a `https://sentinels-web-phi.vercel.app/proyectos` y mostró «404 · This page could not be found.». La redirección confirma que la sesión se inició (sin sesión, la web regresa a `/entrar`); la falla corresponde a la página `/proyectos`, que pertenece a SP3-A16 y no está integrada en `develop`.
  - Paso 7 (`/registro`, cuenta **B**): la web mostró «No se pudo completar la solicitud». La causa probable es el límite de correos de confirmación por hora de Supabase.
- **Capturas:**

  AC-S3-01: registro recibido en `/registro` (correo y contraseña ocultos).

  ![AC-S3-01: registro recibido](capturas-aceptacion-s3/AC-S3-01.png)

  AC-S3-01-b: después de iniciar sesión, `/proyectos` responde 404.

  ![AC-S3-01-b: 404 en /proyectos](capturas-aceptacion-s3/AC-S3-01-b.png)

  AC-S3-01-c: error al registrar la cuenta **B**.

  ![AC-S3-01-c: error al registrar la segunda cuenta](capturas-aceptacion-s3/AC-S3-01-c.png)

- **Responsables:** Diego (SP3-A16) por la pantalla `/proyectos`; Jorge (SP3-A06) por el error de registro de la segunda cuenta.

### AC-S3-08 · Recuperar contraseña

- **Qué se esperaba:** que llegue al correo registrado un enlace de recuperación y que deje de funcionar después de usarse una vez (criterio de RF-30).
- **Qué se observó:** la recuperación no funcionó dentro del tiempo de la corrida. [Completar con lo que se vio y agregar la captura AC-S3-08.]
- **Responsable:** Jorge (SP3-A06).

---

## 5 · Resumen para la demo del martes

> En la web desplegada (https://sentinels-web-phi.vercel.app), desde una computadora distinta a la de quienes programaron cada parte, pasan **0 de 17** pruebas de aceptación del Sprint 3. Fallan 2: el inicio de sesión lleva a una página inexistente (`/proyectos`, 404) y no se pudo registrar una segunda cuenta (AC-S3-01), y la recuperación de contraseña no funcionó (AC-S3-08). Las otras 15 no se pudieron ejecutar porque las pantallas de proyectos (SP3-A16) y de contexto (SP3-A09) no están integradas ni desplegadas al 12 de octubre. Cada resultado está documentado con lo observado y su responsable.

| Grupo | Pasan | Fallan | No se pudo |
|---|---|---|---|
| Requerimientos funcionales (AC-S3-01 a 09) | 0/9 | 2 | 7 |
| Rechazos de A04 (AC-S3-10 a 16) | 0/7 | 0 | 7 |
| RN-09 (AC-S3-17) | 0/1 | 0 | 1 |
| **Total** | **0/17** | **2** | **15** |
