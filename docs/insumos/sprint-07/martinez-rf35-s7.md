# SP7-A13.2 · RF-35 en el análisis, requerimientos movidos y ADR-0011

**Responsable:** Luis Fernando Martínez González · **Sprint:** 7 · **Fecha:** 5-nov-2026
**Origen:** petición de la profesora del 3-nov (`requerimientos/enunciado-de-la-maestra.md` §11) y decisión de Luis del 3-nov (S026).

Este insumo es la fuente de lo que entra al documento del Sprint 7 en la sección de Análisis. El documento se ensambla el
domingo 8-nov; aquí queda el texto final.

## 1 · RF-35 (nuevo, tabla de requerimientos funcionales, junto a RF-33)

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-35 | Para un hallazgo que se puede corregir (RF-33) o optimizar (RF-19), el sistema propone **hasta tres alternativas** de cambio distintas, cada una como diff con una explicación en tres partes marcada `[IA]`: **qué cambia**, **por qué resuelve** el hallazgo y **qué conserva** del comportamiento. Cada alternativa pasa las tres revisiones sin ejecutar de RF-33 y, cuando hay entorno aislado y pruebas, la validación de RF-23. El sistema marca como **recomendada** a lo más una: la que cumple las tres revisiones y conserva el comportamiento; entre varias, la que cambia menos líneas (ADR-0011). Si el modelo propone una sola, la respuesta dice por qué. La recomendación nunca sale de lo que el modelo diga de sí mismo (RF-24). | En 3 hallazgos del conjunto de validación (SP7-A23), con el modelo real: cada alternativa trae sus tres partes de explicación y el resultado de sus tres revisiones; dos alternativas con el mismo diff normalizado cuentan como una; una alternativa sin pruebas o sin entorno aislado nunca sale recomendada; y en una prueba automática, una alternativa que el modelo marca como mejor pero que no cumple las revisiones sale **no recomendada**. | Profesora | Alta |

**Casos de uso:** amplía **CU-14** (Proponer una corrección u optimización): la trayectoria principal devuelve hasta tres
alternativas; trayectorias alternativas nuevas: «el modelo propone una sola» (se muestra su razón), «ninguna es
recomendable» (se dice), «no se pudo validar» (entorno apagado o sin pruebas, con la razón). Se relaciona con CU-16
(Validar una recomendación). La ficha de CU-14 agrega RF-35 a su fila de requerimientos.

**Trazabilidad:** RF-35 → SP7-A11 (API, Luis), SP7-A12 (validación, Mau), SP7-A14 (contrato v0.7, Jessica), SP7-A16 y A17
(pantallas, Jorge y Juan José), SP7-A23 (conjunto de validación, Mariana), SP7-A25 (aceptación, Francisco).

## 2 · Requerimientos que cambian de sprint (planeación)

| Id | Antes | Ahora | Por qué |
|---|---|---|---|
| RF-23 (validar cada recomendación) | Sprint 8 | **Sprint 7** | RF-35 necesita la validación para decidir la recomendada |
| RF-20 (medir la mejora con tiempos) | Sprint 7 | **Sprint 8** | hace espacio a RF-35; la medición de tiempos es un filtro futuro de «óptima» (ADR-0011, Consecuencias) |
| SP7-A07 | Sprint 7 | **Sprint 8** | va con RF-20 |

## 3 · Decisión registrada

`docs/decisiones/ADR-0011-alternativa-recomendada.md` — cómo se elige la recomendada (dos filtros y un desempate,
calculado por el código).

## 4 · Subactividades

| Sub | Se da por hecho cuando… | Estado | Evidencia |
|---|---|---|---|
| A13.2 | RF-35 escrito en el análisis con su criterio de aceptación medible, RF-23 movido al Sprint 7, RF-20 al Sprint 8, y el ADR-0011 | ✓ (texto listo; entra al documento el 8-nov) | este archivo y el ADR-0011 |

## 5 · Lo que este insumo no puede afirmar

- Que la profesora entienda «óptima» igual que el ADR-0011: no se le preguntó en la revisión del 4-nov.
- Que el criterio de aceptación de RF-35 se cumpla: se mide en SP7-A11.5 con el modelo real.
