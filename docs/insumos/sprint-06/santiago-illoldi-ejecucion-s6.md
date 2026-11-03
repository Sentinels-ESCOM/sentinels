# SP6-A29 y SP6-A31 · Ejecución de las pruebas de aceptación sobre lo desplegado

- **Actividades:** SP6-A29 · Ejecutar las pruebas de aceptación del resumen con IA y de «Probar una regla» sobre lo desplegado · SP6-A31 · Volver a correr lo que falló en el Sprint 5
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** domingo 1 de noviembre de 2026, de __:__ a __:__ · entrega: domingo 1-nov 16:00
- **Archivo:** `docs/insumos/sprint-06/santiago-illoldi-ejecucion-s6.md`
- **Escenarios:** `docs/insumos/sprint-06/santiago-illoldi-aceptacion-s6.md` (SP6-A30), AC-S6-01 a AC-S6-07 · `docs/insumos/sprint-05/santiago-illoldi-aceptacion-s5.md` (SP5-A16), AC-S5-01, 05, 06 y 07
- **Despliegue probado:** el del sábado 31-oct 22:00 (Luis Fernando)
- **Resultado SP6-A29:** **5 de 7 pasan** · 1 fallan · 1 no se pudieron
- **Resultado SP6-A31:** **1 de 4 pasan** · 0 fallan · 3 no se pudieron · Sprint 5 actualizado: **__ de 7 pasan**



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

| Id | RF/RN | Escenario | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|
| AC-S6-01 | RF-34 | Formato del resumen y 0 hallazgos citados que no existen | **Pasa** | | Luis Fernando (SP6-A06, API) · Jorge (SP6-A07, pantalla) |
| AC-S6-02 | RF-34 | Los críticos se atienden primero | **Pasa** | | Luis Fernando (SP6-A06) |
| AC-S6-03 | RF-34 | Las razones citan el contexto del proyecto | **Falla** | | Luis Fernando (SP6-A06) · Mariana (SP6-A08, contextos) |
| AC-S6-04 | RF-34 | Una petición de ejecutar código se rechaza y queda registrada | **Lo verifica Luis** | | Luis Fernando (SP6-A06) · Mariana (SP6-A08.3, caso sembrado) |
| AC-S6-05 | Regla ahora | Una regla con coincidencias conocidas | **Pasa** | | Luis Fernando (SP6-A25, API) · Jessica (SP6-A18, pantalla) |
| AC-S6-06 | Regla ahora | Una regla sin coincidencias | **Pasa** | | Luis Fernando (SP6-A25) · Jessica (SP6-A18) |
| AC-S6-07 | Regla ahora | Una regla vacía o demasiado larga | **Pasa** | | Luis Fernando (SP6-A25) · Jessica (SP6-A18) |


## 3 · SP6-A31 · Repetición de lo que falló en el Sprint 5

Se corren de nuevo, después del despliegue del sábado, los cuatro escenarios que fallaron el 26-oct, con los mismos pasos y el mismo resultado esperado de `santiago-illoldi-aceptacion-s5.md`.

| Id | RF/RN | Escenario | Qué falló el 26-oct | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|
| AC-S5-01 | RF-13 | Inyección de código | Faltaba `rf13_inyeccion.py:15` (`os.system` con un parámetro) | **Pasa** | Aparecen todos hallazgos faltantes (capturas [AC-S5-01-a.jpeg](capturas-aceptacion-s6/AC-S5-01-a.jpeg)) | Sergio (SP6-A14) |
| AC-S5-05 | RF-16 | Deserialización y funciones inseguras | Faltaba `rf16_inseguro.py:28` (`random` para un token) | **Pasa** | Aparecen todos hallazgos faltantes (capturas [AC-S5-05-a.jpeg](capturas-aceptacion-s6/AC-S5-05-a.jpeg)) | Sergio (SP6-A14) |
| AC-S5-06 | RF-25 | Conteos por tipo = lista | Seguridad 12 y Buenas prácticas 4, en vez de 14 y 0 | **Falla** | El conteó en Seguridad es 14 (correcto) y en Buenas Prácticas es 1 (incorrecto) | Sergio (SP6-A14) · Juan José (tablero) |
| AC-S5-07 | RF-04 | GitHub con cuenta: repositorio privado autorizado | «La conexión con GitHub no está configurada en el servidor.» | **Pasa** | Pasos 1 y 2: «Conectar GitHub» abre la autorización de GitHub y se autoriza solo el repositorio privado de prueba. Paso 3: de regreso en la web, la pestaña «Repositorio GitHub» muestra la lista de repositorios; Pasos 4 y 5: Se cargan correctamente los archivos del repositorio y el conteo de líneas coincide; Paso 6:  (capturas [AC-S5-07-a.jpeg](capturas-aceptacion-s6/AC-S5-07-a.jpeg) · [AC-S5-07-b.jpeg](capturas-aceptacion-s6/AC-S5-07-b.jpeg) · [AC-S5-07-c.jpeg](capturas-aceptacion-s6/AC-S5-07-c.jpeg) · [AC-S5-07-d.jpeg](capturas-aceptacion-s6/AC-S5-07-d.jpeg) · [AC-S5-07-e.jpeg](capturas-aceptacion-s6/AC-S5-07-e.jpeg) · [AC-S5-07-f.jpeg](capturas-aceptacion-s6/AC-S5-07-f.jpeg) · [AC-S5-07-g.jpeg](capturas-aceptacion-s6/AC-S5-07-g.jpeg) · [AC-S5-07-h.jpeg](capturas-aceptacion-s6/AC-S5-07-h.jpeg) · [AC-S5-07-i.jpeg](capturas-aceptacion-s6/AC-S5-07-i.jpeg) · [AC-S5-07-j.jpeg](capturas-aceptacion-s6/AC-S5-07-j.jpeg) · [AC-S5-07-k.jpeg](capturas-aceptacion-s6/AC-S5-07-k.jpeg) · [AC-S5-07-l.jpeg](capturas-aceptacion-s6/AC-S5-07-l.jpeg) · [AC-S5-07-m.jpeg](capturas-aceptacion-s6/AC-S5-07-m.jpeg) · [AC-S5-07-n.jpeg](capturas-aceptacion-s6/AC-S5-07-n.jpeg) · [AC-S5-07-o.jpeg](capturas-aceptacion-s6/AC-S5-07-o.jpeg)) | Juan José (SP5-A10, API) · Luis Fernando (secretos de la app de GitHub en Render) | Juan José (SP6-A16, API en Render) · Diego (SP6-A27, recorrido) |

**Resumen del Sprint 5 actualizado:** 6 de los 7 escenarios de SP5-A16 pasan ** 3 de 7** (AC-S5-02, 03 y 04 ya pasaban el 26-oct, más 3 de los 4 repetidos). Lo que sigue fallando: 3.



## 4 · Resumen

> En la web desplegada, desde una computadora que no programó ninguna de las partes, pasan **5 de 7** pruebas de aceptación del Sprint 6 (SP6-A29): 2 de 4 del resumen con IA (RF-34) y 3 de 3 de «Probar una regla ahora». Fallan 1 y no se pudieron correr 1. Al repetir lo que falló en el Sprint 5 (SP6-A31) pasan **1 de 4**, y el Sprint 5 queda en **4 de 7**.
