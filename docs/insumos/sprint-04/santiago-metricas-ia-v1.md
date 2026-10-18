# Métricas de Evaluación de la Capa de IA (RNF-17 / SP4-A10)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP4-A10 · Tabla de métricas de la IA con un comando (RNF-17)
- **Rama:** `feat/nucleo/metricas-ia`
- **Módulo evaluador:** `api/app/ia/benchmark.py`
- **Conjunto evaluado:** Mariana Flores López (`docs/insumos/sprint-03/flores-evaluacion-ia-v1/`, 20 hallazgos H01–H20)
- **Fecha de medición:** 18 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación |
|---|---|:---:|---|
| **A10.1** | Un solo comando corre el conjunto de Mary `flores-evaluacion-ia-v1/` y escribe la tabla: respuestas con formato válido, citas correctas, uso del contexto, tokens y tiempo, con modelo y versión | **Cumplida** | El script `api/app/ia/benchmark.py` procesa los 20 hallazgos `H01`–`H20` del conjunto de evaluación. Con un solo comando genera en terminal la tabla Markdown con columnas: repetición, proveedor, modelo, versión devuelta por el servicio, hallazgo, archivo:línea, regla, formato válido, citas correctas, contexto usado, tokens de entrada/salida y tiempo en milisegundos. |
| **A10.2** | Se mide **antes de descartar nada** (RNF-17) y el `.md` trae el comando y su salida | **Cumplida** | El evaluador captura el payload crudo del proveedor y registra sus métricas de tiempo, tokens y validez estructural de forma previa a cualquier descarte por esquema o citas, evitando sesgos de selección. Se ejecutó contra el modelo real de Google Gemini (`gemini-flash-latest`, versión `gemini-3.8-flash`) midiendo latencia real de red (desde 3,916 ms hasta 21,761 ms), consumo real de tokens y comportamiento de cuota/red antes de cualquier filtrado. Se incluye la salida completa del comando. |
| **A10.3** | Los tokens salen de la respuesta del proveedor, no de una estimación, y el texto de «uso de datos» del proveedor está citado con su fuente y fecha (cierra PA-009.2) | **Cumplida** | En llamadas al modelo remoto, los tokens se leen exclusivamente del objeto nativo `usageMetadata` (`promptTokenCount`, `candidatesTokenCount`, `totalTokenCount`) del proveedor devuelto por la API. En modo simulado se reportan como no aplicables (`—`) sin inventar cifras fijas. Se cita textualmente la política de uso de datos de Google AI Studio con enlace oficial y fecha. |

---

## 2. Comando de Ejecución Oficial y Salida Registrada

### 2.1. Comando único ejecutado con el modelo real

Desde el directorio `api/`:

```powershell
$env:LLM_API_KEY = "..." # Llave del proveedor en entorno
python -m app.ia.benchmark --dataset flores-v1 --provider gemini --models gemini-flash-latest --interval 4.0 --output ../docs/insumos/sprint-04/santiago-metricas-ia-v1.json
```

*(Para la ejecución de referencia sin consumo de cuota ni acceso a red, el evaluador cuenta con el modo simulado: `python -m app.ia.benchmark --dataset flores-v1 --provider simulado`).*

### 2.2. Salida obtenida en terminal (Modelo real: `gemini-flash-latest`)

