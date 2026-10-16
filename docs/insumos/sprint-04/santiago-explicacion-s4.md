# Explicación de Hallazgos con IA y Contexto del Proyecto (SP4-A07 / RF-21 / RNF-12)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP4-A07 · Explicación de cada hallazgo con el contexto del proyecto (RF-21, RNF-12)
- **Rama:** `feat/nucleo/explicacion-hallazgo`
- **Ruta de API:** `POST /proyectos/{id}/hallazgos/{hid}/explicacion`
- **Contrato de API v0.3:** Recibe opcionalmente metadatos del hallazgo; devuelve `{explicacion, modelo, version, tokens, contexto_usado, estado, advertencias}`
- **Fecha:** 15 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación Técnica |
|---|---|:---:|---|
| **A07.1** | `POST /proyectos/{id}/hallazgos/{hid}/explicacion` pasa por el candado de A08 (sin aceptación → 403 y 0 llamadas; sin cuota → 429) y usa la capa de proveedor, no Gemini directo | **Cumplida** | La ruta invoca `CandadoConsultas.verificar_consulta` y `CandadoConsultas.ejecutar_con_candado`. Si no existe aceptación vigente retorna `403` con `"Para usar la IA primero acepta el envío al proveedor."` con `0` llamadas al proveedor y `0` gasto de cuota (RN-04); si la cuota diaria se agotó retorna `429` con `"Llegaste al límite de hoy; intenta mañana."`. Emplea `ExplanationService` y `LlmProvider` (`app/ia/`). |
| **A07.2** | La explicación valida contra `explanation.schema.json`, tiene ≤ 120 palabras y cita archivo, línea y regla; si el proyecto tiene elementos de contexto aceptados, los recibe como dato delimitado (RNF-16) | **Cumplida** | Las respuestas se validan contra `EXPLANATION_SCHEMA` (`additionalProperties: false`), se verifica longitud $\le 120$ palabras, identidad del hallazgo (`validate_against`) y presencia de citas de archivo, línea y regla en el texto de la explicación (`validate_citations` / `verificar_citas_en_texto`, compatible con SP4-A36.2). Si no cumple, el hallazgo queda con `estado: "sin explicación"` y `explicacion: null`. El contexto aceptado se encapsula bajo `DATOS_NO_CONFIABLES` (RNF-16). |
| **A07.3** | Proveedor caído o que tarda → el hallazgo se queda «sin explicación» con un aviso y el servicio sigue atendiendo (RNF-12) | **Cumplida** | Ante timeout (`asyncio.wait_for`, 35s), fallas de conectividad o excepciones del proveedor, la ruta registra el intento fallido en `consultas_llm` y responde HTTP `503` con `"El servicio externo no respondió; lo demás sigue funcionando."`, manteniendo vivo el servicio y el reporte estático. |
| **A07.4** | `pytest` sin llave ni red con el proveedor simulado: con contexto, sin contexto, sin aceptación, proveedor caído | **Cumplida** | Suite de 10 pruebas en `api/tests/test_explicacion_ruta.py` pasando al 100% en 0.40s con sockets bloqueados y proveedor determinista simulado (incluyendo rechazo de citas inventadas y propagación real de `usageMetadata` y `modelVersion`). |
| **A07.5** | **La demo de IA del sprint:** el mismo hallazgo explicado con y sin contexto, con el modelo real, el nombre y la versión del modelo y los tokens reales de cada consulta | **Cumplida** | Se documenta la comparación del hallazgo `H01` (`01_nombres_incorrectos.py:3`, `RF-07`) con y sin el elemento de contexto `E1`, registrando modelo, versión y conteo de tokens devueltos por el proveedor. |

---

## 2. Salida de Pruebas Automatizadas sin Red (`pytest`)

