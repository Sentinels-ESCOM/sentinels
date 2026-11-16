# SP8-A24 · Métricas de funcionalidad al Sprint 8

* **Actividad:** SP8-A24 · Métricas de funcionalidad al Sprint 8 (carga M)
* **Responsable:** María Fernanda Olivares Morales · Análisis y documentación
* **Fecha de corte:** lunes 16 de noviembre de 2026
* **Archivo:** `docs/insumos/sprint-08/olivares-funcionalidad-s8.md`

> **Nota de bloqueo (Regla 8):** Esta entrega preliminar se sube antes del corte establecido (lunes 16-nov, 12:00) dejando la estructura, fórmulas y comparativa base listas. Los cálculos finales de **A24.1** y la actualización definitiva de **A24.2** se encuentran bloqueados a la espera de los archivos de ejecución de pruebas de aceptación de **Francisco Javier Santiago Illoldi** (`SP8-A04` y `SP8-A21`) y **Mariana Flores López** (`SP8-A23`), los cuales aún no han sido integrados al repositorio al momento de este corte.

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A24.1 | Exactitud y completitud funcional (fórmulas de SP6-A35) recalculadas con las ejecuciones de SP8-A04, A21 y A23, comparadas con las del Sprint 7 (82 % y 55 %) | En espera | Sección 1 y 2 (estructura y comparativa base listas; pendiente sumar resultados de A04, A21 y A23) |
| A24.2 | La tabla de RF que siguen sin cubrir, con el escenario que falta, el sprint y quién | En espera | Sección 3 (tabla base cargada; pendiente descontar los RF que pasen en A04, A21 y A23) |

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

### 2.1 · Desglose de ejecuciones acumuladas al Sprint 8

| Conjunto de escenarios | Total | Pasan | Fallan | No se pudo | Fuente / Última ejecución |
|---|---|---|---|---|---|
| AC-S3-01 a 17 (Sprint 3) | 17 | 1 *(pendiente sumar A21.3)* | 1 | 15 *(pendiente restar A21.3)* | SP4-A30 / pendiente actualizar con `SP8-A21.3` |
| Sprint 4 (RF-07 a RF-12, RF-24, RF-25, RN-06, RN-01) | 10 | 10 | 0 | 0 | 19-oct (SP4-A29) |
| AC-S5-01 a 07 | 7 | 7 | 0 | 0 | 2-nov y 8-nov (SP7-A27 y SP7-A26.2) |
| AC-S6-01 a 07 | 7 | 5 *(pendiente sumar A21.2)* | 1 | 1 *(pendiente restar A21.2)* | 1-nov y 8-nov / pendiente actualizar con `SP8-A21.2` |
| AC-S7-01 a 10 | 10 | 5 *(pendiente sumar A21.1)* | 4 *(pendiente restar A21.1)* | 1 | 8-nov / pendiente actualizar con `SP8-A21.1` |
| Escenarios nuevos Sprint 8 (`SP8-A04` y `SP8-A23`) | `[Pendiente]` | `[Pendiente]` | `[Pendiente]` | `[Pendiente]` | Pendiente de `santiago-illoldi-aceptacion-s8.md` y `flores-explicacion-s8.md` |
| **Total acumulado** | **`[Pendiente]`** | **`[Pendiente]`** | **`[Pendiente]`** | **`[Pendiente]`** | **Bloqueado por falta de insumos de A04, A21 y A23** |

### 2.2 · Tabla comparativa (Sprint 7 vs. Sprint 8)

| Métrica | Sprint 7 (Corte 9-nov) | Sprint 8 (Corte 16-nov) | Variación | Observaciones |
|---|---|---|---|---|
| **Exactitud funcional** | **82 %** (28 / 34 ejecutados) | **`[Pendiente]` %** (`[Pasan]` / `[Ejecutados]`) | `[Pendiente]` | En espera de resultados de `SP8-A04`, `SP8-A21` y `SP8-A23`. |
| **Completitud funcional** | **55 %** (16 / 29 RF) | **`[Pendiente]` %** (`[Cubiertos]` / 30 RF) | `[Pendiente]` | En el Sprint 8 se incorpora **RF-20** (tiempos antes y después) a los RF comprometidos. |

---

## 3 · Tabla de Requerimientos Funcionales (RF) sin cubrir (A24.2)

*Nota: La siguiente tabla parte de los RF que quedaron sin cubrir al cierre del Sprint 7 (más RF-20 que entra en el Sprint 8). Una vez que se integren los resultados de `SP8-A04`, `SP8-A21` y `SP8-A23`, se retirarán de esta lista aquellos cuyo escenario haya pasado en lo desplegado.*

| RF | Motivo por el que sigue sin cubrir | Escenario que falta | Sprint | Responsable |
|---|---|---|---|---|
| **RF-01, RF-02, RF-03, RF-05, RF-06, RF-29, RF-32** | Escenarios del Sprint 3 pendientes de repetición en la web desplegada *(en ejecución en SP8-A21.3)* | Repetición de `AC-S3-02` a `07` y `09` a `16` | Sprint 8 | Francisco Javier Santiago Illoldi |
| **RF-17** | Sin escenario ejecutado *(en ejecución en SP8-A04.3)* | Escenario nuevo con `requirements.txt` con versión vulnerable | Sprint 8 | Francisco Javier Santiago Illoldi |
| **RF-19, RF-22, RF-23** | Dependientes de la validación en el entorno aislado *(en ejecución en SP8-A04.1)* | `AC-S7-04` (corrección correcta vs. saboteada) y escenario de pruebas generadas | Sprint 8 | Francisco Javier Santiago Illoldi · Sergio Alejandro Vera |
| **RF-20** | Incorporado al alcance del Sprint 8 *(en ejecución en SP8-A04.2)* | Escenario de medición de tiempos antes y después (y estado «no medido») | Sprint 8 | Francisco Javier Santiago Illoldi |
| **RF-21** | Escenario de explicación con contexto pendiente de ejecución *(en ejecución en SP8-A23)* | Escenario con rúbrica de SP4-A09 (contexto relacionado vs. no relacionado) | Sprint 8 | Mariana Flores López |
| **RF-33** | Sin escenario propio independiente *(en ejecución en SP8-A04.3)* | Escenario propio de una corrección con sus tres revisiones | Sprint 8 | Francisco Javier Santiago Illoldi |
| **RF-25, RF-26, RF-27, RF-28, RF-31** | Programados para sprints posteriores | Un escenario de aceptación por cada RF | Sprint 9 | Francisco Javier Santiago Illoldi |
| **RNF-04, RNF-07, RNF-11, RNF-14** | Programados para el cierre del proyecto | Un escenario de verificación por cada RNF | Sprint 10 | Análisis y documentación |