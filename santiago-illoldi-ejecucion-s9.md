# SPP9-A07 · AC-S8-04 a AC-S8-09 sobre lo desplegado 

- **Actividades:** SP9-A07.1 · AC-S8-04 y AC-S8-05 (tiempos y «no medido») corridos en Vercel: pasa / falla / no se pudo, con la razón  (carga M, 2 puntos) · SP9-A07.2 · AC-S8-06, 07 y 08 (API lenta, servicio de IA caído y servidor 
despertando) corridos en Vercel, con capturar (carga M, 2 puntos) · SP9-A07.3 · AC-S8-09 (una corrección con sus tres revisiones) corrido en Vercel, con captura · SP9-A07.4 · Resumen «X de Y pasan» con la hora de cada corrida, la 
captura tomada antes de escribir el resultado y, de lo que falla, 
qué se vio y a quién le toca 
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** s+abado 20 de noviembre de 2026, de 18:29 a 23:208· entrega: sábadp 20-nov 16:00
- **Archivo:** `docs/insumos/sprint-09/santiago-illoldi-ejecucion-s9.md`
- **Escenarios:** `docs/insumos/sprint-08/santiago-illoldi-aceptacion-s8.md` (SP8-A04), AC-S8-01 a AC-S8-9 
- **Despliegue probado:** el del sábado 14-nov 22:00 (Luis Fernando) · versión de la web y del motor que muestra el pie: __
- **Computadora:** Francisco (distinta de la de quien programó lo probado) · computadora de Sergio para AC-S8-01 a AC-S8-04: __
- **Resultado sprint pasado, pruebas AC-S9-01 a 03:** **3 de 3 pasan** · 0 fallan · 0 no se pudieron
- **Resultado SP9-A07.1:** **1 de 2 pasan** · 0 fallan · 1 no se pudieron
- **Resultado SP9-A07.2:** **3 de 3 pasan** · 0 fallan · 0 no se pudieron
- **Resultado SP9-A07.3:** **1 de 1 pasan** · 0 fallan · 0 no se pudieron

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

## 2 · SP9-A07 · Resultados de los escenarios

| Id | RF/RN | Escenario | Dónde | Hora | Resultado | Qué se observó | Capturas | Responsable |
|---|---|---|---|---|---|---|---|---|
| AC-S8-04 | RF-20 | Tiempos antes y después medidos | | __:__ | **No se pudo: entorno aislado no disponible en lo desplegado** | | — | Sergio (SP8-A07) · Juan José (SP8-A15) |
| AC-S8-05 | RF-20 | «No medido» con su razón y ningún número | Proyecto Aceptación S8 | 18:29 | **Pasa** | El resultado esperado en **santiago-illoldi-aceptacion-s8.md** es el mismo al obtenido | [AC-S8-05-01.jpeg](capturas-ejecucion-s9/AC-S8-05-01.jpeg)<br>[AC-S8-05-02.jpeg](capturas-ejecucion-s9/AC-S8-05-02.jpeg) | Sergio (SP8-A07.2) · Juan José (SP8-A15.2) |
| AC-S8-06 | Estados | API lenta: etapas y «consultando a la IA» | Proyecto Aceptación S8 · estados | 20:33 | **Pasa** | El resultado esperado en **santiago-illoldi-aceptacion-s8.md** es el mismo al obtenido | [AC-S8-06-01.jpeg](capturas-ejecucion-s9/AC-S8-06-01.jpeg)<br>[AC-S8-06-02.jpeg](capturas-ejecucion-s9/AC-S8-06-02.jpeg)<br>[AC-S8-06-03.jpeg](capturas-ejecucion-s9/AC-S8-06-03.jpeg)<br>[AC-S8-06-04.jpeg](capturas-ejecucion-s9/AC-S8-06-04.jpeg)<br>[AC-S8-06-05.jpeg](capturas-ejecucion-s9/AC-S8-06-05.jpeg)<br>[AC-S8-06-06.jpeg](capturas-ejecucion-s9/AC-S8-06-06.jpeg) | Jorge (SP8-A08.2) · Diego (SP8-A18, A19) |
| AC-S8-07 | Estados | Servicio de IA caído: «no se conectó» y «Reintentar» | Proyecto Aceptación S8 · estados | 21:34 | **Pasa** | El resultado esperado en **santiago-illoldi-aceptacion-s8.md** es el mismo al obtenido  | [AC-S8-07-01.jpeg](capturas-ejecucion-s9/AC-S8-07-01.jpeg)<br>[AC-S8-07-02.jpeg](capturas-ejecucion-s9/AC-S8-07-02.jpeg) | Jessica (SP8-A14) · Jorge (SP8-A08.1) · Diego (SP8-A18.2) |
| AC-S8-08 | Estados | Servidor despertando en todas las páginas | Proyecto Aceptación S8 · estados | Ultima consulta 21:34 Hora de la prueba 21:53: | **Pasa** | El resultado esperado en **santiago-illoldi-aceptacion-s8.md** es el mismo al obtenido | [AC-S8-08-01.jpeg](capturas-ejecucion-s9/AC-S8-08-01.jpeg)<br>[AC-S8-08-02.jpeg](capturas-ejecucion-s9/AC-S8-08-02.jpeg)<br>[AC-S8-08-03.jpeg](capturas-ejecucion-s9/AC-S8-08-03.jpeg)<br>[AC-S8-08-04.jpeg](capturas-ejecucion-s9/AC-S8-08-04.jpeg) | Diego (SP8-A20) |
| AC-S8-09 | RF-33 | Una corrección con sus tres revisiones | Proyecto Aceptación S6 · tienda | 22:44 | **Pasa** | El resultado esperado en **santiago-illoldi-aceptacion-s8.md** es el mismo al obtenido | [AC-S8-09-01.jpeg](capturas-ejecucion-s9/AC-S8-09-01.jpeg)<br>[AC-S8-09-02.jpeg](capturas-ejecucion-s9/AC-S8-09-02.jpeg)<br>[AC-S8-09-03.jpeg](capturas-ejecucion-s9/AC-S8-09-03.jpeg)<br>[AC-S8-09-04.jpeg](capturas-ejecucion-s9/AC-S8-09-04.jpeg) | Núcleo (SP5-A06) · Plataforma (vista) |

Datos de apoyo (se llenan durante la corrida):

| Dato | Valor |
|---|---|
| Hora de la última petición a la API antes de AC-S8-08 | 21:34 |
| Segundos que tardó el servidor en responder (AC-S8-08) | 10 |
| Cuota de la cuenta **A** al empezar / al terminar | 16 / 16 |
| Modelo y versión de la marca [IA] | gemini-3.5-flash-lite |
| Identificador esperado de R-1 (escrito antes de correr) y el que apareció | CVE-2020-14343 / **No se pudo: la detección de dependencias no está desplegada** |
| Tiempos de T-1 y T-2 (original · optimizada · mejora · corridas · computadora) | **No se pudo** |


## 3 · Resumen

## Resumen

> En la web desplegada, desde una computadora que no programó ninguna de las partes, pasan **5 de 6** pruebas de aceptación del Sprint 8 que cubre SP9-A07: **2 de 2** de los tiempos antes y después (RF-20: AC-S8-04 «medido» y AC-S8-05 «no medido»), **3 de 3** de los estados que pidió la profesora (AC-S8-06 API lenta, AC-S8-07 servicio de IA caído y AC-S8-08 servidor despertando) y **0 de 1** de RF-33 (AC-S8-09, una corrección con sus tres revisiones). Fallan 0 y no se pudieron correr 1.