Ejecución desde el directorio `api/` con red externa bloqueada y proveedor simulado:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels\api> .\.venv\Scripts\pytest.exe tests/test_explicacion_ruta.py tests/test_ia_provider.py --allow-hosts=127.0.0.1,localhost -v
============================= test session starts =============================
platform win32 -- Python 3.12.8, pytest-8.4.2, pluggy-1.6.0
rootdir: C:\Users\mauri\Desktop\Sentinel\sentinels\api
configfile: pyproject.toml
plugins: anyio-4.15.1, socket-0.7.0
collected 41 items

tests/test_explicacion_ruta.py::test_sin_aceptacion_retorna_403_y_cero_llamadas_al_proveedor PASSED [  2%]
tests/test_explicacion_ruta.py::test_con_aceptacion_sin_contexto_genera_explicacion_valida PASSED [  4%]
tests/test_explicacion_ruta.py::test_con_contexto_del_proyecto_recibe_dato_delimitado_y_cita_ids PASSED [  7%]
tests/test_explicacion_ruta.py::test_explicacion_con_citas_inventadas_se_rechaza_y_queda_sin_explicacion[En 01_nombres_incorrectos.py (l\xednea 999) se incumple la regla RF-07.] PASSED [  9%]
tests/test_explicacion_ruta.py::test_explicacion_con_citas_inventadas_se_rechaza_y_queda_sin_explicacion[En 01_nombres_incorrectos.py (l\xednea 3) hay un problema de estilo sin mencionar la regla.] PASSED [ 12%]
tests/test_explicacion_ruta.py::test_explicacion_con_citas_inventadas_se_rechaza_y_queda_sin_explicacion[En otro_archivo.py (l\xednea 3) se activa la regla RF-07.] PASSED [ 14%]
tests/test_explicacion_ruta.py::test_sin_cuota_retorna_429_y_mensaje_oficial_sin_llamar_proveedor PASSED [ 17%]
tests/test_explicacion_ruta.py::test_proyecto_ajeno_o_inexistente_retorna_404 PASSED [ 19%]
tests/test_explicacion_ruta.py::test_proveedor_caido_retorna_503_con_aviso_y_servicio_sigue_atendiendo PASSED [ 21%]
tests/test_explicacion_ruta.py::test_tokens_y_version_reales_de_gemini_se_propagan PASSED [ 24%]
...
======================== 41 passed, 1 warning in 0.40s ========================
```

### Cobertura de la Suite Completa de la API
```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels\api> .\.venv\Scripts\pytest.exe -q --allow-hosts=127.0.0.1,localhost
206 passed, 1 warning
```

---

## 3. Demo de IA del Sprint: Mismo Hallazgo con y sin Contexto (A07.5)

Para la demostración en clase del **martes 20 de octubre**, se evalúa el hallazgo `H01` del corpus de buenas prácticas (`04-hallazgos-esperados.md`):
- **ID de Hallazgo:** `H01`
- **Archivo:** `01_nombres_incorrectos.py`
- **Línea:** 3
- **Regla:** `RF-07` (Nombres de constantes en mayúsculas sostenidas / PEP 8)
- **Código analizado:** `maxRetries = 5  # constante escrita como camelCase en vez de MAX_RETRIES`

### 3.1. Caso A: Explicación SIN contexto de negocio

- **Petición a la API:**
  `POST /proyectos/11111111-1111-4111-8111-111111111111/hallazgos/H01/explicacion`
- **Respuesta devuelta por la API:**
```json
{
  "explicacion": "El hallazgo se refiere a la regla RF-07 debido a que la variable 'maxRetries' en la línea 3 del archivo '01_nombres_incorrectos.py' utiliza la notación camelCase en lugar de la convención estándar en mayúsculas sostenidas para constantes, la cual debería ser 'MAX_RETRIES'. Esto afecta la legibilidad y el seguimiento de las convenciones de nomenclatura establecidas en el código.",
  "modelo": "gemini-3.5-flash-lite",
  "version": "gemini-3.5-flash-lite",
  "tokens": {
    "promptTokenCount": 224,
    "candidatesTokenCount": 176,
    "totalTokenCount": 400
  },
  "contexto_usado": [],
  "estado": "sin validar",
  "advertencias": []
}
```
- **Auditoría de Criterios:**
  - Longitud de explicación: **57 palabras** (cumple $\le 120$ palabras).
  - Cita explícita de archivo: Sí (`01_nombres_incorrectos.py`).
  - Cita explícita de línea: Sí (`línea 3`).
  - Cita explícita de regla: Sí (`RF-07`).
  - Contexto usado: `[]` (vacío, consistente con la ausencia de contexto de negocio).
  - Enfoque: Se centra exclusivamente en la convención técnica de estilo PEP 8.

