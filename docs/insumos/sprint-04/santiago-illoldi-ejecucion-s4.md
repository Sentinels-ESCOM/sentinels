# SP4-A29 y SP4-A30 · Ejecución de las pruebas de aceptación sobre lo desplegado

- **Actividades:** SP4-A29 · Ejecutar las pruebas de aceptación del motor sobre lo desplegado (M, 2 puntos) · SP4-A30 · Repetir AC-S3-01 y AC-S3-08 después del arreglo del correo (S, 1 punto)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** SP4-A30 el sábado 17 de octubre de 2026 · SP4-A29 el 17 de octubre de 2026 · entrega: lunes 19-oct 16:00
- **Archivo:** `docs/insumos/sprint-04/santiago-illoldi-ejecucion-s4.md`
- **Escenarios:** `santiago-illoldi-aceptacion-s4.md` (SP4-A05, AC-S4-01 a 10) y `docs/insumos/sprint-03/santiago-illoldi-aceptacion-s3.md` (AC-S3-01 y AC-S3-08)
- **Resultado A29:** **__ de 10 pasan** · __ fallan · __ no se pudieron
- **Resultado A30:** **1 de 2 pasan** · AC-S3-01 falla (registro de las dos cuentas corregido; `/proyectos` sigue respondiendo 404) · AC-S3-08 pasa

 
## 1 · Datos de la corrida

| Dato | Valor |
|---|---|
| Web desplegada (Vercel) | https://sentinels-web-phi.vercel.app |
| API (Render) | https://sentinels-gaa7.onrender.com · `/health` respondió: X sí ☐ no |
| Versión probada | Commit desplegado en Vercel: `` · en Render: `_______` |
| Aviso del correo arreglado (SP4-A14) | Juan José avisó el __-oct a las __:__ |
| Computadora | De Santiago Illoldi Francisco Javier (no programó el motor, los endpoints, el tablero, el detalle ni las cuentas) |
| Sistema y navegador | Windows 11 · Microsoft Edge |
| Cuentas de prueba | **A** y **B** |
| Archivo de prueba | `proyecto_aceptacion_s4.zip` (anexo A de A05) |

Orden: primero A30 (deja creadas las cuentas **A** y **B**), después los pasos comunes de A05 con la cuenta **A** y luego AC-S4-01 a 10. AC-S3-08 se hace al final de A30 porque cambia la contraseña de **A**; para A29 se usa la contraseña nueva.

Antes de cada captura: la contraseña oculta (sin el ícono del ojo activado) y el correo tapado o fuera de la imagen.

---

## 2 · SP4-A30 · Repetición de AC-S3-01 y AC-S3-08

Contexto: en el Sprint 3 la segunda cuenta no se pudo registrar («No se pudo completar la solicitud») y la recuperación de contraseña falló, porque el correo de fábrica de Supabase solo envía 2 correos por hora y la dirección de Vercel no estaba permitida (guía del Sprint 4, sección 1.3). Se repiten después de que Juan José conectó el Gmail del equipo (SP4-A14).

| Id | Qué se comprueba | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|
| AC-S3-01 | Se registran las cuentas **A** y **B**; al entrar, la web llega a `/proyectos`; **B** no ve el proyecto de **A** | **Falla** | Las dos cuentas se registran y a cada una le llega el correo de confirmación: el error del Sprint 3 («No se pudo completar la solicitud») ya no aparece. Al iniciar sesión con cualquiera de las dos, la web redirige a `/proyectos`, que sigue respondiendo 404. Los pasos de crear un proyecto con **A** y comprobar que **B** no lo ve no se pudieron ejecutar. | Diego (SP4-A12, pantallas de proyectos sin desplegar) |
| AC-S3-08 | El enlace del correo abre la web desplegada; la contraseña nueva sirve; el mismo enlace no sirve una segunda vez | **Pasa** | La web confirma el envío del enlace; el correo llega; el enlace abre la web y permite cambiar la contraseña con mensaje de confirmación; el inicio de sesión con la contraseña nueva funciona; al abrir de nuevo el mismo enlace, la web indica que ya expiró. Después de entrar, la web llega a `/proyectos` con 404, que corresponde a AC-S3-01 y no a este escenario. | — |

