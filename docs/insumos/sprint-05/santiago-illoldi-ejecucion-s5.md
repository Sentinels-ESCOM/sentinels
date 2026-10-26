# SP5-A29 y SP5-A30 · Ejecución de las pruebas de aceptación sobre lo desplegado

- **Actividades:** SP5-A29 · Ejecutar las pruebas de aceptación del motor de seguridad y del tablero por tipo sobre lo desplegado · SP5-A30 · Arrastre de SP4-A30.1: la cuenta B no ve el proyecto de A
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** domingo 25 de octubre de 2026 (fecha del análisis en la lista de proyectos; entregado por WhatsApp a las 21:22) · entrega: lunes 26-oct 16:00
- **Archivo:** `docs/insumos/sprint-05/santiago-illoldi-ejecucion-s5.md`
- **Escenarios:** `docs/insumos/sprint-05/santiago-illoldi-aceptacion-s5.md` (SP5-A16), AC-S5-01 a AC-S5-07 · `docs/insumos/sprint-03/santiago-illoldi-aceptacion-s3.md` (SP3-A05), AC-S3-01
- **Resultado SP5-A29:** **3 de 7 pasan** · 4 fallan · 0 no se pudieron
- **Resultado SP5-A30:** AC-S3-01 con dos navegadores: **1 de 1 pasa** · 0 fallan · 0 no se pudieron



## 1 · Orden en que se corren

El orden reutiliza lo que deja cada escenario (cuentas, proyecto analizado) y deja para el final la conexión con GitHub, que es independiente del análisis.

| # | Escenario | Por qué en este lugar |
|---|---|---|
| 1 | AC-S3-01 (SP5-A30) | Con dos navegadores distintos (por ejemplo Chrome con la cuenta **A** y Edge o una ventana privada con la cuenta **B**), para que no se mezclen las sesiones. **A** usa su proyecto `Aceptación S5`; **B** comprueba que no lo ve |
| 2 | Pasos comunes de SP5-A16 | Con **A**: crea `Aceptación S5`, sube `proyecto_aceptacion_s5.zip` y pulsa «Analizar» |
| 3 | AC-S5-06 | Revisa primero los conteos por tipo y el filtro, con el tablero recién cargado |
| 4 | AC-S5-01, AC-S5-02, AC-S5-03 y AC-S5-05 | Revisa los hallazgos de cada archivo `rf13` a `rf16` con el filtro «Seguridad» |
| 5 | AC-S5-04 | Busca los secretos completos en el tablero y en el detalle |
| 6 | AC-S5-07 | Con **A**, en un proyecto nuevo, conecta GitHub y carga el repositorio privado de prueba |

Cada captura se toma **antes** de escribir el resultado (SP5-A29.1), con la barra de direcciones visible y sin correos ni contraseñas. Para SP5-A30, una captura de la lista de cada navegador.


## 2 · Resultados

