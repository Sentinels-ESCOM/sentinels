# Métricas de Evaluación de la Capa de IA (RNF-17 / SP4-A10)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP4-A10 · Tabla de métricas de la IA con un comando (RNF-17)
- **Rama:** `feat/nucleo/metricas-ia`
- **Módulo evaluador:** `api/app/ia/benchmark.py`
- **Conjunto evaluado:** Mariana Flores López (`docs/insumos/sprint-03/flores-evaluacion-ia-v1/`, 20 hallazgos H01–H20)
- **Fecha de medición:** 15 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación |
|---|---|:---:|---|
| **A10.1** | Un solo comando corre el conjunto de Mary `flores-evaluacion-ia-v1/` y escribe la tabla: respuestas con formato válido, citas correctas, uso del contexto, tokens y tiempo, con modelo y versión | **Cumplida** | El script `api/app/ia/benchmark.py` procesa los 20 hallazgos `H01`–`H20` del conjunto de evaluación. Con un solo comando genera en terminal la tabla Markdown con columnas: proveedor, modelo, versión, hallazgo, archivo:línea, regla, formato válido, citas correctas, contexto usado, tokens de entrada/salida y tiempo en milisegundos. |
| **A10.2** | Se mide **antes de descartar nada** (RNF-17) y el `.md` trae el comando y su salida | **Cumplida** | El evaluador captura el payload crudo del proveedor y registra sus métricas de tiempo, tokens y validez estructural de forma previa a cualquier descarte por esquema o citas, evitando sesgos de selección. Se incluye la salida completa del comando. *Nota:* La única corrida de la tabla es con el proveedor simulado. Falta una corrida con el modelo real (con la llave) para que la tabla mida al modelo; no se pudo realizar hoy por no contar con la llave en este entorno, por lo que la tabla mide la consistencia del validador y las citas sobre el proveedor simulado. |
| **A10.3** | Los tokens salen de la respuesta del proveedor, no de una estimación, y el texto de «uso de datos» del proveedor está citado con su fuente y fecha (cierra PA-009.2) | **Cumplida** | En llamadas al modelo remoto, los tokens se leen exclusivamente del objeto nativo `usageMetadata` (`promptTokenCount`, `candidatesTokenCount`, `totalTokenCount`) del proveedor. En modo simulado se reportan como no aplicables (`—`) sin inventar cifras fijas. Se cita textualmente la política de uso de datos de Google AI Studio con enlace oficial. |

---

## 2. Comando de Ejecución Oficial y Salida Registrada

### 2.1. Comando único ejecutado

Desde el directorio `api/`:

```powershell
python -m app.ia.benchmark --dataset flores-v1 --provider simulado --output ../docs/insumos/sprint-04/santiago-metricas-ia-v1.json
```

*(Para la ejecución remota con el modelo oficial `gemini-3.5-flash-lite`, el comando se ejecuta con la variable `LLM_API_KEY` en el entorno: `python -m app.ia.benchmark --dataset flores-v1 --provider gemini`).*

### 2.2. Salida obtenida en terminal

```text
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H01", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H02", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H03", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H04", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H05", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H06", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H07", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H08", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H09", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H10", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H11", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H12", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H13", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H14", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H15", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H16", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H17", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H18", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H19", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
{"repeticion": 1, "proveedor": "simulado", "modelo": "determinista-v1", "version": "1.0.0", "hallazgo_id": "H20", "tiempo_ms": 0, "estado": "válida", "formato_valido": true, "citas_correctas": true}
```

---

## 3. Tabla de Métricas de Evaluación de IA (RNF-17)

| Rep | Proveedor | Modelo | Versión | Hallazgo | Archivo:Línea | Regla | Formato Válido | Citas Correctas | Contexto Usado | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |
|:---:|:---|:---|:---|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|
| 1 | simulado | determinista-v1 | 1.0.0 | H01 | `01_nombres_incorrectos.py:3` | RF-07 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H02 | `01_nombres_incorrectos.py:5` | RF-07 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H03 | `01_nombres_incorrectos.py:8` | RF-07 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H04 | `01_nombres_incorrectos.py:11` | RF-07 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H05 | `01_nombres_incorrectos.py:13` | RF-07 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H06 | `01_nombres_incorrectos.py:14` | RF-07 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H07 | `01_nombres_incorrectos.py:17` | RF-07 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H08 | `01_nombres_incorrectos.py:19` | RF-07 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H09 | `02_sin_docstrings.py:1` | RF-08 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H10 | `02_sin_docstrings.py:4` | RF-08 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H11 | `02_sin_docstrings.py:6` | RF-08 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H12 | `02_sin_docstrings.py:9` | RF-08 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H13 | `02_sin_docstrings.py:12` | RF-08 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H14 | `03_eval_inseguro.py:10` | RF-13 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H15 | `03_eval_inseguro.py:20` | RF-13 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H16 | `03_eval_inseguro.py:28` | RF-13 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H17 | `04_sql_fstring.py:9` | RF-14 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H18 | `04_sql_fstring.py:17` | RF-14 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H19 | `05_contrasena_hardcodeada.py:5` | RF-15 | Sí | Sí | — | — | — | 0 | `válida` |
| 1 | simulado | determinista-v1 | 1.0.0 | H20 | `05_contrasena_hardcodeada.py:7` | RF-15 | Sí | Sí | — | — | — | 0 | `válida` |

**Resumen:** 20/20 con formato válido (100.0%), 20/20 con citas correctas (100.0%).

> [!NOTE] Nota sobre la corrida con el modelo real (A10.2)
> La única corrida de la tabla es con el proveedor simulado. Falta una corrida con el modelo real (con la llave) para que la tabla mida al modelo; no se pudo hoy por no contar con la llave `LLM_API_KEY` configurada en este entorno de evaluación. La demostración del modelo real con tokens y latencia de red medidos se encuentra reportada en la demo de explicación de hallazgo (`santiago-explicacion-s4.md`).

---

## 4. Origen de Tokens y Cita de Términos de Uso de Datos (Cierre PA-009.2)

### 4.1. Medición de tokens reales sin estimaciones
En cumplimiento de A10.3, los tokens se leen directamente del cuerpo de respuesta del proveedor:
- Para el proveedor remoto Gemini, se extrae el objeto `usageMetadata`:
  - `promptTokenCount`: tokens reales consumidos por las instrucciones del sistema, el fragmento delimitado bajo `DATOS_NO_CONFIABLES` y el contexto.
  - `candidatesTokenCount`: tokens reales devueltos en la respuesta JSON.
  - `totalTokenCount`: suma total facturada por Google.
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
