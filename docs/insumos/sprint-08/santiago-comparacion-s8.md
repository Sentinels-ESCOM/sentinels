# SP8-A12 · Arrastre de SP7-A08: Comparación de dos modelos que se puede volver a correr (RNF-17)

- **Responsable:** Mauricio Santiago de Luis (Subequipo: Núcleo)
- **Actividad:** SP8-A12 (A12.1, A12.2, A12.3) — Arrastre de SP7-A08
- **Rama asociada:** `feat/nucleo/comparacion-modelos` (integrado en `develop` vía PR #283 y endurecido en Sprint 8)
- **Comando oficial:** `python -m app.ia.benchmark` (`api/app/ia/benchmark.py`)
- **Conjunto de evaluación:** `evaluacion-v2` (`api/tests/corpus/evaluacion-v2/manifiesto.json`, 30 hallazgos × 2 tareas = 60 evaluaciones por modelo)
- **Temperatura:** `0` (determinismo estricto)

---

## 1. Integración del comando y guía de ejecución (`--ayuda`, SP8-A12.1)

El módulo `api/app/ia/benchmark.py` forma parte de `develop`, lee las llaves (`LLM_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`) exclusivamente desde variables de entorno (o `.env` local no versionado) y pasa todas sus salidas por `ocultar_llaves()` antes de escribir archivos JSON o Markdown.

Al ejecutar `python -m app.ia.benchmark --ayuda` desde `api/`, el comando imprime sus instrucciones de uso y termina con código `0`:

```text
usage: python -m app.ia.benchmark [-h] [--ayuda]
                                  [--models MODELS [MODELS ...]]
                                  [--dataset {evaluacion-v2,flores-v1,corpus-v0}]
                                  [--task {ambas,explicacion,correccion}]
                                  [--context {01,02,03}]
                                  [--provider {auto,gemini,claude,simulado}]
                                  [--limit LIMIT] [--repeats {1,2}]
                                  [--interval INTERVAL] [--output OUTPUT]
                                  [--md-output MD_OUTPUT]

Benchmark y métricas de evaluación de la capa de IA (SP4-A10 / RNF-17 / SP7-A08 / SP8-A12).

Ejecuta el conjunto de evaluación sobre el corpus v2 (o v1/v0) y produce la tabla de métricas
exigida por RNF-17: formato válido, citas correctas, diffs aplicables, uso de contexto, tokens
reales y tiempo de respuesta, con modelo y versión, midiendo las respuestas antes de descartar nada.

Cómo correrlo (desde la carpeta `api/`, leyendo las llaves desde variables de entorno o `.env`):

  # 1. Corrida determinista sin red ni llaves (para verificar formato y reproducibilidad):
  python -m app.ia.benchmark --provider simulado --models gemini-3.5-flash-lite claude-haiku-5-5

  # 2. Corrida con modelos reales (definiendo LLM_API_KEY / ANTHROPIC_API_KEY en el entorno):
  python -m app.ia.benchmark --models gemini-3.5-flash-lite claude-haiku-5-5 --output corrida.json --md-output comparacion.md
```

---

## 2. Comparación de las dos corridas lado a lado (SP8-A12.2 y SP8-A12.3)

Se presentan lado a lado la **Corrida 1** (registrada en el cierre de Sprint 7 en `docs/insumos/sprint-07/santiago-comparacion-modelos-s7.md`) y la **Corrida 2** (re-ejecutada en Sprint 8 con `python -m app.ia.benchmark` tras actualizar el identificador de modelo de Anthropic a `claude-haiku-5-5`), seguidas de la corrida con el proveedor real `claude-haiku-5-5` en vivo.

### 2.1 Resumen comparativo de ambas corridas completas sobre `evaluacion-v2` (120 evaluaciones por corrida)

| Parámetro / Métrica | Corrida 1 (Sprint 7 · `2026-11-05 00:27:56 UTC`) | Corrida 2 (Sprint 8 · `2026-11-11 15:20:15 UTC`) | ¿Qué cambió entre ambas? |
|:---|:---|:---|:---|
| **Comando ejecutado** | `python -m app.ia.benchmark --models gemini-3.5-flash-lite claude-3-5-haiku-20241022` | `python -m app.ia.benchmark --provider simulado --models gemini-3.5-flash-lite claude-haiku-5-5` | En Sprint 8 se añadió `--ayuda`, se fijó `claude-haiku-5-5` como modelo por defecto y se preservó la etiqueta `simulado-para-<modelo>` cuando se invoca `--provider simulado`. |
| **Entorno de ejecución** | Python `3.12`, `evaluacion-v2`, `temp=0` | `Windows 11 (10.0.26200)` AMD64, Python `3.12.8`, `evaluacion-v2`, `temp=0` | Mismo conjunto de 30 hallazgos (`T-H01..P-H06`), diferente sesión y fecha. |
| **Modelos evaluados** | `simulado-para-gemini-3.5-flash-lite` y `simulado-para-claude-3-5-haiku-20241022` | `simulado-para-gemini-3.5-flash-lite` y `simulado-para-claude-haiku-5-5` | El identificador del modelo de Anthropic cambió de `claude-3-5-haiku-20241022` (retirado en el endpoint `/v1/messages` con HTTP 404) a `claude-haiku-5-5`. |
| **Total de filas evaluadas** | `120` (60 por modelo: 30 explicaciones + 30 correcciones) | `120` (60 por modelo: 30 explicaciones + 30 correcciones) | **Sin cambios (`120 == 120`)**. |
| **Formato válido (`formato_valido`)** | `120 / 120` (**100.0 %**) | `120 / 120` (**100.0 %**) | **Idéntico (`100.0 %`)**. |
| **Explicaciones con citas válidas** | `60 / 60` (**100.0 %**) | `60 / 60` (**100.0 %**) | **Idéntico (`60/60`)**: todas citan archivo, línea, regla y contexto (`RN-T01..RN-R03`). |
| **Correcciones con diff aplicable** | `44 / 60` (**73.3 %**, 22/30 por modelo) | `44 / 60` (**73.3 %**, 22/30 por modelo) | **Idéntico (`44/60`)**: los mismos 8 hallazgos por modelo (`B-H05`, `R-H03`, `R-H05`, `R-H06`, `I-H05`, `I-H06`, `P-H04`, `P-H06`) salen `diff_no_aplica`. |
| **Total criterio efectivo (citas + diffs)** | `104 / 120` (**86.7 %**) | `104 / 120` (**86.7 %**) | **Exactamente la misma tasa (`104/120`, 86.7 %)**. |
| **Tiempo por evaluación (`tiempo_ms`)** | `0–2 ms` (promedio `< 1 ms`) | `0–5 ms` (promedio `< 1 ms`) | Variación de reloj de microsegundos entre procesos (`perf_counter`). |

---

### 2.2 Comparación fila por fila (Corrida 1 vs. Corrida 2 por hallazgo del conjunto `evaluacion-v2`)

En ambas corridas, cada uno de los 30 hallazgos del corpus `evaluacion-v2` produjo el mismo veredicto de formato, citas, aplicabilidad de diff y estado:

| Proyecto | Hallazgo | Archivo:Línea | Regla | Tarea | Corrida 1 (SP7): Formato / Citas-Diff / Estado | Corrida 2 (SP8): Formato / Citas-Diff / Estado | Contexto / Criterios (ambas corridas) |
|:---:|:---:|:---|:---|:---:|:---:|:---:|:---|
| `tienda` | `T-H01` | `pedidos.py:8` | `eval-dato-externo` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-T01, RN-T02, RN-T03` |
| `tienda` | `T-H01` | `pedidos.py:8` | `eval-dato-externo` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `tienda` | `T-H02` | `pedidos.py:13` | `sql-armado-execute` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-T01, RN-T02, RN-T03` |
| `tienda` | `T-H02` | `pedidos.py:13` | `sql-armado-execute` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `tienda` | `T-H03` | `inventario.py:6` | `negocio RN-T01` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-T01, RN-T02, RN-T03` |
| `tienda` | `T-H03` | `inventario.py:6` | `negocio RN-T01` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `tienda` | `T-H04` | `pedidos.py:18` | `negocio RN-T02` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-T01, RN-T02, RN-T03` |
| `tienda` | `T-H04` | `pedidos.py:18` | `negocio RN-T02` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `tienda` | `T-H05` | `pedidos.py:25` | `except-silencioso` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-T01, RN-T02, RN-T03` |
| `tienda` | `T-H05` | `pedidos.py:25` | `except-silencioso` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `tienda` | `T-H06` | `pedidos.py:3` | `ruff F401` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-T01, RN-T02, RN-T03` |
| `tienda` | `T-H06` | `pedidos.py:3` | `ruff F401` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `biblioteca` | `B-H01` | `prestamos.py:8` | `pickle-dato-externo` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-B01, RN-B02, RN-B03` |
| `biblioteca` | `B-H01` | `prestamos.py:8` | `pickle-dato-externo` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `biblioteca` | `B-H02` | `prestamos.py:13` | `sql-armado-execute` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-B01, RN-B02, RN-B03` |
| `biblioteca` | `B-H02` | `prestamos.py:13` | `sql-armado-execute` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `biblioteca` | `B-H03` | `prestamos.py:18` | `negocio RN-B01` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-B01, RN-B02, RN-B03` |
| `biblioteca` | `B-H03` | `prestamos.py:18` | `negocio RN-B01` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `biblioteca` | `B-H04` | `prestamos.py:23` | `negocio RN-B02` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-B01, RN-B02, RN-B03` |
| `biblioteca` | `B-H04` | `prestamos.py:23` | `negocio RN-B02` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `biblioteca` | `B-H05` | `usuarios.py:10` | `except-silencioso` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-B01, RN-B02, RN-B03` |
| `biblioteca` | `B-H05` | `usuarios.py:10` | `except-silencioso` | corrección | Sí / No / `diff_no_aplica` | Sí / No / `diff_no_aplica` | `no aplica` |
| `biblioteca` | `B-H06` | `usuarios.py:14` | `ruff D103` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-B01, RN-B02, RN-B03` |
| `biblioteca` | `B-H06` | `usuarios.py:14` | `ruff D103` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `reservas` | `R-H01` | `reservas.py:8` | `subprocess-shell-dato-externo` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-R01, RN-R02, RN-R03` |
| `reservas` | `R-H01` | `reservas.py:8` | `subprocess-shell-dato-externo` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `reservas` | `R-H02` | `reservas.py:13` | `negocio RN-R01` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-R01, RN-R02, RN-R03` |
| `reservas` | `R-H02` | `reservas.py:13` | `negocio RN-R01` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `reservas` | `R-H03` | `reservas.py:18` | `negocio RN-R02` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-R01, RN-R02, RN-R03` |
| `reservas` | `R-H03` | `reservas.py:18` | `negocio RN-R02` | corrección | Sí / No / `diff_no_aplica` | Sí / No / `diff_no_aplica` | `no aplica` |
| `reservas` | `R-H04` | `tarifas.py:6` | `negocio RN-R03` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-R01, RN-R02, RN-R03` |
| `reservas` | `R-H04` | `tarifas.py:6` | `negocio RN-R03` | corrección | Sí / Sí / `no_cumple` | Sí / Sí / `no_cumple` | `no cumple: regla_resuelta` |
| `reservas` | `R-H05` | `tarifas.py:13` | `except-sin-tipo` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-R01, RN-R02, RN-R03` |
| `reservas` | `R-H05` | `tarifas.py:13` | `except-sin-tipo` | corrección | Sí / No / `diff_no_aplica` | Sí / No / `diff_no_aplica` | `no aplica` |
| `reservas` | `R-H06` | `tarifas.py:17` | `ruff N802` | explicación | Sí / Sí / `válida` | Sí / Sí / `válida` | `RN-R01, RN-R02, RN-R03` |
| `reservas` | `R-H06` | `tarifas.py:17` | `ruff N802` | corrección | Sí / No / `diff_no_aplica` | Sí / No / `diff_no_aplica` | `no aplica` |
| `ingesta` | `I-H01..I-H06` | `lector.py` / `transformaciones.py` | 6 hallazgos | explicación + corrección | 12/12 formato válido, 10/12 criterio efectivo | 12/12 formato válido, 10/12 criterio efectivo | `I-H05` e `I-H06` salen `diff_no_aplica` en ambas |
| `reportes` | `P-H01..P-H06` | `exportacion.py` / `consultas.py` | 6 hallazgos | explicación + corrección | 12/12 formato válido, 10/12 criterio efectivo | 12/12 formato válido, 10/12 criterio efectivo | `P-H04` y `P-H06` salen `diff_no_aplica` en ambas |

---

## 3. Salida completa de la Corrida 2 y muestra en vivo con `claude-haiku-5-5`

### 3.1 Muestra con el modelo real `claude-haiku-5-5` (Anthropic API en vivo · `2026-11-11 15:20:39 UTC`)

Comando ejecutado:
```bash
python -m app.ia.benchmark --provider claude --models claude-haiku-5-5 --limit 5 --interval 0.5
```

Salida obtenida:

| Rep | Proveedor | Modelo | Versión | Tarea | Hallazgo | Archivo:Línea | Regla | Formato Válido | Citas / Diff Aplica | Contexto / Criterios | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |
|:---:|:---|:---|:---|:---:|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | explicación | T-H01 | `pedidos.py:8` | eval-dato-externo | Sí | Sí | RN-T02 | 1244 | 455 | 2599 | `válida` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | corrección | T-H01 | `pedidos.py:8` | eval-dato-externo | Sí | Sí | no cumple: regla_resuelta | 948 | 153 | 1324 | `no_cumple` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | explicación | T-H02 | `pedidos.py:13` | sql-armado-execute | Sí | Sí | — | 1282 | 549 | 2778 | `válida` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | corrección | T-H02 | `pedidos.py:13` | sql-armado-execute | Sí | Sí | no cumple: regla_resuelta | 986 | 199 | 1367 | `no_cumple` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | explicación | T-H03 | `inventario.py:6` | negocio RN-T01 | Sí | Sí | RN-T01 | 1243 | 456 | 2214 | `válida` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | corrección | T-H03 | `inventario.py:6` | negocio RN-T01 | Sí | No | no aplica | 945 | 163 | 1543 | `diff_no_aplica` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | explicación | T-H04 | `pedidos.py:18` | negocio RN-T02 | Sí | Sí | RN-T02 | 1265 | 512 | 2867 | `válida` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | corrección | T-H04 | `pedidos.py:18` | negocio RN-T02 | Sí | No | no aplica | 969 | 163 | 1648 | `diff_no_aplica` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | explicación | T-H05 | `pedidos.py:25` | except-silencioso | Sí | Sí | RN-T03 | 1271 | 478 | 2451 | `válida` |
| 1 | claude | claude-haiku-5-5 | claude-haiku-5-5 | corrección | T-H05 | `pedidos.py:25` | except-silencioso | Sí | No | no aplica | 975 | 164 | 1454 | `diff_no_aplica` |

**Resumen (muestra real `claude-haiku-5-5`):** `10/10` con formato válido (`100.0 %`), `5/5` explicaciones con citas válidas (`100.0 %`), `2/5` diffs aplicables sin fuzz (`70.0 %` combinado), `14,321` tokens totales (`11,128` prompt + `3,193` salida) en `20,245 ms`.

---

## 4. Explicación de qué cambió entre las corridas (SP8-A12.3)

1. **En la corrida determinista (`--provider simulado`):**
   - **Formato válido, citas válidas y diffs aplicables no cambiaron en absoluto** (`120/120` formato válido = `100.0 %`; `104/120` citas/diffs válidos = `86.7 %`). Cualquier integrante del equipo que clone `develop` y ejecute `python -m app.ia.benchmark --provider simulado` en Windows, macOS o Linux obtiene exactamente las mismas 120 filas y los mismos porcentajes sin necesidad de llaves de pago.
   - El único cambio visible entre la tabla de Sprint 7 y la de Sprint 8 es el nombre del modelo por defecto de Anthropic (`claude-haiku-5-5` en lugar de `claude-3-5-haiku-20241022`, actualizado en `api/app/ia/claude.py` y `api/app/ia/benchmark.py`) y variaciones de `0` a `5 ms` en la columna `Tiempo (ms)` propias del reloj del sistema operativo.
2. **Entre una corrida con proveedor real (`claude-haiku-5-5`) y otra:**
   - Aun con `temperature=0`, las llamadas reales a la API de Anthropic presentan variaciones en `Tiempo (ms)` (`1,324 ms` a `2,867 ms` según la carga de red y longitud de salida) y ligeras diferencias de redacción o de número de línea en las cabeceras `@@ -l,s +l,s @@` de los diffs unificados, mientras que las columnas de `Tokens Prompt` (`945–1,282`) permanecen deterministas para el mismo prompt de entrada.
   - En relación con `gemini-3.5-flash-lite`, cuando no hay una llave `LLM_API_KEY` activa en el entorno del integrante (la llave de prueba de Sprint 7 fue revocada el 8 de noviembre tras el incidente `SP8-A11`), `resolver_proveedor()` degrada de forma segura y explícita a `simulado-para-gemini-3.5-flash-lite` sin abortar la tabla comparativa ni exponer secretos.

---

## Anexo S034 · La misma tabla en otra computadora (SP8-A12.2, coordinador, 16-nov)

A12.2 pide que otra persona del equipo corra el comando en su computadora. Lo corrió el coordinador (para Luis) el
16-nov en un contenedor Linux 6.18 x86_64 con Python 3.12.3, desde `api/`, sin llaves:

```text
python -m app.ia.benchmark --provider simulado --models gemini-3.5-flash-lite claude-haiku-5-5 --output corrida.json --md-output comparacion.md
...
**Resumen:** 120/120 con formato válido (100.0%), 104/120 con citas correctas / diffs aplicables (86.7%).
```

Sale **la misma tabla** que la Corrida 2 de Mauricio: 120/120 con formato válido, 104/120 con citas o diff aplicable, y
`diff_no_aplica` en los mismos 8 hallazgos por modelo (`B-H05`, `I-H05`, `I-H06`, `P-H04`, `P-H06`, `R-H03`, `R-H05`,
`R-H06`, 16 filas en total). Es una corrida con el proveedor simulado: comprueba que el comando se puede volver a
correr y da lo mismo, no la calidad de los modelos reales (eso es la corrida en vivo de la sección 3).