| Id | RF/RN | Escenario | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|
| AC-S3-01 | RF-01 | SP5-A30 · La cuenta B no ve el proyecto de A (dos navegadores) | **Pasa** | Con la cuenta **A** en Edge y la cuenta **B** en Chrome, cada una con su propia sesión: la lista de `/proyectos` de **A** muestra `Aceptación S5` y la de **B** no lo muestra. Al abrir con **B** la dirección del proyecto de **A**, la web responde «Este proyecto no existe o no es tuyo.» y no deja verlo. La falla del botón «Atrás» en un mismo navegador se registra aparte como FC-01. (capturas [AC-S3-01-s5-a.jpeg](capturas-aceptacion-s5/AC-S3-01-s5-a.jpeg) · [AC-S3-01-s5-b.jpeg](capturas-aceptacion-s5/AC-S3-01-s5-b.jpeg) · [AC-S3-01-s5-c.jpeg](capturas-aceptacion-s5/AC-S3-01-s5-c.jpeg)) | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| AC-S5-01 | RF-13 | Inyección de código | **Falla** | Aparecen 2 de los 3 hallazgos RF-13 esperados: rf13_inyeccion.py:10 (eval sobre input()) y :20 (subprocess con shell=True sobre sys.argv), los dos con severidad crítica. Falta rf13_inyeccion.py:15: os.system("ls " + carpeta), donde carpeta es un parámetro de la función, caso que SP5-A01 indica marcar. El caso frontera eval("1 + 1") (l. 25) no se marca, como se esperaba. (capturas [AC-S5-01.jpeg](capturas-aceptacion-s5/AC-S5-01.jpeg)) | Sergio (SP5-A01) |
| AC-S5-02 | RF-14 | Inyección SQL | **Pasa** | Aparecen tres hallazgos RF-14 de tipo «Seguridad» en `rf14_sql.py`: línea 6 (consulta armada con `+`), línea 11 (con f-string) y línea 16 (con `%`), con severidad crítica o alta. No aparece hallazgo en la línea 21 (`execute` con parámetros, caso frontera). (capturas [AC-S5-02.jpeg](capturas-aceptacion-s5/AC-S5-02.jpeg)) | Sergio (SP5-A01) |
| AC-S5-03 | RF-15 | Secretos | **Pasa** | Aparecen cuatro hallazgos RF-15 de tipo «Seguridad» en `rf15_secretos.py`: línea 5 (token `ghp_…`, por patrón), línea 6 (llave `AKIA…`, por patrón), línea 7 (`password = "…"`, por patrón) y línea 8 (clave de aspecto aleatorio, por entropía), con severidad crítica o alta. No aparecen hallazgos en la línea 10 (`os.environ.get(...)`) ni en la línea 11 (cadena larga que no es secreto). (capturas [AC-S5-03.jpeg](capturas-aceptacion-s5/AC-S5-03.jpeg)) | Sergio (SP5-A02) |
| AC-S5-04 | RF-15 | Secreto enmascarado | **Pasa** | Pasos 1 y 2: cada secreto aparece enmascarado (por ejemplo `ghp_****…00`), con a lo más unos pocos caracteres visibles. Paso 3: la búsqueda de cada valor completo da **0 coincidencias** en las dos páginas. (capturas [AC-S5-04-a.jpeg](capturas-aceptacion-s5/AC-S5-04-a.jpeg) · [AC-S5-04-b.jpeg](capturas-aceptacion-s5/AC-S5-04-b.jpeg) · [AC-S5-04-c.jpeg](capturas-aceptacion-s5/AC-S5-04-c.jpeg) · [AC-S5-04-d.jpeg](capturas-aceptacion-s5/AC-S5-04-d.jpeg) · [AC-S5-04-e.jpeg](capturas-aceptacion-s5/AC-S5-04-e.jpeg)) | Sergio (SP5-A02) · Juan José (SP5-A05, tablero) · Jorge (SP5-A08, detalle) |
| AC-S5-05 | RF-16 | Deserialización y funciones inseguras | **Falla** | Aparecen 3 de los 4 hallazgos RF-16 esperados en `rf16_inseguro.py`, todos de tipo «Seguridad» con severidad alta y su regla de origen: línea 13 (`pickle.loads`, regla propia pickle-dato-externo), línea 18 (`yaml.load` sin Loader, regla propia yaml-load-sin-loader) y línea 23 (`hashlib.md5` para contraseña, regla propia hash-debil-contrasena). Falta la línea 28 (`random.choice` para generar un token): el panel «Por regla» no muestra ninguna regla de `random`, aunque SP5-A01.4 pide marcar «random para tokens». El caso frontera `yaml.safe_load` (línea 33) no se marca, como se esperaba. (capturas [AC-S5-05-a.jpeg](capturas-aceptacion-s5/AC-S5-05-a.jpeg)) | Sergio (SP5-A01) |
| AC-S5-06 | RF-25 | Conteos por tipo = lista | **Falla** | Los números no coinciden con los esperados: Seguridad = 12 (se esperaban 14) y Buenas prácticas = 4 (se esperaban 0). Sí se cumple el criterio de RF-25: los conteos coinciden con la lista (total = 16 hallazgos y 16 renglones; Buenas prácticas 4 + Seguridad 12 = 16; por RF de seguridad 2 + 3 + 4 + 3 = 12), y cada renglón muestra su tipo y su mensaje. Causas de la diferencia: en Seguridad faltan `rf13_inyeccion.py:15` y `rf16_inseguro.py:28` (ver AC-S5-01 y AC-S5-05); en Buenas prácticas aparecen 3 hallazgos ruff E501 (`limpio.py:18`, `rf15_secretos.py:11` y `:16`) porque el motor desplegado usa un límite de línea de 88 caracteres en lugar de los 99 de SP4-A01, y 1 hallazgo RF-07 en `rf15_secretos.py:7` (constante `password` en minúsculas), que es correcto y no se había previsto en el resultado esperado. (capturas [AC-S5-06-a.jpeg](capturas-aceptacion-s5/AC-S5-06-a.jpeg)) | Juan José (SP5-A05) · Jessica (SP5-A36, campo `eje`) |
| AC-S5-07 | RF-04 | GitHub con cuenta: repositorio privado autorizado | **Falla** | Pasos 1 y 2: «Conectar GitHub» abre la autorización de GitHub y se autoriza solo el repositorio privado de prueba. Paso 3: de regreso en la web, la pestaña «Repositorio GitHub» no muestra la lista de repositorios; aparece el aviso «No se pudo consultar GitHub: La conexión con GitHub no está configurada en el servidor.» con el botón «Reintentar». El mensaje está en español y no muestra una lista vieja; la carga por URL pública sigue disponible. Los pasos 4 a 6 (cargar el repositorio privado y comprobar que el token no aparece) no se pudieron ejecutar. (capturas [AC-S5-07-a.jpeg](capturas-aceptacion-s5/AC-S5-07-a.jpeg) · [AC-S5-07-b.jpeg](capturas-aceptacion-s5/AC-S5-07-b.jpeg) · [AC-S5-07-c.jpeg](capturas-aceptacion-s5/AC-S5-07-c.jpeg) · [AC-S5-07-d.jpeg](capturas-aceptacion-s5/AC-S5-07-d.jpeg) · [AC-S5-07-e.jpeg](capturas-aceptacion-s5/AC-S5-07-e.jpeg) · [AC-S5-07-f.jpeg](capturas-aceptacion-s5/AC-S5-07-f.jpeg) · [AC-S5-07-g.jpeg](capturas-aceptacion-s5/AC-S5-07-g.jpeg) · [AC-S5-07-h.jpeg](capturas-aceptacion-s5/AC-S5-07-h.jpeg) · [AC-S5-07-i.jpeg](capturas-aceptacion-s5/AC-S5-07-i.jpeg))  | Luis Fernando (configuración de la app de GitHub en Render) · Juan José (SP5-A10, API) · Diego (SP5-A11, pantalla) |