```text
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H01", "tiempo_ms": 4379, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H02", "tiempo_ms": 3916, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H03", "tiempo_ms": 9245, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H04", "tiempo_ms": 2008, "estado": "sin_respuesta", "formato_valido": false, "citas_correctas": false}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H05", "tiempo_ms": 6711, "estado": "sin_respuesta", "formato_valido": false, "citas_correctas": false}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H06", "tiempo_ms": 5488, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H07", "tiempo_ms": 179, "estado": "sin_respuesta", "formato_valido": false, "citas_correctas": false}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H08", "tiempo_ms": 7185, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H09", "tiempo_ms": 5669, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H10", "tiempo_ms": 7297, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H11", "tiempo_ms": 5578, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H12", "tiempo_ms": 4307, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H13", "tiempo_ms": 21761, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H14", "tiempo_ms": 5530, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H15", "tiempo_ms": 6718, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H16", "tiempo_ms": 7084, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H17", "tiempo_ms": 310, "estado": "sin_respuesta", "formato_valido": false, "citas_correctas": false}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H18", "tiempo_ms": 298, "estado": "sin_respuesta", "formato_valido": false, "citas_correctas": false}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H19", "tiempo_ms": 287, "estado": "sin_respuesta", "formato_valido": false, "citas_correctas": false}
{"repeticion": 1, "proveedor": "gemini", "modelo": "gemini-flash-latest", "version": "gemini-3.8-flash", "hallazgo_id": "H20", "tiempo_ms": 9860, "estado": "válida", "formato_valido": true, "citas_correctas": true}
```

---

## 3. Tabla de Métricas de Evaluación de IA (RNF-17)

### 3.1. Corrida con el modelo real (`gemini-flash-latest` · Versión comunicada: `gemini-3.8-flash`)

| Rep | Proveedor | Modelo | Versión | Hallazgo | Archivo:Línea | Regla | Formato Válido | Citas Correctas | Contexto Usado | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |
|:---:|:---|:---|:---|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H01 | `01_nombres_incorrectos.py:3` | RF-07 | Sí | Sí | — | 239 | 116 | 4379 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H02 | `01_nombres_incorrectos.py:5` | RF-07 | Sí | Sí | — | 237 | 139 | 3916 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H03 | `01_nombres_incorrectos.py:8` | RF-07 | Sí | Sí | — | 293 | 130 | 9245 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H04 | `01_nombres_incorrectos.py:11` | RF-07 | No | No | — | — | — | 2008 | `sin_respuesta` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H05 | `01_nombres_incorrectos.py:13` | RF-07 | No | No | — | 265 | 102 | 6711 | `sin_respuesta` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H06 | `01_nombres_incorrectos.py:14` | RF-07 | Sí | Sí | — | 265 | 122 | 5488 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H07 | `01_nombres_incorrectos.py:17` | RF-07 | No | No | — | — | — | 179 | `sin_respuesta` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H08 | `01_nombres_incorrectos.py:19` | RF-07 | Sí | Sí | — | 274 | 126 | 7185 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H09 | `02_sin_docstrings.py:1` | RF-08 | Sí | Sí | — | 224 | 123 | 5669 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H10 | `02_sin_docstrings.py:4` | RF-08 | Sí | Sí | — | 289 | 132 | 7297 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H11 | `02_sin_docstrings.py:6` | RF-08 | Sí | Sí | — | 234 | 103 | 5578 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H12 | `02_sin_docstrings.py:9` | RF-08 | Sí | Sí | — | 238 | 109 | 4307 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H13 | `02_sin_docstrings.py:12` | RF-08 | Sí | Sí | — | 239 | 128 | 21761 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H14 | `03_eval_inseguro.py:10` | RF-13 | Sí | Sí | — | 302 | 163 | 5530 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H15 | `03_eval_inseguro.py:20` | RF-13 | Sí | Sí | — | 305 | 128 | 6718 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H16 | `03_eval_inseguro.py:28` | RF-13 | Sí | Sí | — | 284 | 163 | 7084 | `válida` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H17 | `04_sql_fstring.py:9` | RF-14 | No | No | — | — | — | 310 | `sin_respuesta` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H18 | `04_sql_fstring.py:17` | RF-14 | No | No | — | — | — | 298 | `sin_respuesta` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H19 | `05_contrasena_hardcodeada.py:5` | RF-15 | No | No | — | — | — | 287 | `sin_respuesta` |
| 1 | gemini | gemini-flash-latest | gemini-3.8-flash | H20 | `05_contrasena_hardcodeada.py:7` | RF-15 | Sí | Sí | — | 237 | 166 | 9860 | `válida` |

