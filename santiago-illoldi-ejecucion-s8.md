# SP8-A04.4 y SP8-A21 · Ejecución de las pruebas de aceptación del Sprint 8 sobre lo desplegado y repetición de lo que no se había podido ejecutar

- **Actividades:** SP8-A04.4 · Ejecutar en lo desplegado los escenarios AC-S8-01 a AC-S8-10 (carga M, 2 puntos) · SP8-A21 · Repetir en lo desplegado lo que no se ha podido ejecutar (carga C, 3 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** domingo 15 de noviembre de 2026, de __:__ a __:__ · entrega: domingo 15-nov 16:00
- **Archivo:** `docs/insumos/sprint-08/santiago-illoldi-ejecucion-s8.md`
- **Escenarios:** `docs/insumos/sprint-08/santiago-illoldi-aceptacion-s8.md` (SP8-A04), AC-S8-01 a AC-S8-10 · `docs/insumos/sprint-07/santiago-illoldi-aceptacion-s7.md` (SP7-A25), AC-S7-07, AC-S7-08 y AC-S7-10 · `docs/insumos/sprint-06/santiago-illoldi-aceptacion-s6.md` (SP6-A30), AC-S6-04 · `docs/insumos/sprint-03/`, AC-S3-02 a 07 y 09 a 16
- **Despliegue probado:** el del sábado 14-nov 22:00 (Luis Fernando) · versión de la web y del motor que muestra el pie: __
- **Computadora:** __ (distinta de la de quien programó lo probado) · computadora de Sergio para AC-S8-01 a AC-S8-04: __
- **Resultado SP8-A04.4:** **__ de 10 pasan** · __ fallan · __ no se pudieron
- **Resultado SP8-A21:** **__ de __ pasan** · __ fallan · __ no se pudieron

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
| AC-S8-01 | RF-23 | La corrección correcta sale «conserva» | | __:__ | __ | | Mauricio (SP8-A05) · Sergio (SP8-A09.1) · Luis Fernando (SP8-A06) |
| AC-S8-02 | RF-23 | La saboteada sale «rompe N» con sus nombres | | __:__ | __ | | Mauricio (SP8-A05) · Sergio (SP8-A09.1) · Luis Fernando (SP8-A06.3) |
| AC-S8-03 | RF-23 | Sin pruebas, nunca «conserva» | | __:__ | __ | | Mauricio (SP8-A05) · Sergio (SP8-A09.1) |
| AC-S8-04 | RF-20 | Tiempos antes y después medidos | | __:__ | __ | | Sergio (SP8-A07) · Juan José (SP8-A15) |
| AC-S8-05 | RF-20 | «No medido» con su razón y ningún número | | __:__ | __ | | Sergio (SP8-A07.2) · Juan José (SP8-A15.2) |
| AC-S8-06 | Estados | API lenta: etapas y «consultando a la IA» | | __:__ | __ | | Jorge (SP8-A08.2) · Diego (SP8-A18, A19) |
| AC-S8-07 | Estados | Servicio de IA caído: «no se conectó» y «Reintentar» | | __:__ | __ | | Jessica (SP8-A14) · Jorge (SP8-A08.1) · Diego (SP8-A18.2) |
| AC-S8-08 | Estados | Servidor despertando en todas las páginas | | __:__ | __ | | Diego (SP8-A20) |
| AC-S8-09 | RF-33 | Una corrección con sus tres revisiones | | __:__ | __ | | Núcleo (SP5-A06) · Plataforma (vista) |
| AC-S8-10 | RF-17 | Dependencia con versión vulnerable | | __:__ | __ | | Núcleo (SP5-A03) |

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

El escenario de cada fila se toma tal cual de `docs/insumos/sprint-03/` y del documento del Sprint 3; la columna «Escenario» se completa con su título antes del domingo. AC-S3-01 y AC-S3-08 no están en esta lista.

| Id | Escenario | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|
| AC-S3-02 | | __:__ | __ | | |
| AC-S3-03 | | __:__ | __ | | |
| AC-S3-04 | | __:__ | __ | | |
| AC-S3-05 | | __:__ | __ | | |
| AC-S3-06 | | __:__ | __ | | |
| AC-S3-07 | | __:__ | __ | | |
| AC-S3-09 | | __:__ | __ | | |
| AC-S3-10 | | __:__ | __ | | |
| AC-S3-11 | | __:__ | __ | | |
| AC-S3-12 | | __:__ | __ | | |
| AC-S3-13 | | __:__ | __ | | |
| AC-S3-14 | | __:__ | __ | | |
| AC-S3-15 | | __:__ | __ | | |
| AC-S3-16 | | __:__ | __ | | |

### 3.2 · Arrastres que fallaron y se corrigen este sprint (extra, no los pide A21)

Fallaron el 8-nov (no son «no se pudo»). Se vuelven a correr solo si alcanza el tiempo y la cuota, porque sus correcciones son de este sprint y María Fernanda los necesita para recalcular las métricas (A24). Se anotan aparte para no mezclarlos con el resumen de A21.

| Id | RF/RN | Escenario | Qué falló antes | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|---|
| AC-S7-03 | RF-35 | Ninguna alternativa recomendable | 8-nov: ninguna alternativa mostraba el mensaje de «no recomendable» | __:__ | __ | | Juan José (SP8-A17.1) · Luis Fernando |
| AC-S6-03 | RF-34 | Las razones del resumen citan el contexto del proyecto | 8-nov: 0 de 5 razones citaban el contexto en `tienda`, `biblioteca` y `reservas` | __:__ | __ | | Luis Fernando (SP8-A11.1) |


## 4 · Resumen

> En la web desplegada, desde una computadora que no programó ninguna de las partes, pasan **__ de 10** pruebas de aceptación del Sprint 8 (SP8-A04.4): __ de 3 de la validación de recomendaciones (RF-23), __ de 2 de los tiempos antes y después (RF-20), __ de 3 de los estados que pidió la profesora, 1 de RF-33 y 1 de RF-17 (marcar cuántas de cada una). Fallan __ y no se pudieron correr __. AC-S8-01 a AC-S8-04 se corrieron en __ (computadora de Sergio o servidor de SP8-A09). De la repetición de lo que no se había podido ejecutar (SP8-A21) pasan **__ de __**: AC-S7-07, 08 y 10 (__ de 3), AC-S6-04 (__ de 1) y los escenarios del Sprint 3 (__ de 14).
