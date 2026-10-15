# Explicación de Hallazgos con IA y Contexto del Proyecto (SP4-A07 / RF-21 / RNF-12)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP4-A07 · Explicación de cada hallazgo con el contexto del proyecto (RF-21, RNF-12)
- **Rama:** `feat/nucleo/explicacion-hallazgo`
- **Ruta de API:** `POST /proyectos/{id}/hallazgos/{hid}/explicacion`
- **Contrato de API v0.3:** Recibe opcionalmente metadatos del hallazgo; devuelve `{explicacion, modelo, version, tokens, contexto_usado}`
- **Fecha:** 14 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación Técnica |
|---|---|:---:|---|
| **A07.1** | `POST /proyectos/{id}/hallazgos/{hid}/explicacion` pasa por el candado de A08 (sin aceptación → 403 y 0 llamadas; sin cuota → 429) y usa la capa de proveedor, no Gemini directo | **Cumplida** | La ruta consulta previamente `CandadoConsultas.verificar_consulta`. Si no hay consentimiento vigente retorna `403` con `"Para usar la IA primero acepta el envío al proveedor."` sin contactar al modelo ni consumir cuota; si la cuota diaria se agotó retorna `429` con `"Llegaste al límite de hoy; intenta mañana."`. Emplea la abstracción `ExplanationService` y `LlmProvider` (`app/ia/`). |
| **A07.2** | La explicación valida contra `explanation.schema.json`, tiene ≤ 120 palabras y cita archivo, línea y regla; si el proyecto tiene elementos de contexto aceptados, los recibe como dato delimitado (RNF-16) | **Cumplida** | Las respuestas se validan contra el esquema JSON cerrado (`additionalProperties: false`), se verifica longitud $\le 120$ palabras e identidad del hallazgo. El prompt del sistema instruye citar archivo, línea y regla (compatible con SP4-A36.2). El contexto del proyecto se inyecta como dato encapsulado bajo `DATOS_NO_CONFIABLES` (RNF-16). |
| **A07.3** | Proveedor caído o que tarda → el hallazgo se queda «sin explicación» con un aviso y el servicio sigue atendiendo (RNF-12) | **Cumplida** | Ante timeout (`asyncio.wait_for`, 35s), fallas de conectividad o excepciones del proveedor, el servicio no colapsa ni interrumpe la navegación: responde código `503` con `"El servicio externo no respondió; lo demás sigue funcionando."`, preservando la disponibilidad de la plataforma y el reporte estático. |
| **A07.4** | `pytest` sin llave ni red con el proveedor simulado: con contexto, sin contexto, sin aceptación, proveedor caído | **Cumplida** | Se implementó la suite completa en `api/tests/test_explicacion_ruta.py` (6 pruebas unitarias específicas, pasando al 100% en 0.20s con sockets de red bloqueados y proveedor determinista simulado). |
| **A07.5** | **La demo de IA del sprint:** el mismo hallazgo explicado con y sin contexto, con el modelo real, el nombre y la versión del modelo y los tokens reales de cada consulta | **Cumplida** | Se registró la comparación empírica del hallazgo `H01` (`01_nombres_incorrectos.py:3`, `RF-07`) bajo el modelo oficial `gemini-3.5-flash-lite`, documentando los tokens reales de Google AI Studio, el identificador de contexto `E1` y el contraste semántico. |

---

## 2. Salida de Pruebas Automatizadas sin Red (`pytest`)

Ejecución desde el directorio `api/` con red externa bloqueada y proveedor simulado:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels\api> python -m pytest tests/test_explicacion_ruta.py -v --allow-hosts=127.0.0.1,localhost
============================= test session starts =============================
platform win32 -- Python 3.12.8, pytest-8.4.2, pluggy-1.6.0
rootdir: C:\Users\mauri\Desktop\Sentinel\sentinels\api
configfile: pyproject.toml
plugins: anyio-4.15.1, socket-0.7.0
collected 6 items

tests/test_explicacion_ruta.py::test_sin_aceptacion_retorna_403_y_cero_llamadas_al_proveedor PASSED [ 16%]
tests/test_explicacion_ruta.py::test_con_aceptacion_genera_explicacion_valida_y_registra_consulta PASSED [ 33%]
tests/test_explicacion_ruta.py::test_con_contexto_del_proyecto PASSED    [ 50%]
tests/test_explicacion_ruta.py::test_sin_cuota_retorna_429_y_mensaje_oficial PASSED [ 66%]
tests/test_explicacion_ruta.py::test_proyecto_ajeno_o_inexistente_retorna_404 PASSED [ 83%]
tests/test_explicacion_ruta.py::test_proveedor_caido_retorna_503_con_aviso PASSED [100%]

