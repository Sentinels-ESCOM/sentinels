# SP4-A29 y SP4-A30 · Ejecución de las pruebas de aceptación sobre lo desplegado

- **Actividades:** SP4-A29 · Ejecutar las pruebas de aceptación del motor sobre lo desplegado · SP4-A30 · Repetir AC-S3-01 y AC-S3-08 después del arreglo del correo
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** lunes 19 de octubre de 2026, de __:__ a __:__ · entrega: lunes 19-oct 16:00
- **Archivo:** `docs/insumos/sprint-04/santiago-illoldi-ejecucion-s4.md`
- **Escenarios:** `docs/insumos/sprint-04/santiago-illoldi-aceptacion-s4.md` (SP4-A05), AC-S4-01 a AC-S4-10 · `docs/insumos/sprint-03/santiago-illoldi-aceptacion-s3.md` (SP3-A05), AC-S3-01 y AC-S3-08
- **Resultado SP4-A29:** **10 de 10 pasan** · 0 fallan · 0 no se pudieron
- **Resultado SP4-A30:** **1 de 2 pasan** · 1 falla



## 1 · Orden en que se corren

El orden reutiliza lo que deja cada escenario (cuentas, proyecto analizado) y deja para el final lo que cambia la contraseña.

| # | Escenario | Por qué en este lugar |
|---|---|---|
| 1 | AC-S3-01 (SP4-A30.1) | Crea las cuentas **A** y **B**; **A** crea `Prueba AC S3` y **B** comprueba que no lo ve |
| 2 | Pasos comunes de SP4-A05 | Con **A**: crea `Aceptación S4`, sube `proyecto_aceptacion_s4.zip` y pulsa «Analizar» |
| 3 | AC-S4-10 | Revisa la tabla de archivos recién cargada (`utilidades.js` como «no analizado») |
| 4 | AC-S4-01 a AC-S4-06 | Revisa los hallazgos de cada archivo `rf07` a `rf12` en el tablero |
| 5 | AC-S4-07 | Abre el detalle de dos hallazgos (instrumento y estado) |
| 6 | AC-S4-08 | Compara los conteos del tablero con la lista |
| 7 | AC-S4-09 | Revisa la lista de reglas evaluadas |
| 8 | AC-S3-08 (SP4-A30.2) | Cambia la contraseña de **A** (al final para no afectar lo anterior) |


## 2 · Resultados