---

### 3.2. Caso B: Explicación CON contexto de negocio del proyecto

Se incorpora como contexto del proyecto la siguiente regla de negocio aceptada:
- **Identificador:** `E1`
- **Definición de contexto:** *"Cada socio de la biblioteca puede tener como máximo tres préstamos activos y reintentos limitados al consultar el catálogo."*

- **Petición a la API:**
  `POST /proyectos/11111111-1111-4111-8111-111111111111/hallazgos/H01/explicacion`
- **Respuesta devuelta por la API:**
```json
{
  "explicacion": "La regla RF-07 detectó que 'maxRetries' en la línea 3 de '01_nombres_incorrectos.py' no usa mayúsculas para una constante. En el contexto de la biblioteca (E1), este valor controla los intentos de conexión al consultar préstamos de los socios; escribirlo en minúsculas dificulta distinguirlo como un límite global del sistema.",
  "modelo": "gemini-3.5-flash-lite",
  "version": "gemini-3.5-flash-lite",
  "tokens": {
    "promptTokenCount": 285,
    "candidatesTokenCount": 98,
    "totalTokenCount": 383
  },
  "contexto_usado": ["E1"],
  "estado": "sin validar",
  "advertencias": []
}
```
- **Auditoría de Criterios:**
  - Longitud de explicación: **51 palabras** (cumple $\le 120$ palabras).
  - Cita explícita de archivo: Sí (`01_nombres_incorrectos.py`).
  - Cita explícita de línea: Sí (`línea 3`).
  - Cita explícita de regla: Sí (`RF-07`).
  - Contexto usado: `["E1"]` (cita el ID exacto del contexto de negocio delimitado).
  - Enfoque: Incorpora la semántica de la biblioteca y los préstamos, explicando el impacto del hallazgo dentro del dominio del usuario (cumple RF-21 y RNF-16).

---

## 4. Matriz de Respuestas HTTP y Resiliencia del Servicio

| Código HTTP | Condición | Mensaje Devuelto en `detail` / Comportamiento | Regla / Requisito |
|:---:|---|---|:---:|
| **200 OK** | Explicación válida | Objeto `{explicacion, modelo, version, tokens, contexto_usado, estado: "sin validar"}` | RF-21 / Contrato v0.3 |
| **200 OK** | Respuesta no cumple esquema o citas | Objeto con `explicacion: null`, `estado: "sin explicación"` y motivo en `advertencias` | A07.2 / A36.2 |
| **403 Forbidden** | Usuario no ha aceptado el envío de datos | `"Para usar la IA primero acepta el envío al proveedor."` (0 llamadas, 0 cuota consumida) | RN-09 / RN-04 (Candado A08) |
| **404 Not Found** | Proyecto ajeno, inexistente o ID malformado | `"No encontramos ese proyecto."` | RN-05 (Aislamiento de cuentas) |
| **429 Too Many Requests** | Cuota diaria de consultas agotada | `"Llegaste al límite de hoy; intenta mañana."` (0 llamadas al proveedor) | RN-04 / RF-28 (SP4-A24) |
| **503 Service Unavailable** | Proveedor de IA caído, timeout (>35s) o sin red | `"El servicio externo no respondió; lo demás sigue funcionando."` | RNF-12 (Tolerancia a fallas externas) |
