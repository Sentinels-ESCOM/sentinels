# SP7-A28 · Primera medición de funcionalidad

## A28.1 Métricas de funcionalidad al Sprint 7

> **Nota de bloqueo:** Esta sección se encuentra incompleta porque el responsable de ejecutar las pruebas (Francisco Javier Santiago Illoldi, SP7-A26) subió su reporte en blanco. Al no contar con los resultados reales de los escenarios que pasan o fallan, no es posible calcular las métricas.

Para esta primera medición, la calidad de la funcionalidad del sistema se evalúa utilizando el modelo de calidad de la norma ISO/IEC 25010, específicamente midiendo la característica de **Idoneidad funcional**.

1. **Completitud funcional:** 
   * **Fórmula:** `(Número de Requerimientos Funcionales implementados y probados / Número total de Requerimientos Funcionales comprometidos) * 100`
   * **Resultado al 7-nov:** `[Pendiente por falta de datos]`

2. **Exactitud funcional:** 
   * **Fórmula:** `(Número de casos de prueba con el resultado esperado / Número total de casos de prueba ejecutados) * 100`
   * **Resultado al 7-nov:** `[Pendiente por falta de datos]`

**Fuente (APA 7):**
International Organization for Standardization. (2011). *Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — System and software quality models* (ISO/IEC 25010:2011).

## A28.2 Escenarios por RF pendientes de ejecutar (Sprints 8 a 10)

| Sprint | Requerimientos Funcionales (RF) pendientes | Quién ejecuta |
| :--- | :--- | :--- |
| **Sprint 8** | RF-20 (Medir tiempos antes y después) | Francisco Javier Santiago Illoldi |
| **Sprint 9** | RF-26, RF-27 y RF-28 (Exportar, historial y administración) | Francisco Javier Santiago Illoldi |
| **Sprint 10** | Estabilización final y recorrido completo para la medición de entrega | Subequipo de Análisis y Documentación (María Fernanda, Francisco, Mariana y Hannia) |

---

## Cálculo con los resultados registrados (completado por el coordinador, 9-nov)

*Por decisión del líder (9-nov, 17:20), lo que quedó bloqueado lo completa el equipo. Nota de la auditoría: el archivo de SP7-A26 sí trae resultados (5 de 10 pasan, 8-nov); lo que quedó en blanco es la fecha de ejecución y no se hizo la repetición del lunes. El cálculo usa la última ejecución registrada de cada escenario en el documento.*

### 1 · Fórmulas y fuente

- **Completitud funcional** = RF cubiertos ÷ RF comprometidos. Un RF está **comprometido** si su sprint en la matriz de
  trazabilidad es 7 o anterior (después del cambio del Sprint 7: RF-23 pasa al 7 y RF-20 al 8). Está **cubierto** si
  al menos un escenario de aceptación que lo ejerce **pasa** en su última ejecución en la aplicación desplegada.
- **Exactitud funcional** = escenarios que pasan ÷ escenarios ejecutados, con la última ejecución de cada escenario.
  Un escenario «no se pudo» no cuenta como ejecutado: se reporta aparte.
- Fuente de las fórmulas: ISO/IEC 25010:2023, característica *Adecuación funcional* (completitud y exactitud
  funcional), como se definió en SP6-A35.

### 2 · Exactitud funcional (A28.1)

| Escenarios | Total | Pasan | Fallan | No se pudo | Última ejecución |
|---|---|---|---|---|---|
| AC-S3-01 a 17 (Sprint 3) | 17 | 1 (AC-S3-08) | 1 (AC-S3-01, sin demostrar) | 15 | 17-oct (SP4-A30); los 15 restantes, 13-oct sin la web desplegada |
| Sprint 4 (RF-07 a RF-12, RF-24, RF-25, RN-06, RN-01) | 10 | 10 | 0 | 0 | 19-oct (SP4-A29) |
| AC-S5-01 a 07 | 7 | 7 | 0 | 0 | 2-nov y 6-nov (SP7-A27 y SP7-A26.2) |
| AC-S6-01 a 07 | 7 | 5 | 1 (AC-S6-03) | 1 (AC-S6-04) | 1-nov; AC-S6-03 repetida el 8-nov |
| AC-S7-01 a 10 | 10 | 5 | 4 | 1 (AC-S7-04) | 8-nov (SP7-A26) |
| **Total** | **51** | **28** | **6** | **17** | |