### Detalle de AC-S3-01 (SP4-A30.1)

- **Qué se esperaba:** registro de las cuentas **A** y **B** con su confirmación por correo; al entrar, llegar a `/proyectos` con la lista; con **B**, no ver el proyecto de **A** ni poder abrirlo por su dirección.
- **Qué se observó:**
  - Registro de **A**: aparece «Registro recibido…» y llega el correo de confirmación. **Pasa.**
  - Registro de **B**: mismo resultado que **A**. **Pasa.** Esto confirma la corrección del correo de las cuentas (SP4-A14).
  - Inicio de sesión con **A** y con **B**: la sesión se inicia, pero `/proyectos` responde «404 · This page could not be found.». **Falla.**
  - Crear `Prueba AC S3` con **A** y comprobar que **B** no lo ve: **no se pudo ejecutar** por la falta de la pantalla `/proyectos`.
- **Responsable:** Diego (SP4-A12, arrastre de SP3-A16).
- **Capturas** (correos ocultos):

  ![AC-S3-01-s4-a1: registro de la cuenta A recibido](capturas-aceptacion-s4/AC-S3-01-s4-a1.jpeg)

  ![AC-S3-01-s4-a2: correo de confirmación de la cuenta A](capturas-aceptacion-s4/AC-S3-01-s4-a2.jpeg)

  ![AC-S3-01-s4-a3: /proyectos con 404 después de entrar con A](capturas-aceptacion-s4/AC-S3-01-s4-a3.jpeg)

  ![AC-S3-01-s4-b1: registro de la cuenta B recibido](capturas-aceptacion-s4/AC-S3-01-s4-b1.jpeg)

  ![AC-S3-01-s4-b2: correo de confirmación de la cuenta B](capturas-aceptacion-s4/AC-S3-01-s4-b2.jpeg)

  ![AC-S3-01-s4-b3: /proyectos con 404 después de entrar con B](capturas-aceptacion-s4/AC-S3-01-s4-b3.jpeg)

### Detalle de AC-S3-08 (SP4-A30.2)

- **Qué se esperaba:** «Llega un enlace al correo registrado; el enlace deja de funcionar después de usarse una vez» (criterio de RF-30), y el enlace abre la web desplegada, no `localhost`.
- **Qué se observó:**
  1. `/recuperar` confirma que se envió el correo con el enlace.
  2. El correo llega con el enlace.
  3. El enlace abre la web desplegada; se escribe la contraseña nueva y aparece el mensaje que confirma el cambio.
  4. El inicio de sesión con la contraseña nueva funciona y lleva a `/proyectos` (404 por SP4-A12, fuera de este escenario).
  5. Al abrir otra vez el mismo enlace, la web indica que ya expiró.
- **Capturas** (correos ocultos):

  ![AC-S3-08-s4-1: aviso de correo enviado](capturas-aceptacion-s4/AC-S3-08-s4-1.jpeg)

  ![AC-S3-08-s4-2: correo con el enlace de recuperación](capturas-aceptacion-s4/AC-S3-08-s4-2.jpeg)

  ![AC-S3-08-s4-3: contraseña cambiada con mensaje de confirmación](capturas-aceptacion-s4/AC-S3-08-s4-3.jpeg)

  ![AC-S3-08-s4-4: inicio de sesión con la contraseña nueva](capturas-aceptacion-s4/AC-S3-08-s4-4.jpeg)

  ![AC-S3-08-s4-5: el mismo enlace ya expiró](capturas-aceptacion-s4/AC-S3-08-s4-5.jpeg)

Pasos de AC-S3-01: registrar **A** y confirmar el correo → entrar con **A** y crear el proyecto `Prueba AC S3` → salir → registrar **B** y confirmar → entrar con **B** y revisar `/proyectos` → abrir con **B** la dirección `/proyectos/[id]` del proyecto de **A** (debe decir «No encontramos ese proyecto.»).

Pasos de AC-S3-08: salir → `/recuperar` con el correo de **A** → abrir el enlace del correo y tomar la captura con la barra de direcciones → escribir la contraseña nueva → entrar con ella → abrir otra vez el mismo enlace y tomar la segunda captura.
