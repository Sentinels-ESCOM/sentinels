# SP10-A09 · Resultados de funcionalidad: consolidación y calificación

- **Actividad:** SP10-A09 · Resultados de funcionalidad: consolidación y calificación (carga C, 3 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Archivo:** `docs/insumos/sprint-10/santiago-illoldi-resultados-funcionalidad-s10.md`
- **Entrega:** domingo 29-nov 18:00 (A09.1 a A09.3) · A09.4: lunes 30-nov 22:00
- **Fuente:** las 11 hojas `docs/insumos/sprint-10/pruebas/*-funcionalidad.md` y la regla de `docs/insumos/sprint-09/santiago-illoldi-plan-funcionalidad-s9.md`, sección 3.
- **Cómo se calculó:** con `consolidar_resultados.py`, que solo cuenta lo que dicen las hojas. Se corrió el domingo 29-nov a las 17:18 sobre las **9 hojas que llegaron** (copiadas de GitHub, de los PR de cada integrante que seguían sin aprobar, el domingo 29-nov). Sergio (CU-13 y CU-16) y Jessica (CU-03) no subieron hoja: **«Nadie las corrió»**.

## Estado de las subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A09.1 | Tabla de resumen por caso de uso con las 11 hojas: % de cada caso de uso y cuántas pasan, fallan, no se pudieron o cambió la ficha; las que nadie corrió, dichas así | Hecho el 29-nov 17:18 (9 de 11 hojas; 22 trayectorias «Nadie las corrió») | Sección 2 |
| A09.2 | Calificación única del proyecto (promedio simple) y control pasan ÷ probadas | Hecho: **55 %** (13 de 16 casos de uso) · control 46 ÷ 80 = 58 % | Sección 2 |
| A09.3 | Recomendaciones de la IA correctas ÷ evaluadas, y lista de fallas con su dueño | Hecho: 3 ÷ 3 evaluadas (T13.1 nadie la corrió) · 34 fallas con su dueño | Sección 3 |
| A09.4 | Calificación final tras la re-prueba, con antes y después | Pendiente: la re-prueba es el lunes 30-nov, 16:00 a 20:00; entrega a las 22:00 | Sección 4 |

## 1 · La regla de cálculo

La regla no se inventó al ver los resultados: viene del plan **SP9-A32, sección 3** (`docs/insumos/sprint-09/santiago-illoldi-plan-funcionalidad-s9.md`), que se escribió en el Sprint 9 antes de que se probara nada. Esta sección solo la repite con los números que se usan (las reglas 4 a 8 precisan casos que el plan deja a criterio: casos de uso sin ninguna trayectoria probada, control, recomendaciones de la IA, re-prueba y hojas que no llegaron). Este archivo se hizo después de recibir las hojas, y su commit es del domingo 29-nov.

1. **Resultado de cada trayectoria:** Pasa, Falla, No se pudo o Cambió la ficha, como en el plan, sección 3. «Cambió la ficha» cuenta como Falla.
2. **% de un caso de uso** = Pasa ÷ probadas, donde probadas = Pasa + Falla + Cambió la ficha. «No se pudo» y «nadie la corrió» no entran en el denominador.
3. **Provisional:** un caso de uso se marca provisional si más de una cuarta parte de sus trayectorias quedó «No se pudo» o sin correr.
4. **Calificación del proyecto** = promedio simple de los % de los casos de uso que tienen al menos una trayectoria probada. Un caso de uso sin ninguna probada no tiene % y no entra al promedio, pero se lista como «sin probar» y el promedio dice de cuántos de los 16 salió.
5. **Control:** total de trayectorias que pasan ÷ probadas del proyecto entero, solo para comparar con el promedio.
6. **Recomendaciones de la IA** (T12.1, T13.1, T14.2, T17.2), aparte del promedio: **Pasa** = correcta, **Falla** = incorrecta. «Cambió la ficha» y «No se pudo» no se evalúan (se anotan). Resultado = correctas ÷ evaluadas.
7. **Re-prueba del lunes 30:** la fila de re-prueba reemplaza el resultado original para la calificación final. Se reportan los dos números, antes y después.
8. **Una hoja que no llegó** se reporta con su nombre; sus trayectorias salen como «nadie la corrió».

## 2 · Resumen por caso de uso (A09.1 y A09.2)

Salida de `consolidar_resultados.py`, sección «Antes de la re-prueba», sobre 9 de las 11 hojas.

| Caso de uso | Trayectorias | Probadas | Pasan | Fallan | Cambió la ficha | No se pudo | Nadie la corrió | % del caso de uso | ¿Provisional? |
|---|---|---|---|---|---|---|---|---|---|
| CU-01 | 8 | 8 | 4 | 0 | 4 | 0 | 0 | 50 % | no |
| CU-02 | 8 | 8 | 3 | 0 | 5 | 0 | 0 | 38 % | no |
| CU-03 | 13 | 0 | 0 | 0 | 0 | 0 | 13 | — | sí |
| CU-04 | 8 | 7 | 6 | 1 | 0 | 1 | 0 | 86 % | no |
| CU-05 | 7 | 7 | 3 | 1 | 3 | 0 | 0 | 43 % | no |
| CU-06 | 11 | 11 | 5 | 3 | 3 | 0 | 0 | 45 % | no |
| CU-07 | 6 | 6 | 5 | 0 | 1 | 0 | 0 | 83 % | no |
| CU-08 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-09 | 9 | 8 | 2 | 2 | 4 | 1 | 0 | 25 % | no |
| CU-10 | 3 | 3 | 0 | 0 | 3 | 0 | 0 | 0 % | no |
| CU-12 | 6 | 6 | 3 | 0 | 3 | 0 | 0 | 50 % | no |
| CU-13 | 5 | 0 | 0 | 0 | 0 | 0 | 5 | — | sí |
| CU-14 | 7 | 7 | 7 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-15 | 2 | 1 | 0 | 0 | 1 | 1 | 0 | 0 % | sí |
| CU-16 | 4 | 0 | 0 | 0 | 0 | 0 | 4 | — | sí |
| CU-17 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 100 % | no |

**Calificación del proyecto (promedio simple de 13 casos de uso con al menos una trayectoria probada, de 16):** 55 %

**Control, pasan ÷ probadas del proyecto:** 46 ÷ 80 = 58 %

**Notas sobre estos números (no cambian la regla):**

- **Nadie las corrió** (22 trayectorias, 3 casos de uso): CU-03 (13, hoja de Jessica), CU-13 (5, hoja de Sergio) y CU-16 (4, hoja de Sergio). No tienen % y no entran al promedio. Por eso el 55 % es de **13 de 16** casos de uso y es una calificación parcial.
- **CU-10 sale en 0 %.** Sus 3 trayectorias (T10.1 a T10.3) quedaron «Cambió la ficha» porque CU-10 (RF-31) no está en la v1.0 (guía, sección 1.2). La regla fijada cuenta lo que dicen las hojas, así que cuenta como 0 %. Si Luis Fernando decide excluir CU-10, eso es una decisión posterior y se anota aparte; esta tabla no cambia.
- **CU-15** (1 de 2 «No se pudo») y los tres casos de uso sin hoja salen como provisionales.


## 3 · Recomendaciones de la IA y fallas con su dueño (A09.3)

### 3.1 · Recomendaciones de la IA (regla 6)

| Id | Qué se evaluó | Resultado | Hoja | Cuenta como |
|---|---|---|---|---|
| T12.1 | La IA clasificó bien el contexto (19 ÷ 19 bien; 10 ÷ 10 esperados) | Pasa | flores | correcta |
| T13.1 | La explicación es correcta | Nadie la corrió | — | no se evalúa |
| T14.2 | La recomendación es correcta (21 passed; `demo.py` igual) | Pasa | santiago | correcta |
| T17.2 | La priorización es correcta | Pasa | flores | correcta |

**Correctas ÷ evaluadas = 3 ÷ 3 = 100 %** (T13.1 queda fuera porque nadie la corrió).

### 3.2 · Fallas con su dueño

| Id | Resultado | Lo probó | Quién lo corrige |
|---|---|---|---|
| T01.1 | Cambió la ficha | ortiz | Plataforma |
| T01.2 | Cambió la ficha | ortiz | Plataforma |
| T01.4 | Cambió la ficha | ortiz | Plataforma |
| T01.5 | Cambió la ficha | ortiz | Plataforma |
| T02.4 | Cambió la ficha | mendoza | Por asignar (lo decide Luis) |
| T02.5 | Cambió la ficha | mendoza | Por asignar (lo decide Luis) |
| T02.6 | Cambió la ficha | mendoza | Por asignar (lo decide Luis) |
| T02.7 | Cambió la ficha | mendoza | Por asignar (lo decide Luis) |
| T02.8 | Cambió la ficha | mendoza | Por asignar (lo decide Luis) |
| T04.6 | Falla | olivares | Plataforma (Jessica / Jorge) |
| T05.2 | Cambió la ficha | gonzalez | Luis (decide si se corrige la ficha) |
| T05.3 | Falla | gonzalez | Plataforma (falta el aviso «sin contexto» en el tablero o el reporte); Luis decide si en vez de eso se corrige la ficha |
| T05.5 | Cambió la ficha | gonzalez | Luis (decide si se corrige la ficha) |
| T05.6 | Cambió la ficha | gonzalez | Luis (decide si se corrige la ficha con el texto actual) |
| T06.3 | Cambió la ficha | valois | Francisco (ficha) |
| T06.4 | Cambió la ficha | valois | Francisco (ficha) |
| T06.5 | Cambió la ficha | valois | Francisco (ficha) |
| T06.8 | Falla | valois | Mauricio (motor) |
| T06.10 | Falla | valois | Mauricio (motor) |
| T06.11 | Falla | valois | Mauricio (motor, SP10-A01.1) |
| T07.6 | Cambió la ficha | martinez | Francisco (ficha de CU-07, A23.3) |
| T09.1 | Falla | santiago-illoldi | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| T09.2 | Cambió la ficha | santiago-illoldi | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| T09.3 | Falla | santiago-illoldi | Luis Fernando lo asigna |
| T09.4 | Cambió la ficha | santiago-illoldi | Francisco (ficha de CU-09, A23) |
| T09.5 | Cambió la ficha | santiago-illoldi | Francisco (ficha de CU-09, A23) |
| T09.7 | Cambió la ficha | santiago-illoldi | Francisco (ficha de CU-09, A23) |
| T10.1 | Cambió la ficha | martinez | Francisco (ficha de CU-10, A23.3) |
| T10.2 | Cambió la ficha | martinez | Francisco (ficha de CU-10, A23.3) |
| T10.3 | Cambió la ficha | martinez | Francisco (ficha de CU-10, A23.3) |
| T12.2 | Cambió la ficha | flores | Mau — pantalla de revisión del contexto; Luis confirma si se añade el cambio de tipo o se corrige la ficha |
| T12.3 | Cambió la ficha | flores | Luis: decidir si actualiza la ficha; Sergio: mensaje de la API si se conserva el texto esperado |
| T12.5 | Cambió la ficha | flores | Luis: decidir si actualiza la ficha; Mau: ajustar el aviso de la pantalla si se conserva el texto esperado |
| T15.1 | Cambió la ficha | gonzalez | Luis (decide si se corrige la ficha o se pide la opción) |

Cada falla le llega a su dueño el domingo, con el id de la trayectoria y la captura de la hoja. Agrupadas por a quién le toca, según la columna «Quién lo corrige» de cada hoja:

| A quién | Trayectorias |
|---|---|
| Plataforma (Jessica / Jorge) | T01.1, T01.2, T01.4, T01.5 (ruta de destino y textos de CU-01); T04.6 (el contexto con `<script>` se guarda sin rechazarlo ni limpiarlo); T05.3 (falta el aviso «sin contexto» en el tablero) |
| Jorge y Diego | T09.1, T09.2 (pantalla de administración y su lista, según la hoja de CU-09) |
| Mauricio (motor y pantalla de IA) | T06.8, T06.10, T06.11 (motor); T12.2, T12.5 (pantalla de revisión y aviso de aceptación) |
| Sergio | T12.3 (mensaje de la API cuando no hay contexto) |
| Luis Fernando (decide si se corrige la ficha o el sistema) | T02.4 a T02.8, T05.2, T05.3, T05.5, T05.6, T09.3, T12.2, T12.3, T12.5, T15.1 |
| Francisco (corrige la ficha, SP10-A23) | T06.3, T06.4, T06.5, T07.6, T09.4, T09.5, T09.7, T10.1, T10.2, T10.3 |

Enviado a cada dueño el lunes 30 de noviembre de 2026  a las 11:28 por Whatsapp.

## 4 · Después de la re-prueba (A09.4)

### Después de la re-prueba (la re-prueba reemplaza el resultado original)

| Caso de uso | Trayectorias | Probadas | Pasan | Fallan | Cambió la ficha | No se pudo | Nadie la corrió | % del caso de uso | ¿Provisional? |
|---|---|---|---|---|---|---|---|---|---|
| CU-01 | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-02 | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-03 | 13 | 13 | 13 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-04 | 8 | 7 | 6 | 1 | 0 | 1 | 0 | 86 % | no |
| CU-05 | 7 | 7 | 6 | 1 | 0 | 0 | 0 | 86 % | no |
| CU-06 | 11 | 11 | 11 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-07 | 6 | 6 | 5 | 0 | 1 | 0 | 0 | 83 % | no |
| CU-08 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-09 | 9 | 8 | 6 | 2 | 0 | 1 | 0 | 75 % | no |
| CU-10 | 3 | 3 | 0 | 0 | 3 | 0 | 0 | 0 % | no |
| CU-12 | 6 | 6 | 6 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-13 | 5 | 0 | 0 | 0 | 0 | 0 | 5 | — | sí |
| CU-14 | 7 | 7 | 7 | 0 | 0 | 0 | 0 | 100 % | no |
| CU-15 | 2 | 1 | 1 | 0 | 0 | 1 | 0 | 100 % | sí |
| CU-16 | 4 | 0 | 0 | 0 | 0 | 0 | 4 | — | sí |
| CU-17 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 100 % | no |

**Calificación del proyecto (promedio simple de 14 casos de uso con al menos una trayectoria probada, de 16):** 88 %

**Control, pasan ÷ probadas del proyecto:** 85 ÷ 93 = 91 %

**Antes y después:** 62 % → 88 %

### Recomendaciones de la IA

| Trayectoria | Qué se evaluó | Resultado | Cuenta como |
|---|---|---|---|
| T12.1 | clasificación (CU-12) | Pasa | correcta |
| T13.1 | explicación (CU-13) | nadie la corrió | no evaluada |
| T14.2 | alternativa (CU-14) | Pasa | correcta |
| T17.2 | priorización (CU-17) | Pasa | correcta |

**Correctas ÷ evaluadas:** 3 ÷ 3 = 100 %

### Fallas, con su dueño

| Id | Resultado | Lo probó | Quién lo corrige |
|---|---|---|---|
| T04.6 | Falla | olivares | Plataforma (Jessica / Jorge) |
| T05.3 | Falla | gonzalez | Plataforma (falta el aviso «sin contexto» en el tablero o el reporte); Luis decide si en vez de eso se corrige la ficha |
| T07.6 | Cambió la ficha | martinez | Francisco (ficha de CU-07, A23.3) |
| T09.1 | Falla | santiago-illoldi | Jorge (cuentas) · Diego (SP5-A27, lista de proyectos) |
| T09.3 | Falla | santiago-illoldi | Luis Fernando lo asigna |
| T10.1 | Cambió la ficha | martinez | Francisco (ficha de CU-10, A23.3) |
| T10.2 | Cambió la ficha | martinez | Francisco (ficha de CU-10, A23.3) |
| T10.3 | Cambió la ficha | martinez | Francisco (ficha de CU-10, A23.3) |

### Trayectorias que nadie corrió (9)

T13.1, T13.2, T13.3, T13.4, T13.5, T16.1, T16.2, T16.3, T16.4
