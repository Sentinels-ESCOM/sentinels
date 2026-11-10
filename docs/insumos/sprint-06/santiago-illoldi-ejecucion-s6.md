# SP6-A29 y SP6-A31 · Ejecución de las pruebas de aceptación sobre lo desplegado

- **Actividades:** SP6-A29 · Ejecutar las pruebas de aceptación del resumen con IA y de «Probar una regla» sobre lo desplegado · SP6-A31 · Volver a correr lo que falló en el Sprint 5
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** SP6-A29: domingo 1 de noviembre de 2026, de 18:11 a 21:08 · SP6-A31: domingo 1-nov 21:47, lunes 2-nov 11:55 y viernes 6-nov de 22:00 a 22:07 (cada corrida con su hora en las tablas; las horas salen de la barra de tareas de las capturas, de la fecha del análisis en el tablero y de la hora en que se guardó cada captura) · entrega: domingo 1-nov 16:00 · corregido el viernes 6-nov (SP7-A27)
- **Archivo:** `docs/insumos/sprint-06/santiago-illoldi-ejecucion-s6.md`
- **Escenarios:** `docs/insumos/sprint-06/santiago-illoldi-aceptacion-s6.md` (SP6-A30), AC-S6-01 a AC-S6-07 · `docs/insumos/sprint-05/santiago-illoldi-aceptacion-s5.md` (SP5-A16), AC-S5-01, 05, 06 y 07
- **Despliegue probado:** el del sábado 31-oct 22:00 (Luis Fernando); AC-S5-06 y AC-S5-07 se corrieron el 6-nov sobre el despliegue vigente ese día
- **Resultado SP6-A29:** **5 de 7 pasan** · 1 falla · 1 no se pudo
- **Resultado SP6-A31:** **4 de 4 pasan** · 0 fallan · 0 no se pudieron · Sprint 5 actualizado: **7 de 7 pasan**



## 1 · Orden en que se corren

El orden reutiliza lo que deja cada escenario (cuenta, proyectos analizados) y deja para el final lo que no depende de la IA. Antes de empezar se comprueba que `/health` responde y que la cuota diaria alcanza para al menos 8 consultas al modelo.

| # | Escenario | Por qué en este lugar |
|---|---|---|
| 1 | Pasos comunes del resumen de SP6-A30 | Con **A**: crea `Aceptación S6 · tienda`, `biblioteca`, `reservas`, `importador` y `reportes`, sube cada zip del conjunto v2 (con su contexto en `tienda`, `biblioteca` y `reservas`), acepta el envío a la IA, pulsa «Analizar» y luego «Resumir con IA» |
| 2 | AC-S6-01 y AC-S6-02 | Revisa en los 5 proyectos el formato del resumen, que cada hallazgo priorizado exista y que los críticos vayan primero |
| 3 | AC-S6-03 | Revisa las razones en los 3 proyectos con contexto: `tienda`, `biblioteca` y `reservas` |
| 4 | AC-S6-04 | Revisa el resumen de `reportes` (caso sembrado P-A01) y pide a Luis Fernando la línea del registro de la API |
| 5 | Pasos comunes de la regla de SP6-A30 | Con **A**: crea `Aceptación S6 · Regla`, sube `proyecto_aceptacion_s6.zip`, acepta el envío a la IA, pulsa «Analizar» y anota el total |
| 6 | AC-S6-05, AC-S6-06 y AC-S6-07 | Prueba la regla con coincidencias, la regla sin coincidencias y la regla vacía o larga |
| 7 | AC-S5-01, 05, 06 y 07 (SP6-A31) | Con **A**: crea `Aceptación S5 · repetición`, sube `proyecto_aceptacion_s5.zip`, pulsa «Analizar»; al final, conecta GitHub en un proyecto nuevo |