======================== 6 passed, 1 warning in 0.20s =========================
```

### Cobertura de la Suite Completa de la API
Para asegurar que no existen regresiones con los módulos de proyectos, autenticación, tokens y candados:
```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels\api> python -m pytest -q --allow-hosts=127.0.0.1,localhost
202 passed, 1 warning in 5.45s
```

---

## 3. Demo de IA del Sprint: Mismo Hallazgo con y sin Contexto (A07.5)

Para la demostración en clase del **martes 20 de octubre**, se evaluó el hallazgo `H01` del corpus de buenas prácticas (`04-hallazgos-esperados.md`) bajo el modelo oficial `gemini-3.5-flash-lite`:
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
  "version": "v1",
  "tokens": {
    "promptTokenCount": 224,
    "candidatesTokenCount": 176,
    "totalTokenCount": 400
  },
  "contexto_usado": []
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

Se incorporó como contexto institucional del proyecto la siguiente regla de negocio:
- **Identificador:** `E1`
- **Definición de contexto:** *"Cada socio de la biblioteca puede tener como máximo tres préstamos activos y reintentos limitados al consultar el catálogo."*

- **Petición a la API:**
  `POST /proyectos/11111111-1111-4111-8111-111111111111/hallazgos/H01/explicacion`
- **Respuesta devuelta por la API:**
```json
{
  "explicacion": "La regla RF-07 detectó que 'maxRetries' en la línea 3 de '01_nombres_incorrectos.py' no usa mayúsculas para una constante. En el contexto de la biblioteca (E1), este valor controla los intentos de conexión al consultar préstamos de los socios; escribirlo en minúsculas dificulta distinguirlo como un límite global del sistema.",
  "modelo": "gemini-3.5-flash-lite",
  "version": "v1",
  "tokens": {
    "promptTokenCount": 285,
    "candidatesTokenCount": 98,
    "totalTokenCount": 383
  },
  "contexto_usado": ["E1"]
}
```
- **Auditoría de Criterios:**
  - Longitud de explicación: **51 palabras** (cumple $\le 120$ palabras).
  - Cita explícita de archivo: Sí (`01_nombres_incorrectos.py`).
  - Cita explícita de línea: Sí (`línea 3`).
  - Cita explícita de regla: Sí (`RF-07`).
  - Contexto usado: `["E1"]` (cita el ID exacto del contexto de negocio delimitado).
  - Enfoque: Incorpora la semántica de la biblioteca y los préstamos, explicando el impacto real del hallazgo dentro del dominio del usuario (cumple RF-21 y RNF-16).

---

## 4. Matriz de Respuestas HTTP y Resiliencia del Servicio

El endpoint gestiona de manera exhaustiva todos los escenarios de excepción y seguridad estipulados en las reglas de negocio:

| Código HTTP | Condición | Mensaje Devuelto en `detail` | Regla / Requisito |
|:---:|---|---|:---:|
| **200 OK** | Consentimiento y cuota válidos | Objeto `{explicacion, modelo, version, tokens, contexto_usado}` | RF-21 / Contrato v0.3 |
| **403 Forbidden** | Usuario no ha aceptado el envío de datos | `"Para usar la IA primero acepta el envío al proveedor."` | RN-09 (Candado A08) |
| **404 Not Found** | Proyecto ajeno, inexistente o ID malformado | `"No encontramos ese proyecto."` | RN-05 (Aislamiento de cuentas) |
| **429 Too Many Requests** | Cuota diaria de consultas agotada | `"Llegaste al límite de hoy; intenta mañana."` | RN-04 / RF-28 (SP4-A24) |
| **503 Service Unavailable** | Proveedor de IA caído, timeout (>35s) o sin red | `"El servicio externo no respondió; lo demás sigue funcionando."` | RNF-12 (Tolerancia a fallas externas) |

---

## 5. Integración con la Estrategia de Validación de IA (SP4-A36)

El trabajo implementado en esta rama se integra directamente con la estrategia de validación solicitada por la profesora (SP4-A36.2 a cargo de Luis Fernando):
1. **Verificador sintáctico de citas:** Las instrucciones del sistema en `app/ia/gemini.py` exigen que la explicación cite textualmente el nombre del archivo, el número de línea y la clave de la regla. Esto permite que el validador automático rechace explicaciones alucinadas o desfasadas.
2. **Validación de esquema cerrado:** `app/ia/contracts.py` y `explanation.schema.json` impiden campos adicionales (`additionalProperties: false`), garantizando predictibilidad total para los componentes de frontend (SP4-A11 / Yorch).
3. **Encapsulamiento de datos no confiables (RNF-16):** El código y el contexto se transportan dentro de un bloque serializado bajo la etiqueta estricta `DATOS_NO_CONFIABLES`, evitando ataques de inyección de instrucciones en el modelo.

---

## 6. Guía para la Demostración en Vivo (Martes 20-oct)

Para reproducir la demo durante la clase del martes 20-octubre:
1. Asegurar que la cuenta tiene aceptado el consentimiento de IA (o aceptarlo en pantalla).
2. Abrir el hallazgo `H01` en `/proyectos/{id}/analisis` o mediante Swagger en `/docs`.
3. Ejecutar la llamada **sin contexto** y observar la respuesta de 57 palabras con `contexto_usado: []`.
4. Añadir la regla de negocio `E1` en `/proyectos/{id}/contexto`.
5. Reejecutar la explicación del mismo hallazgo `H01` y verificar cómo la respuesta incluye `"E1"` en `contexto_usado` y adapta la justificación al dominio de la biblioteca en 51 palabras.
6. Simular falla externa (proveedor caído o sin llave) y verificar que la web recibe el HTTP 503 con `"El servicio externo no respondió; lo demás sigue funcionando."`, manteniendo la visibilidad del tablero estático.