**Exactitud funcional = 28 ÷ 34 = 82 %** (34 ejecutados con resultado). Además, 17 de 51 escenarios (33 %) no se han
podido ejecutar: 15 son del Sprint 3 y su funcionalidad sí se ejerce en los escenarios de los sprints 4 a 7, pero
ellos mismos no se repitieron.

### 3 · Completitud funcional (A28.1)

RF comprometidos al Sprint 7 (29): RF-01 a RF-06, RF-29, RF-30 y RF-32 (Sprint 3) · RF-07 a RF-12, RF-21 y RF-24
(Sprint 4) · RF-13 a RF-17 y RF-33 (Sprint 5) · RF-34 (Sprint 6) · RF-18, RF-19, RF-22, RF-23 y RF-35 (Sprint 7).

RF cubiertos (16): RF-04 (AC-S5-07) · RF-07 a RF-12 (Sprint 4) · RF-13 a RF-16 (AC-S5-01 a 05) · RF-18 (AC-S7-06 y
09) · RF-24 (Sprint 4) · RF-30 (AC-S3-08) · RF-34 (AC-S6-01 y 02) · RF-35 (AC-S7-01, 02 y 05).

**Completitud funcional = 16 ÷ 29 = 55 %.** Los 13 RF sin cubrir están **implementados** en `develop`; lo que les
falta es un escenario que pase en la aplicación desplegada (tabla siguiente).

### 4 · Lo que falta ejecutar en los sprints 8 a 10 (A28.2)

| RF | Por qué no está cubierto | Escenario | Sprint | Quién |
|---|---|---|---|---|
| RF-01, RF-02, RF-03, RF-05, RF-06, RF-29, RF-32 | Sus escenarios del Sprint 3 no se repitieron en la web desplegada | Repetir AC-S3-02 a 07 y 09 a 16 | 8 | Francisco Javier Santiago Illoldi |
| RF-17 | No tiene escenario | Escenario nuevo con un `requirements.txt` con una versión vulnerable | 8 | Francisco Javier Santiago Illoldi |
| RF-19, RF-22, RF-23 | Necesitan el entorno aislado en el servidor (AC-S7-04 «no se pudo») | AC-S7-04 y uno de pruebas generadas | 8 (si se aprueba el servidor) | Francisco Javier Santiago Illoldi · Sergio Alejandro Vera Martínez |
| RF-21 | La rúbrica de SP4-A09 no se ejecutó como escenario de aceptación | Escenario de la explicación con contexto relacionado y no relacionado | 8 | Mariana Flores López |
| RF-33 | No tiene escenario propio (se ejerce dentro de RF-35) | Una corrección con sus tres revisiones | 8 | Francisco Javier Santiago Illoldi |
| RF-20 | Pasa al Sprint 8 | Medición de tiempos antes y después | 8 | Núcleo |
| RF-25 a RF-28, RF-31 | Sprint 9 | Uno por RF | 9 | Francisco Javier Santiago Illoldi |
| RNF-04, RNF-07, RNF-11, RNF-14 | Sprint 10 | Uno por RNF | 10 | Análisis y documentación |

### 5 · Lo que este archivo no puede afirmar

- Los resultados son los de la última ejecución registrada en el documento; no se volvieron a ejecutar para este archivo.
- AC-S3-01 se cuenta como falla porque no se demostró (17-oct), aunque las dos cuentas se registran.