### Falla conocida · El botón «Atrás» muestra la página de la otra cuenta

| Id | RF/RN | Escenario | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|
| FC-01 | RF-01 (RN-05) | «Atrás» del navegador después de cambiar de cuenta | **Falla conocida** | En un mismo navegador, después de cerrar la sesión de **A** y entrar con **B**, abrir la dirección de un proyecto de **A** muestra correctamente «No encontramos ese proyecto.». Pero al presionar «Atrás», el navegador vuelve a mostrar la página que tenía guardada de la cuenta **A**. No es que el servidor entregue datos de **A** a **B**: es la copia que el navegador guardó de la sesión anterior. Reportada el viernes 23-oct; evidencia: el video enviado ese día. Registrada para el Sprint 6 (PR #221). | Jorge (Sprint 6, PR #221) |

Esta falla no cambia el resultado de AC-S3-01: con sesiones separadas, la cuenta **B** no ve el proyecto de **A**.



## 3 · Resumen

> En la web desplegada, desde una computadora que no programó ninguna de las partes, pasan **3 de 7** pruebas de aceptación del Sprint 5 (SP5-A29): 3 de 5 del motor de seguridad (RF-13 a RF-16, incluido el enmascarado de secretos), 0 de 1 del tablero por tipo (RF-25) y 0 de 1 de GitHub con cuenta (RF-04). Fallan 4 y no se pudieron correr 0. La prueba con dos cuentas en dos navegadores (SP5-A30): **pasa**. Queda registrada una falla conocida: el botón «Atrás» muestra la página guardada de la cuenta anterior (FC-01, Jorge, Sprint 6, PR #221).



---
*Completado por el coordinador el 26-oct (S022), por indicación del líder: hora/fecha de ejecución, resumen de §3, navegadores y nombre del proyecto según las capturas, columna de responsables duplicada y correo tapado en AC-S3-01-s5-c. Los resultados y las capturas son de Francisco.*
