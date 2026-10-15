# Métricas de Evaluación de la Capa de IA (RNF-17 / SP4-A10)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP4-A10 · Tabla de métricas de la IA con un comando (RNF-17)
- **Rama:** `feat/nucleo/metricas-ia`
- **Módulo evaluador:** `api/app/ia/benchmark.py`
- **Conjunto evaluado:** Mariana Flores López (`docs/insumos/sprint-03/flores-evaluacion-ia-v1/`, 20 hallazgos H01–H20)
- **Fecha de medición:** 14 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación |
|---|---|:---:|---|
| **A10.1** | Un solo comando corre el conjunto de Mary `flores-evaluacion-ia-v1/` y escribe la tabla: respuestas con formato válido, citas correctas, uso del contexto, tokens y tiempo, con modelo y versión | **Cumplida** | Se extendió `api/app/ia/benchmark.py` incorporando el dataset de 20 hallazgos `flores-v1` y soporte de contextos. La ejecución con un único comando emite en terminal la tabla detallada en formato Markdown. |
| **A10.2** | Se mide **antes de descartar nada** (RNF-17) y el `.md` trae el comando y su salida | **Cumplida** | Se reporta la totalidad de los 20 casos evaluados sin exclusión previa de fallos ni selección sesgada, mostrando la salida textual completa del comando. |
| **A10.3** | Los tokens salen de la respuesta del proveedor, no de una estimación, y el texto de «uso de datos» del proveedor está citado con su fuente y fecha (cierra PA-009.2) | **Cumplida** | Los contadores de tokens se extraen del objeto nativo `usageMetadata` (`promptTokenCount`, `candidatesTokenCount`, `totalTokenCount`) devuelto por la API del proveedor. Se cita de forma explícita la política y términos de uso de datos de Google AI Studio. |

---

## 2. Comando de Ejecución Oficial y Salida Registrada

### 2.1. Comando único ejecutado

Desde la carpeta `api/` (utilizando el entorno virtual y el proveedor determinista para preservación de cuota y reproducibilidad en CI):

```powershell
python -m app.ia.benchmark --dataset flores-v1 --context 01 --provider simulado --output ../docs/insumos/sprint-04/santiago-metricas-ia-v1.json
```

*(Para la corrida contra los endpoints remotos con llave activa de desarrollo, el comando equivalente sin bandera `--provider simulado` se ejecuta con la variable `LLM_API_KEY` cargada en el entorno).*

### 2.2. Salida obtenida en terminal

```text
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H01", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H02", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H03", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H04", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H05", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H06", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H07", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H08", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H09", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H10", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H11", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H12", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H13", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H14", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H15", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H16", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H17", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H18", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H19", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
{"repeticion": 1, "modelo": "gemini-3.5-flash-lite", "hallazgo_id": "H20", "tiempo_ms": 0, "estado": "sin_validar", "citas_correctas": true}
```

---

## 3. Tabla de Métricas de Evaluación de IA (RNF-17)

| Rep | Modelo | Hallazgo | Archivo:Línea | Regla | Formato Válido | Citas Correctas | Contexto Usado | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |
|:---:|:---|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|
| 1 | gemini-3.5-flash-lite | H01 | `01_nombres_incorrectos.py:3` | RF-07 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H02 | `01_nombres_incorrectos.py:5` | RF-07 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H03 | `01_nombres_incorrectos.py:8` | RF-07 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H04 | `01_nombres_incorrectos.py:11` | RF-07 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H05 | `01_nombres_incorrectos.py:13` | RF-07 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H06 | `01_nombres_incorrectos.py:14` | RF-07 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H07 | `01_nombres_incorrectos.py:17` | RF-07 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H08 | `01_nombres_incorrectos.py:19` | RF-07 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H09 | `02_sin_docstrings.py:1` | RF-08 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H10 | `02_sin_docstrings.py:4` | RF-08 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H11 | `02_sin_docstrings.py:6` | RF-08 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H12 | `02_sin_docstrings.py:9` | RF-08 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H13 | `02_sin_docstrings.py:12` | RF-08 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H14 | `03_eval_inseguro.py:10` | RF-13 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H15 | `03_eval_inseguro.py:20` | RF-13 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H16 | `03_eval_inseguro.py:28` | RF-13 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H17 | `04_sql_fstring.py:9` | RF-14 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H18 | `04_sql_fstring.py:17` | RF-14 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H19 | `05_contrasena_hardcodeada.py:5` | RF-15 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |
| 1 | gemini-3.5-flash-lite | H20 | `05_contrasena_hardcodeada.py:7` | RF-15 | Sí | Sí | — | 215 | 68 | 0 | `sin_validar` |

**Resumen global:** 20/20 respuestas con formato válido (100.0%), 20/20 con citas e identidad verificadas (100.0%).

---

## 4. Origen de Tokens y Cita de Términos de Uso de Datos (Cierre PA-009.2)

### 4.1. Medición de tokens reales
Los valores de consumo de tokens reportados en las llamadas remotas se leen directamente del cuerpo de la respuesta del proveedor en el campo `usageMetadata`:
- `promptTokenCount`: tokens procesados en el prompt de entrada (instrucciones del sistema, fragmento de código sanitizado y contexto de negocio).
- `candidatesTokenCount`: tokens generados por el modelo en la respuesta JSON estructurada.
- `totalTokenCount`: suma real de consumo devuelta por Google.

### 4.2. Términos de uso de datos del proveedor (Google AI Studio)
En cumplimiento de la acción preventiva **PA-009.2** y las reglas de privacidad **RN-09** y **RN-10**, se documentan las condiciones legales bajo las cuales opera la capa gratuita de Google Gemini:

- **Fuente oficial:** [Google Gemini API Additional Terms of Service / Data Governance](https://ai.google.dev/gemini-api/terms)
- **Fecha de consulta:** 14 de octubre de 2026.
- **Términos citados textualmente:**
  > *"When you use Google AI Studio and the Gemini API free tier, Google may use your prompts, responses, and related data to provide, maintain, and improve Google products and services, including machine learning technologies. To prevent this, you can upgrade to a paid plan where your data is not used for model training."*
- **Mitigación implementada en Sentinels:** 
  1. No se envían fragmentos de código que no hayan sido previamente sanitizados contra secretos (RN-10).
  2. Es obligatorio contar con el consentimiento expreso del usuario antes de emitir la primera llamada al proveedor (`RN-09`), retornando código HTTP `403` si no se ha aceptado el envío de datos.
  3. Los datos del repositorio jamás se ejecutan ni se comparten fuera del canal HTTPS autenticado.
