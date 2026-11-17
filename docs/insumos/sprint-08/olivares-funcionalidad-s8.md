# SP8-A24 · Métricas de funcionalidad al Sprint 8

* **Actividad:** SP8-A24 · Métricas de funcionalidad al Sprint 8 (carga M)
* **Responsable:** María Fernanda Olivares Morales · Análisis y documentación
* **Fecha de corte:** lunes 16 de noviembre de 2026
* **Archivo:** `docs/insumos/sprint-08/olivares-funcionalidad-s8.md`

> **Actualización del coordinador (S034, 16-nov 20:40).** María Fernanda dejó la estructura, las fórmulas y la comparativa
> base a las 11:25. Los archivos de Francisco (A21, PR #320 abierto desde el 13-nov) y la ejecución de A04.4 no estaban
> en `develop`; por eso no podía terminar. Por decisión de Luis, el coordinador completó los cálculos con los resultados
> ya registrados de A04, A21 y A23 y **no cuenta en contra de María Fernanda**. Lo que sigue respeta sus fórmulas.
>
> **Nota de bloqueo original (Regla 8):** Esta entrega preliminar se sube antes del corte establecido (lunes 16-nov, 12:00) dejando la estructura, fórmulas y comparativa base listas. Los cálculos finales de **A24.1** y la actualización definitiva de **A24.2** se encuentran bloqueados a la espera de los archivos de ejecución de pruebas de aceptación de **Francisco Javier Santiago Illoldi** (`SP8-A04` y `SP8-A21`) y **Mariana Flores López** (`SP8-A23`), los cuales aún no han sido integrados al repositorio al momento de este corte.

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A24.1 | Exactitud y completitud funcional (fórmulas de SP6-A35) recalculadas con las ejecuciones de SP8-A04, A21 y A23, comparadas con las del Sprint 7 (82 % y 55 %) | ✓ (completado por el coordinador) | Secciones 1 y 2 |
| A24.2 | La tabla de RF que siguen sin cubrir, con el escenario que falta, el sprint y quién | ✓ (completado por el coordinador) | Sección 3 |

**No incluye:** ejecutar escenarios (A04, A21 Francisco; A23 Mariana).

---

## 1 · Fórmulas y fuente de medición

La calidad funcional del sistema se evalúa bajo la característica de **Adecuación funcional** de la norma **ISO/IEC 25010**, manteniendo exactamente las definiciones establecidas en SP6-A35:

1. **Completitud funcional:**
   $$\text{Completitud funcional} = \left( \frac{\text{RF cubiertos}}{\text{RF comprometidos}} \right) \times 100$$
   * *Criterio:* Un RF está **comprometido** si su sprint en la matriz de trazabilidad es 8 o anterior (al Sprint 8 se suma **RF-20** a los 29 comprometidos del Sprint 7, dando un total de **30 RF comprometidos**). Está **cubierto** si al menos un escenario de aceptación que lo ejerce **pasa** en su última ejecución sobre la aplicación desplegada.

2. **Exactitud funcional:**
   $$\text{Exactitud funcional} = \left( \frac{\text{Escenarios que pasan}}{\text{Escenarios ejecutados}} \right) \times 100$$
   * *Criterio:* Toma la última ejecución registrada de cada escenario. Los escenarios marcados como «no se pudo» no cuentan como ejecutados y se reportan aparte.

**Fuente (APA 7):**
International Organization for Standardization. (2023). *Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model* (ISO/IEC 25010:2023).

---

## 2 · Recálculo y comparativa contra el Sprint 7 (A24.1)

### 2.1 · Desglose de ejecuciones acumuladas al Sprint 8 (última ejecución de cada escenario)

| Conjunto de escenarios | Total | Pasan | Fallan | No se pudo | Fuente / Última ejecución |
|---|---|---|---|---|---|
| AC-S3-01 a 17 (Sprint 3) | 17 | 16 | 0 | 1 (AC-S3-17) | `santiago-illoldi-ejecucion-s8.md` §3.1 (SP8-A21.3; AC-S3-01 y 08 también corridos) |
| Sprint 4 (RF-07 a RF-12, RF-24, RF-25, RN-06, RN-01) | 10 | 10 | 0 | 0 | 19-oct (SP4-A29) |
| AC-S5-01 a 07 | 7 | 7 | 0 | 0 | 2-nov y 8-nov (SP7-A27 y SP7-A26.2) |
| AC-S6-01 a 07 | 7 | 5 | 1 (AC-S6-03) | 1 (AC-S6-04) | 1-nov y 8-nov; AC-S6-04 sigue sin poderse (SP8-A21.2, depende de SP8-A11.2) |
| AC-S7-01 a 10 | 10 | 9 | 1 (AC-S7-03) | 0 | 8-nov; AC-S7-07, 08 y 10 pasan el 15-nov (SP8-A21.1); AC-S7-04 pasa el 16-nov con Docker (SP8-A06.3) |
| AC-S8-01 a 10 (SP8-A04) | 10 | 3 | 0 | 7 | 16-nov; AC-S8-01 a 03 con Docker en el contenedor del coordinador; 04 a 09 sin despliegue; 10 sin RF-17 |
| S8-23-CR y S8-23-CRN (SP8-A23) | 2 | 2 | 0 | 0 | `flores-explicacion-s8.md`, en Vercel |
| **Total acumulado** | **63** | **52** | **2** | **9** | |

**Exactitud funcional = 52 ÷ 54 = 96.3 %** (54 ejecutados con resultado; los 9 «no se pudo» se reportan aparte).

### 2.2 · Completitud funcional

RF comprometidos al Sprint 8 (30): los 29 del Sprint 7 más RF-20.
RF cubiertos (24): los 16 del Sprint 7 (RF-04, RF-07 a RF-12, RF-13 a RF-16, RF-18, RF-24, RF-30, RF-34, RF-35) **más**
RF-01 (AC-S3-01), RF-02 (AC-S3-02), RF-03 (AC-S3-03), RF-05 (AC-S3-05), RF-06 (AC-S3-06), RF-29 (AC-S3-07), RF-32
(AC-S3-09) y RF-21 (S8-23-CR y CRN), todos sobre la aplicación desplegada.

**Completitud funcional = 24 ÷ 30 = 80 %.**

RF-19, RF-22 y RF-23 tienen escenarios que pasan (AC-S7-04, AC-S8-01 a 03), pero **con Docker en una computadora, no
sobre la aplicación desplegada**; por el criterio de SP6-A35 no cuentan como cubiertos. Si contaran, serían 27 ÷ 30 = 90 %.

### 2.3 · Tabla comparativa (Sprint 7 vs. Sprint 8)

| Métrica | Sprint 7 (corte 9-nov) | Sprint 8 (corte 16-nov) | Variación | Observaciones |
|---|---|---|---|---|
| **Exactitud funcional** | **82 %** (28 / 34 ejecutados) | **96.3 %** (52 / 54 ejecutados) | **+14.3 puntos** | Se repitieron 14 escenarios del Sprint 3 y 3 del Sprint 7 en lo desplegado: todos pasan |
| **Completitud funcional** | **55 %** (16 / 29 RF) | **80 %** (24 / 30 RF) | **+25 puntos** | Entra RF-20 al denominador; 8 RF nuevos cubiertos |
| No se pudo (aparte) | 17 de 51 | 9 de 63 | −8 | 7 son del Sprint 8 sin desplegar al corte |

---

## 3 · Tabla de Requerimientos Funcionales (RF) sin cubrir (A24.2)

| RF | Motivo por el que sigue sin cubrir | Escenario que falta | Sprint | Responsable |
|---|---|---|---|---|
| **RF-19, RF-22, RF-23** | Sus escenarios pasan con Docker en una computadora, no en lo desplegado (no hay entorno aislado en el servidor, SP8-A09.2) | AC-S7-04 y AC-S8-01 a 03 sobre lo desplegado | Sprint 9 | Francisco Javier Santiago Illoldi · Sergio Alejandro Vera Martínez |
| **RF-17** | La detección de dependencias no está desplegada | AC-S8-10 | Sprint 9 | Francisco Javier Santiago Illoldi · Núcleo |
| **RF-20** | Lo del Sprint 8 no estaba desplegado al corte | AC-S8-04 y AC-S8-05 en Vercel | Sprint 9 | Francisco Javier Santiago Illoldi |
| **RF-33** | Su escenario propio no se pudo correr al corte | AC-S8-09 en Vercel | Sprint 9 | Francisco Javier Santiago Illoldi |
| **RF-25, RF-26, RF-27, RF-28, RF-31** | Programados para el Sprint 9 (fuera del denominador hasta entonces, salvo RF-25 que ya cuenta en Sprint 4) | Un escenario de aceptación por cada RF | Sprint 9 | Francisco Javier Santiago Illoldi |

## 4 · Lo que este archivo no puede afirmar

- Se usan los resultados registrados en los archivos de ejecución; no se volvieron a correr para este archivo.
- AC-S7-03 sigue como falla del 8-nov: la corrección de SP8-A17.1 entra con la integración del 16-nov y no se repitió.
- AC-S3-17 no se volvió a correr en lo desplegado.