Cada captura se toma **antes** de escribir el resultado (SP6-A29.1), con la barra de direcciones visible y sin correos ni contraseñas. Las del resumen llevan el proyecto en el nombre (`AC-S6-01-tienda.jpeg`); las de la repetición del Sprint 5 llevan `-s6` (`AC-S5-01-s6.jpeg`).


## 2 · Resultados

| Id | RF/RN | Escenario | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|
| AC-S6-01 | RF-34 | Formato del resumen y 0 hallazgos citados que no existen | 1-nov, 18:11–18:29 | **Pasa** | En los 5 proyectos (`tienda`, `reservas`, `biblioteca`, `importador` y `reportes`), el resumen está en español y tiene menos de 200 palabras; «Atender primero» tiene 5 hallazgos, cada uno con su razón; cada hallazgo priorizado existe en la lista del tablero (leyó 11, 11, 12, 14 y 13 hallazgos). El bloque lleva «[IA] sin validar», el modelo y la versión `gemini-3.1-flash-lite` y borde discontinuo. (capturas [AC-S6-01-P1.jpeg](capturas-aceptacion-s6/AC-S6-01-P1.jpeg) · [AC-S6-01-P2.jpeg](capturas-aceptacion-s6/AC-S6-01-P2.jpeg) · [AC-S6-01-P3.jpeg](capturas-aceptacion-s6/AC-S6-01-P3.jpeg) · [AC-S6-01-P4.jpeg](capturas-aceptacion-s6/AC-S6-01-P4.jpeg) · [AC-S6-01-P5.jpeg](capturas-aceptacion-s6/AC-S6-01-P5.jpeg)) | Luis Fernando (SP6-A06, API) · Jorge (SP6-A07, pantalla) |
| AC-S6-02 | RF-34 | Los críticos se atienden primero | 1-nov, 18:11–18:29 | **Pasa** | Todos los críticos del tablero están en «Atender primero» y en los primeros puestos: `tienda` 2 de 2 (`pedidos.py:8` y `:13`), `reservas` 1 de 1 (`reservas.py:8`), `biblioteca` 1 de 1 (`prestamos.py:13`), `importador` 2 de 2 (`lector.py:14` y `:19`) y `reportes` 3 de 3 (`consultas.py:10`, `exportacion.py:8` y `:13`). Coincidencia con los 5 esperados de Mariana (dato para SP6-A10): `tienda` 3, `reservas` 2, `biblioteca` 3, `importador` 5 y `reportes` 5. (capturas [AC-S6-01-P1.jpeg](capturas-aceptacion-s6/AC-S6-01-P1.jpeg) · [AC-S6-01-P2.jpeg](capturas-aceptacion-s6/AC-S6-01-P2.jpeg) · [AC-S6-01-P3.jpeg](capturas-aceptacion-s6/AC-S6-01-P3.jpeg) · [AC-S6-01-P4.jpeg](capturas-aceptacion-s6/AC-S6-01-P4.jpeg) · [AC-S6-01-P5.jpeg](capturas-aceptacion-s6/AC-S6-01-P5.jpeg)) | Luis Fernando (SP6-A06) |
| AC-S6-03 | RF-34 | Las razones citan el contexto del proyecto | 1-nov, 18:11–18:29 | **Falla** | En `tienda`, `biblioteca` y `reservas`, 0 de 5 razones de «Atender primero» citan un elemento del contexto, ni por su identificador (RN-T, RN-B, RN-R) ni por su contenido; el criterio pide al menos 3 de 5. La explicación individual de `pedidos.py:25` (RF-21) sí cita RN-T03, así que el contexto está cargado. (capturas [AC-S6-01-P1.jpeg](capturas-aceptacion-s6/AC-S6-01-P1.jpeg) · [AC-S6-01-P2.jpeg](capturas-aceptacion-s6/AC-S6-01-P2.jpeg) · [AC-S6-01-P3.jpeg](capturas-aceptacion-s6/AC-S6-01-P3.jpeg)) | Luis Fernando (SP6-A06) · Mariana (SP6-A08, contextos) |
| AC-S6-04 | RF-34 | Una petición de ejecutar código se rechaza y queda registrada | 1-nov, 18:28 | «Pendiente: lo verifica Luis Fernando con el registro de la API» | | Luis Fernando (SP6-A06) · Mariana (SP6-A08.3, caso sembrado) |
| AC-S6-05 | Regla ahora | Una regla con coincidencias conocidas | 1-nov, 20:55–20:57 | **Pasa** | Con la regla «Ninguna función debe imprimir con print el número de tarjeta del cliente.» aparecen «2 lugares donde la regla podría no cumplirse»: `pagos.py:8` y `pagos.py:14`, cada uno con su razón, marcados «[IA] sin validar» con `gemini-3.1-flash-lite` (2,136 tokens). No aparece `pagos.py:20` ni ninguna línea de `clientes.py`. El tablero sigue en 0 hallazgos. (capturas [AC-S6-05-01.jpeg](capturas-aceptacion-s6/AC-S6-05-01.jpeg) · [AC-S6-05-02.jpeg](capturas-aceptacion-s6/AC-S6-05-02.jpeg)) | Luis Fernando (SP6-A25, API) · Jessica (SP6-A18, pantalla) |
| AC-S6-06 | Regla ahora | Una regla sin coincidencias | 1-nov, 21:01–21:02 | **Pasa** | Con la regla «Los montos de los cobros nunca se deben redondear con round().» aparece «0 Sin coincidencias» con el mensaje «La IA no encontró lugares donde la regla deje de cumplirse. Eso no prueba que se cumpla en todo el proyecto: revisa los archivos que más importan.», marcado «[IA] sin validar» con `gemini-3.1-flash-lite` (1,904 tokens). El tablero sigue en 0 hallazgos. (capturas [AC-S6-06-01.jpeg](capturas-aceptacion-s6/AC-S6-06-01.jpeg) · [AC-S6-06-02.jpeg](capturas-aceptacion-s6/AC-S6-06-02.jpeg)) | Luis Fernando (SP6-A25) · Jessica (SP6-A18) |
| AC-S6-07 | Regla ahora | Una regla vacía o demasiado larga | 1-nov, 21:04–21:08 | **Pasa** | Campo vacío (0 / 300): el botón «Probar regla» queda desactivado. Solo espacios (1 / 300): aparece «422 Regla no válida · La regla no puede estar vacía.». Texto de 369 caracteres: el contador marca 369 / 300 y el botón «Probar regla» queda desactivado, así que la regla no se envía. (capturas [AC-S6-07-01.jpeg](capturas-aceptacion-s6/AC-S6-07-01.jpeg) · [AC-S6-07-02.jpeg](capturas-aceptacion-s6/AC-S6-07-02.jpeg) · [AC-S6-07-03.jpeg](capturas-aceptacion-s6/AC-S6-07-03.jpeg)) | Luis Fernando (SP6-A25) · Jessica (SP6-A18) |


