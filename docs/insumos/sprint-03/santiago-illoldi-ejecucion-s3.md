# SP3-A30 · Ejecución de las pruebas de aceptación sobre lo desplegado

- **Actividad:** SP3-A30 · Ejecutar las pruebas de aceptación sobre lo desplegado
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** lunes 12 de octubre de 2026, de 14:30 a 15:50 · entrega: lunes 12-oct 16:00
- **Archivo:** `docs/insumos/sprint-03/santiago-illoldi-ejecucion-s3.md`
- **Escenarios:** `docs/insumos/sprint-03/santiago-illoldi-aceptacion-s3.md` (SP3-A05), AC-S3-01 a AC-S3-17
- **Resultado:** ** 0 de 17 pasan** · 3 fallan · 14 no se pudieron



## 1 · Orden en que se corren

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


## 2 · Resultados

| Id | RF/RN | Escenario | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|
| AC-S3-01 | RF-01 | Registro e inicio de sesión (cuenta **A**) | **Falla** | La cuenta **A** se creó, llegó el correo de confirmación y el inicio de sesión se completó; sin embargo, la web redirige a `/proyectos` y muestra «404 · This page could not be found.» (capturas [AC-S3-01.png](capturas-aceptacion-s3/AC-S3-01.jpeg) · [AC-S3-01-b.jpeg](capturas-aceptacion-s3/AC-S3-01-b.jpeg)) | Diego (SP3-A16, pantalla de proyectos no integrada) |
| AC-S3-01 | RF-01 | Registro de la segunda cuenta (**B**) | **Falla** | Al registrar la cuenta **B**, la web muestra «No se pudo completar la solicitud» . La causa probable es el límite de envío de correos de Supabase. (captura [AC-S3-01-c.jpeg](capturas-aceptacion-s3/AC-S3-01-c.jpeg) )| Jorge (SP3-A06, cuentas) |
| AC-S3-02 | RF-02 | Crear proyecto | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) |
| AC-S3-03 | RF-03 | Cargar zip | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) |
| AC-S3-04 | RF-04 | Cargar desde GitHub | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) · Juan José (SP3-A02) |
| AC-S3-05 | RF-05 | Pegar código | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) |
| AC-S3-06 | RF-06 | Adjuntar contexto | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) |
| AC-S3-07 | RF-29 | Borrar proyecto | **No se pudo** | La web desplegada no tiene la pantalla `/proyectos`. | Diego (SP3-A16) · Jorge (SP3-A06) |
| AC-S3-08 | RF-30 | Recuperar contraseña | **Falla** | La recuperación de contraseña desde `/recuperar` con la cuenta **A** no funcionó, debido a que únicamente se borra lo ya escrito dentro del campo de correo electrónico al momento de presionar el botón enviar enlace. (capturas [AC-S3-08-a.png](capturas-aceptacion-s3/AC-S3-08-a.jpeg) · [AC-S3-08-b.jpeg](capturas-aceptacion-s3/AC-S3-08-b.jpeg))  | Jorge (SP3-A06) |
| AC-S3-09 | RF-32 | Procesar contexto con IA | **No se pudo** | La pantalla de contexto (SP3-A09) no está integrada en la web desplegada. | Mauricio (SP3-A09) · Sergio (SP3-A07) |
| AC-S3-10 | A04 | Zip slip | **No se pudo** | La carga de zip no está disponible en la web desplegada (falta la pantalla `/proyectos`). | Diego (SP3-A16) |
| AC-S3-11 | A04 | Enlace simbólico | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-12 | A04 | Binario (byte nulo) | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-13 | A04 | Ejecutable `.exe` | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-14 | A04 | Más de 200 archivos | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-15 | A04 | Más de 5 MB | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-16 | A04 | Zip bomba | **No se pudo** | Misma causa que AC-S3-10. | Diego (SP3-A16) |
| AC-S3-17 | RN-09 | Sin aceptación no consulta | **No se pudo** | La pantalla de contexto (SP3-A09) no está integrada en la web desplegada. | Mauricio (SP3-A09) · Luis Fernando (SP3-A08) |



## 3 · Resumen

> En la web desplegada, desde una computadora que no programó ninguna de las partes, pasan ** 0 de 17** pruebas de aceptación del Sprint 3: 0 de 9 requerimientos funcionales (RF-01 a RF-06, RF-29, RF-30, RF-32), 0 de 7 rechazos de archivos hostiles y 0 de 1 de la regla RN-09. Fallan 3 y no se pudieron correr 14.

