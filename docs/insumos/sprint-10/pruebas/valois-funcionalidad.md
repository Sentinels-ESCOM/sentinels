# SP10-A31 · Pruebas de funcionalidad · Juan José Valois Domínguez

Casos de uso: CU-06 (Consultar el tablero y el detalle de un hallazgo (RF-25, RN-02, RN-03, RN-06)) · **11 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/valois/` con el id de la trayectoria en el nombre (`T01.1.png`).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T06.1 | P · Abrir el tablero |  |  |  |  |  |
| T06.2 | P · Detalle de un hallazgo |  |  |  |  |  |
| T06.3 | A · Sin hallazgos |  |  |  |  |  |
| T06.4 | E1 · Reporte no disponible |  |  |  |  |  |
| T06.5 | E2 · Detalle no disponible |  |  |  |  |  |
| T06.6 | Corrección del motor · Import sin uso (RF-09) |  |  |  |  |  |
| T06.7 | Corrección del motor · `eval` sobre `input()` (RF-13) |  |  |  |  |  |
| T06.8 | Corrección del motor · `eval` de un valor fijo (RF-13) |  |  |  |  |  |
| T06.9 | Corrección del motor · Secreto (RF-15) |  |  |  |  |  |
| T06.10 | Corrección del motor · Dependencia vulnerable (RF-17) |  |  |  |  |  |
| T06.11 | Corrección del motor · Sin falsos positivos |  |  |  |  |  |

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
|  |  |  |  |

## Qué hice, con mis palabras

(3 a 5 líneas tuyas)