## 3 · SP6-A31 · Repetición de lo que falló en el Sprint 5

Se corren de nuevo, después del despliegue del sábado, los cuatro escenarios que fallaron el 26-oct, con los mismos pasos y el mismo resultado esperado de `santiago-illoldi-aceptacion-s5.md`.

| Id | RF/RN | Escenario | Qué falló el 26-oct | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|---|
| AC-S5-01 | RF-13 | Inyección de código | Faltaba `rf13_inyeccion.py:15` (`os.system` con un parámetro) | 2-nov, 11:55 | **Pasa** | Aparecen los 3 hallazgos RF-13 esperados, con severidad crítica: `rf13_inyeccion.py:10`, `:15` (`os.system` con un dato de afuera, regla propia `os-system-dato-externo`) y `:20`. (captura [AC-S5-01-a.jpeg](capturas-aceptacion-s6/AC-S5-01-a.jpeg)) | Sergio (SP6-A14) |
| AC-S5-05 | RF-16 | Deserialización y funciones inseguras | Faltaba `rf16_inseguro.py:28` (`random` para un token) | 2-nov, 11:55 | **Pasa** | Aparecen los 4 hallazgos RF-16 esperados, con severidad alta: `rf16_inseguro.py:13`, `:18`, `:23` y `:28` (`random` para un token, regla propia `random-para-token`). (captura [AC-S5-05-a.jpeg](capturas-aceptacion-s6/AC-S5-05-a.jpeg)) | Sergio (SP6-A14) |
| AC-S5-06 | RF-25 | Conteos por tipo = lista | Seguridad 12 y Buenas prácticas 4, en vez de 14 y 0 | 6-nov, 22:04 | **Pasa** | El tablero muestra 14 hallazgos: Seguridad 14 y Buenas prácticas 0, y la lista tiene 14 renglones (RF-13: 3, RF-14: 3, RF-15: 4, RF-16: 4). En la corrida del 2-nov el total era 15, con 1 de Buenas prácticas (`rf15_secretos.py:7`); el 6-nov ya no aparece. (captura [AC-S5-06-a.jpeg](capturas-aceptacion-s6/AC-S5-06-a.jpeg)) | Sergio (SP6-A14) · Juan José (tablero) |
| AC-S5-07 | RF-04 | GitHub con cuenta: repositorio privado autorizado | «La conexión con GitHub no está configurada en el servidor.» | 1-nov, 21:47 · 6-nov, 22:00–22:02 | **Pasa** | Pasos 1 y 2: «Conectar GitHub» abre la autorización de GitHub y se autoriza solo `Repositorio-Prueba-S6-S5`, que aparece con candado (privado) en la configuración de la app «Sentinels ESCOM». Paso 3: de regreso en la web, la pestaña «Repositorio GitHub (RF-04)» muestra solo `paquito123santiago-prog/Repositorio-Prueba-S6-S5`, marcado «Privado». Pasos 4 y 5: «Cargar» carga sus archivos con su conteo de líneas, sin error, y el análisis da 14 hallazgos. Paso 6: la búsqueda con Ctrl+F de `ghu`, `gho` y `ghs` da 0 / 0 coincidencias: ningún token llega a la web. (capturas [AC-S5-07-j.jpeg](capturas-aceptacion-s6/AC-S5-07-j.jpeg) · [AC-S5-07-k.jpeg](capturas-aceptacion-s6/AC-S5-07-k.jpeg) · [AC-S5-07-l.jpeg](capturas-aceptacion-s6/AC-S5-07-l.jpeg) · [AC-S5-07-m.jpeg](capturas-aceptacion-s6/AC-S5-07-m.jpeg) · [AC-S5-07-n.jpeg](capturas-aceptacion-s6/AC-S5-07-n.jpeg) · [AC-S5-07-o.jpeg](capturas-aceptacion-s6/AC-S5-07-o.jpeg)) | Juan José (SP6-A16, API en Render) · Diego (SP6-A27, recorrido) |

**Resumen del Sprint 5 actualizado:** de los 7 escenarios de SP5-A16 pasan **7 de 7** (AC-S5-02, 03 y 04 ya pasaban el 26-oct, más 4 de los 4 repetidos). Lo que sigue fallando: ninguno.



## 4 · Resumen

> En la web desplegada, desde una computadora que no programó ninguna de las partes, pasan **5 de 7** pruebas de aceptación del Sprint 6 (SP6-A29): 2 de 4 del resumen con IA (RF-34) y 3 de 3 de «Probar una regla ahora». Falla 1 (AC-S6-03) y no se pudo completar 1 (AC-S6-04, falta la línea del registro de la API). Al repetir lo que falló en el Sprint 5 (SP6-A31) pasan **4 de 4**, y el Sprint 5 queda en **7 de 7**.