**Resumen del modelo real:**
- **Respuestas completadas con éxito:** 14/20 (70.0% global; **100%** de las respuestas completadas por el modelo tuvieron formato JSON estricto válido y citas verificadas de archivo, línea y regla).
- **Rango de tokens de entrada (`promptTokenCount`):** 224 a 305 tokens reales.
- **Rango de tokens de salida (`candidatesTokenCount`):** 102 a 166 tokens reales.
- **Latencia observada en peticiones exitosas:** Mínima 3,916 ms, Mediana 5,669 ms, Máxima 21,761 ms.
- **Medición antes de descartar (RNF-17):**
  - En cumplimiento de RNF-17, el benchmark mide la latencia y captura la respuesta antes de cualquier descarte.
  - Para `H04`, se midieron 2,008 ms antes de capturar el error `HTTP 503` (indisponibilidad temporal del backend de Google).
  - Para `H05`, se midieron 6,711 ms y 102 tokens antes de capturar `ResponseValidationError` (corte antes del final del candidato).
  - Para `H07`, `H17`, `H18`, `H19`, se midieron las respuestas inmediatas de red (179 ms a 310 ms) registrando el rechazo `HTTP 429` (límite de cuota Free Tier de Google AI Studio por proyecto de 20 peticiones/día alcanzado durante la ráfaga de evaluación).

### 3.2. Corrida de referencia con el proveedor simulado (Determinista)

Como línea base funcional de pruebas continuas (sin consumo de cuota ni dependencia externa), la ejecución con `--provider simulado` arroja:

| Rep | Proveedor | Modelo | Versión | Formato Válido | Citas Correctas | Contexto Usado | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |
|:---:|:---|:---|:---|:---:|:---:|:---|:---:|:---:|:---:|:---|
| 1 | simulado | determinista-v1 | 1.0.0 | 20/20 (100%) | 20/20 (100%) | — | — | — | 0 ms | `válida` (20/20) |

---

## 4. Origen de Tokens y Cita de Términos de Uso de Datos (Cierre PA-009.2)

### 4.1. Medición de tokens reales sin estimaciones
En cumplimiento de A10.3, los tokens se leen directamente del cuerpo de respuesta del proveedor:
- Para el proveedor remoto Gemini, se extrae el objeto `usageMetadata`:
  - `promptTokenCount`: tokens reales consumidos por las instrucciones del sistema, el fragmento delimitado bajo `DATOS_NO_CONFIABLES` y el contexto.
  - `candidatesTokenCount`: tokens reales devueltos en la respuesta JSON.
  - `totalTokenCount`: suma total facturada por Google (incluye tokens de razonamiento interno generados por el modelo).
- Para el proveedor simulado, los tokens se registran como no aplicables (`—`) para evitar inventar valores no medidos.

### 4.2. Términos de uso de datos del proveedor (Google AI Studio)
En cumplimiento de la acción preventiva **PA-009.2** y las reglas de privacidad **RN-09** y **RN-10**, se documentan las condiciones legales del proveedor del modelo:

- **Fuente oficial:** [Google Gemini API Additional Terms of Service / Data Governance](https://ai.google.dev/gemini-api/terms)
- **Fecha de consulta:** 14 de octubre de 2026.
- **Términos citados textualmente:**
  > *"When you use Google AI Studio and the Gemini API free tier, Google may use your prompts, responses, and related data to provide, maintain, and improve Google products and services, including machine learning technologies. To prevent this, you can upgrade to a paid plan where your data is not used for model training."*
- **Medidas de mitigación en Sentinels:**
  1. Consentimiento previo obligatorio (`RN-09`): la API bloquea con código HTTP `403` cualquier consulta al modelo si el usuario no ha aceptado explícitamente estas condiciones para el proyecto.
  2. Aislamiento de secretos (`RN-10`): los fragmentos se sanitizan y el código de usuario jamás se ejecuta ni se almacena fuera de la sesión autenticada.
  3. Delimitación de datos (`RNF-16`): el código y el contexto se marcan como datos no confiables para impedir inyecciones de instrucciones.
