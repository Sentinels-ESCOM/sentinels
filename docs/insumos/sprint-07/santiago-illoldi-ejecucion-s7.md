# SP7-A26 · Ejecución de las pruebas de aceptación sobre lo desplegado y repetición de las que fallaron

- **Actividad:** SP7-A26 · Ejecutar las pruebas de aceptación de las alternativas de corrección y de la optimización sobre lo desplegado, y repetir las que fallaron (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha de ejecución:** domingo 8 de noviembre de 2026, de __:__ a __:__ · entrega: domingo 8-nov 16:00
- **Archivo:** `docs/insumos/sprint-07/santiago-illoldi-ejecucion-s7.md`
- **Escenarios:** `docs/insumos/sprint-07/santiago-illoldi-aceptacion-s7.md` (SP7-A25), AC-S7-01 a AC-S7-10 · `docs/insumos/sprint-05/santiago-illoldi-aceptacion-s5.md` (SP5-A16), AC-S5-06 · `docs/insumos/sprint-06/santiago-illoldi-aceptacion-s6.md` (SP6-A30), AC-S6-03 y AC-S6-04
- **Despliegue probado:** el del sábado 7-nov 22:00 (Luis Fernando) · versión del motor que muestra el tablero: __
- **Resultado SP7-A26.1:** **1 de 10 pasan** · 0 fallan · 9 no se pudieron
- **Resultado SP7-A26.2:** **0 de 3 pasan** · 0 fallan · 3 no se pudieron



## 1 · Orden en que se corren

El orden deja primero lo que no usa la IA, reutiliza la consulta de V-1 para AC-S7-01, 03 y 05, y deja al final AC-S7-04, que se corre en la computadora de Sergio a la hora acordada. Antes de empezar se comprueba que `/health` responde y que la cuota diaria alcanza para al menos 6 consultas al modelo (V-1, V-2, tres resúmenes de AC-S6-03 y uno de AC-S6-04).

| # | Escenario | Por qué en este lugar |
|---|---|---|
| 1 | Pasos comunes de RF-18 de SP7-A25 | Con **A**: crea `Aceptación S7 · Optimización`, sube el zip del corpus de SP7-A24.2 y pulsa «Analizar»; no usa la IA |
| 2 | AC-S7-06 a AC-S7-10 | Revisa cada patrón, el archivo limpio y los conteos del tipo «Optimización» con el tablero recién cargado |
| 3 | AC-S5-06 (SP7-A26.2) | Con **A**: crea `Aceptación S5 · repetición S7`, sube `proyecto_aceptacion_s5.zip` y pulsa «Analizar»; no usa la IA |
| 4 | Pasos comunes de RF-35 de SP7-A25 | Con **A**: crea `Aceptación S7 · <carpeta>` para V-1 y V-2, sube cada zip, acepta el envío a la IA y pulsa «Analizar» |
| 5 | AC-S7-01, AC-S7-03 y AC-S7-05 | Con una sola consulta en V-1: pide las alternativas y revisa explicación, revisiones, recomendada y validación |
| 6 | AC-S7-02 | Pide las alternativas en V-2 (una sola con su razón) |
| 7 | AC-S6-03 y AC-S6-04 (SP7-A26.2) | En los proyectos `Aceptación S6 · tienda`, `biblioteca`, `reservas` y `reportes`: pulsa «Analizar de nuevo» y vuelve a pedir el resumen; pide a Luis Fernando la línea del registro de `reportes` |
| 8 | AC-S7-04 | En la computadora de Sergio, con el entorno aislado encendido: corre la validación de V-3, V-4 y V-5 con su `correcta.diff` y su `saboteada.diff` |

Cada captura se toma **antes** de escribir el resultado (SP7-A26.1), con la barra de direcciones visible, sin editar y sin correos ni contraseñas. Cada corrida lleva su hora en la columna «Hora». Las capturas de la repetición llevan `-s7` en el nombre (`AC-S5-06-s7.jpeg`, `AC-S6-03-tienda-s7.jpeg`).


## 2 · Resultados

| Id | RF/RN | Escenario | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|
| AC-S7-01 | RF-35 | Varias alternativas con su explicación y sus revisiones | 13:20 | **Pasa** | Aunque cambiaron el corpus, los resultados de la solicitud de la explicación con IA muestran 2 propuestas de solución (se piden de 2 a 3), por lo tanto, pasa | Luis Fernando (SP7-A11, API) · Jorge (SP7-A16, vista) |
| AC-S7-02 | RF-35 | Una sola alternativa con su razón | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Luis Fernando (SP7-A11.2) · Jorge (SP7-A16.2) |
| AC-S7-03 | RF-35 | Ninguna alternativa recomendable | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar |  Luis Fernando (SP7-A11.3) · Jorge (SP7-A16.2) |
| AC-S7-04 | RF-35 | La corrección saboteada sale «rompe» (computadora de Sergio) | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Mauricio (SP7-A12, validación) · Sergio (SP7-A03, entorno aislado) |
| AC-S7-05 | RF-35 | Sin entorno aislado: «no se pudo validar» | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Juan José (SP7-A17.3, «¿Por qué funciona?») · Luis Fernando (SP7-A11.3) |
| AC-S7-06 | RF-18 | Concatenación de cadenas en un bucle | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Sergio (SP7-A01.1) |
| AC-S7-07 | RF-18 | `range(len(x))` para recorrer | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Sergio (SP7-A01.1) |
| AC-S7-08 | RF-18 | `in` sobre una lista en un bucle | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Sergio (SP7-A01.2) |
| AC-S7-09 | RF-18 | `.append` donde cabe una comprensión | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Sergio (SP7-A01.2) |
| AC-S7-10 | RF-18 | Archivo limpio y conteos de «Optimización» | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Sergio (SP7-A01.3) · Juan José (SP7-A18.1, tablero) |


## 3 · SP7-A26.2 · Repetición de lo que falló antes

Se corren de nuevo, después del despliegue del sábado, los tres escenarios que pide SP7-A26.2, con los mismos pasos y el mismo resultado esperado de su archivo de aceptación.

| Id | RF/RN | Escenario | Qué falló antes | Hora | Resultado | Qué se observó | Responsable |
|---|---|---|---|---|---|---|---|
| AC-S5-06 | RF-25 | Conteos por tipo = lista (con el arreglo del #274) | 26-oct: Seguridad 12 y Buenas prácticas 4, en vez de 14 y 0 · 1-nov (SP6-A31): __ | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Sergio (#274) · Juan José (tablero) |
| AC-S6-03 | RF-34 | Las razones del resumen citan el contexto del proyecto | 1-nov: 0 de 5 razones citan el contexto en `tienda`, `biblioteca` y `reservas` | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Luis Fernando (SP7-A09.1) |
| AC-S6-04 | RF-34 | Una petición de ejecutar código se rechaza y queda registrada | 1-nov: __ (SP7-A09.2: la petición del caso sembrado no quedaba en el registro de la API con fecha, proyecto y herramienta pedida) | 13:39  | **No se pudo** | La API dejó de funcionar, hasta la hora de 19:21 del 18 de noviembre sigue sin funcionar | Luis Fernando (SP7-A09.2) |

Para AC-S6-04, la línea del registro que entrega Luis Fernando se pega aquí **sin datos personales** (sin correo ni identificador de la cuenta):

```text
(línea del registro de la API, con fecha, proyecto y herramienta pedida)
```


## 4 · Resumen

> En la web desplegada, desde una computadora que no programó ninguna de las partes, pasan **1 de 10** pruebas de aceptación del Sprint 7 (SP7-A26.1): 0 de 5 de las alternativas de corrección (RF-35) y 0 de 5 de la detección de código ineficiente (RF-18). Fallan 0 y no se pudieron correr 9. AC-S7-04 se corrió en la computadora de Sergio porque el entorno aislado no está en el servidor (`LEEME.md` del Sprint 7, punto 3). De las tres pruebas que se repitieron (SP7-A26.2) pasan **0 de 3**.