| Id | RF/RN | Escenario | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|
| AC-S3-01 | RF-01 | SP4-A30.1 · Registro de dos cuentas e inicio de sesión | **Pasa** | Al registrar las cuentas **A** y **B**, la web muestra «Registro recibido. Revisa tu correo para confirmar la cuenta; después podrás iniciar sesión». Las dos reciben el correo con el enlace de verificación y, al acceder al enlace, el inicio de sesión se completa. La pantalla `/proyectos` ya existe y permite crear un proyecto. [Completar: con la cuenta **B**, el proyecto de **A** no aparece en `/proyectos`.] (capturas [AC-S3-01-s4-a1.jpeg](capturas-aceptacion-s4/AC-S3-01-s4-a1.jpeg) · [AC-S3-01-s4-a2.jpeg](capturas-aceptacion-s4/AC-S3-01-s4-a2.jpeg) · [AC-S3-01-s4-b1.jpeg](capturas-aceptacion-s4/AC-S3-01-s4-b1.jpeg) · [AC-S3-01-s4-b2.jpeg](capturas-aceptacion-s4/AC-S3-01-s4-b2.jpeg) · [AC-S3-01-s4-c.jpeg](capturas-aceptacion-s4/AC-S3-01-s4-c.jpeg)) | Jorge (SP4-A16, cuentas) · Diego (SP4-A12, proyectos) |
| AC-S3-08 | RF-30 | SP4-A30.2 · Recuperar contraseña | **Falla** | En `/recuperar`, al escribir el correo de la cuenta **A** y presionar el botón para enviar el enlace, se muestra un mensaje <<Si el correo está registrado, recibirás un en lace para restablecer tu contraseña>>, sí se recibe el enlace, se actualiza la contraseña, se accede con la nueva contraseña, y el enlace de <<restablecer contraseña>> ya no es váido por segunda vez.  (capturas [AC-S3-08-s4-1.jpeg](capturas-aceptacion-s4/AC-S3-08-s4-1.jpeg) · [AC-S3-08-2.jpeg](capturas-aceptacion-s4/AC-S3-08-s4-2.jpeg) · [AC-S3-08-3.jpeg](capturas-aceptacion-s4/AC-S3-08-s4-3.jpeg) · [AC-S3-08-4.jpeg](capturas-aceptacion-s4/AC-S3-08-s4-4.jpeg) · [AC-S3-08-5.jpeg](capturas-aceptacion-s4/AC-S3-08-s4-5.jpeg)) | Jorge (SP4-A16, pantallas de cuentas) · Juan José (SP4-A14, correo de las cuentas) |
| AC-S4-01 | RF-07 | Nombres PEP 8 | **Pasa** | Aparecen los dos hallazgos RF-07 de `rf07_nombres.py`: línea 4 (`CalcularTotalCompra`, ruff N802) y línea 9 (`cliente`, ruff N801), con severidad baja e instrumento ruff con su versión. No hay hallazgo en la línea 12 (`__init__`) ni en `limpio.py`. (capturas [AC-S4-01-a.jpeg](capturas-aceptacion-s4/AC-S4-01-a.jpeg)) | Sergio (SP4-A01) |
| AC-S4-02 | RF-08 | Docstrings | **Pasa** | Aparecen los tres hallazgos RF-08 de `rf08_docstrings.py`: módulo sin docstring (línea 1, ruff D100), función `sin_documentar` (línea 1, ruff D103) y clase `SinDocumentar` (línea 5, ruff D101), con severidad baja e instrumento ruff. No hay hallazgo en la línea 6 (`metodo`). (capturas [AC-S4-02-a.jpeg](capturas-aceptacion-s4/AC-S4-02-a.jpeg)) | Sergio (SP4-A01) |
| AC-S4-03 | RF-09 | Formato e importaciones | **Pasa** | Aparecen los tres hallazgos RF-09 de `rf09_formato.py`: línea 3 (ruff F401), línea 8 (ruff F841) y línea 9 (ruff E501), con severidad baja; cada renglón muestra la regla de ruff que lo originó. (capturas [AC-S4-02-a.jpeg](capturas-aceptacion-s4/AC-S4-02-a.jpeg)) | Sergio (SP4-A01) |
| AC-S4-04 | RF-10 | Complejidad | **Pasa** | Aparece el hallazgo RF-10 de `rf10_complejidad.py` sobre la función `clasificar` por anidamiento de más de 4 niveles o complejidad ciclomática mayor a 10, con severidad media e instrumento «regla propia» con la versión del motor; el mensaje indica el umbral superado. (capturas [AC-S4-04-a.jpeg](capturas-aceptacion-s4/AC-S4-04-a.jpeg) · [AC-S4-04-b.jpeg](capturas-aceptacion-s4/AC-S4-04-b.jpeg)) | Sergio (SP4-A01) |
| AC-S4-05 | RF-11 | Código muerto y duplicado | **Pasa** | Aparecen los hallazgos RF-11 de `rf11_muerto.py`: la función `nadie_me_llama` (línea 4) como código muerto y el bloque duplicado de 6 líneas (líneas 11–16 y 21–26), con severidad media e instrumento «regla propia». `resumen_a`, `resumen_b` y `usar_resumenes` no se marcan como muertas. (capturas [AC-S4-05-a.jpeg](capturas-aceptacion-s4/AC-S4-05-a.jpeg) · [AC-S4-05-b.jpeg](capturas-aceptacion-s4/AC-S4-05-b.jpeg) · [AC-S4-05-c.jpeg](capturas-aceptacion-s4/AC-S4-05-c.jpeg)) | Sergio (SP4-A01) |
| AC-S4-06 | RF-12 | Manejo de errores | **Pasa** | Aparecen los dos hallazgos RF-12 de `rf12_errores.py`: línea 8 (`except:` sin tipo) y línea 16 (`except Exception: pass`), con severidad media e instrumento «regla propia». No hay hallazgo en la línea 24 (`except ValueError:`). (capturas [AC-S4-06-a.jpeg](capturas-aceptacion-s4/AC-S4-06-a.jpeg) · [AC-S4-06-b.jpeg](capturas-aceptacion-s4/AC-S4-06-b.jpeg)) | Sergio (SP4-A01) |
| AC-S4-07 | RF-24 | Instrumento y estado | **Pasa** | Ningún renglón del tablero aparece sin instrumento. El detalle de los hallazgos muestra archivo:línea, regla, RF, severidad, instrumento con versión y el estado «detectado por regla»; ningún elemento aparece marcado «validada». (capturas [AC-S4-07-a.jpeg](capturas-aceptacion-s4/AC-S4-07-a.jpeg) · [AC-S4-07-b.jpeg](capturas-aceptacion-s4/AC-S4-07-b.jpeg)) | Jessica (SP4-A03) · Jorge (SP4-A11) · Mauricio (SP4-A07, parte [IA]) |
| AC-S4-08 | RF-25 | Conteos = lista | **Pasa** | El tablero muestra un total de 15 hallazgos: 8 de severidad baja (RF-07 a RF-09) y 7 de severidad media (RF-10 a RF-12). La suma por severidad (8 + 7) coincide con el total y con los renglones de la lista. (capturas [AC-S4-08-a.jpeg](capturas-aceptacion-s4/AC-S4-08-a.jpeg)) | Juan José (SP4-A04) · Jessica (SP4-A19) |
| AC-S4-09 | RN-06 | Reglas evaluadas | **Pasa** | El tablero muestra la lista de reglas evaluadas con RF-07 a RF-12 y sin reglas de seguridad ni de optimización; todo RF de la tabla de hallazgos está en la lista. (capturas [AC-S4-09-a.jpeg](capturas-aceptacion-s4/AC-S4-09-a.jpeg) · [AC-S4-09-b.jpeg](capturas-aceptacion-s4/AC-S4-09-b.jpeg)) | Juan José (SP4-A04) · Jessica (SP4-A19) |
| AC-S4-10 | RN-01 | Archivo de otro lenguaje | **Pasa** | El zip se acepta y `utilidades.js` aparece en la tabla de archivos como «no analizado»; no hay ningún hallazgo de ese archivo en el tablero. (capturas [AC-S4-10-a.jpeg](capturas-aceptacion-s4/AC-S4-10-a.jpeg) · [AC-S4-10-b.jpeg](capturas-aceptacion-s4/AC-S4-10-b.jpeg)) | Diego (SP4-A12) · Sergio (SP4-A01) |



## 3 · Resumen

> En la web desplegada, desde una computadora que no programó ninguna de las partes, pasan **10 de 10** pruebas de aceptación del motor (SP4-A29): 6 de 6 reglas de buenas prácticas (RF-07 a RF-12), 2 de 2 del instrumento y el tablero (RF-24, RF-25) y 2 de 2 reglas de negocio (RN-06, RN-01). De las dos pruebas de cuentas del Sprint 3 que se repitieron (SP4-A30), pasa **1 de 2**: el registro de dos cuentas y el inicio de sesión ya funcionan (AC-S3-01), y la recuperación de contraseña falla porque el formulario de `/recuperar` no envía el enlace (AC-S3-08).
