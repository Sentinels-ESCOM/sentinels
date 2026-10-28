# Insumo SP6-A20 · Contrato de la API v0.5

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Martes 27 de octubre de 2026, 19:00 (entrega adelantada; límite jueves 29-oct 20:00 🕗)  
**Carga:** M (2 puntos)  
**Rama:** `feat/plataforma/contrato-v05`  
**Archivos entregados:**
- `docs/insumos/sprint-06/toribio-api-v0-5.yaml` (Contrato OpenAPI v0.5)
- `api/app/motor/resumen.schema.json` y `api/app/ia/resumen.schema.json` (Esquema de resumen y priorización)
- `api/app/motor/regla-ahora.schema.json` y `api/app/ia/regla-ahora.schema.json` (Esquema de evaluación de regla ad-hoc)
- `api/app/esquemas_s6.py` (Validadores de esquemas en Python)
- `api/tests/test_resumen_schema.py` (Suite de pruebas automatizadas de resumen)
- `api/tests/test_regla_ahora_schema.py` (Suite de pruebas automatizadas de regla-ahora)

---

## 1. Resumen de lo entregado

En cumplimiento de la actividad bloqueante **SP6-A20**, se entrega la versión 0.5 del contrato de la API y los esquemas JSON correspondientes para dar soporte a las dos nuevas capacidades de inteligencia artificial del Sprint 6:

### 1.1 `toribio-api-v0-5.yaml` (SP6-A20.1 🕗)
Mantiene la totalidad de las rutas de la versión 0.4 e incorpora:

1. **`POST /proyectos/{id}/analisis/{aid}/resumen` (RF-34, SP6-A06, SP6-A07):**
   - Resumen ejecutivo del diagnóstico (≤ 200 palabras) y priorización de hasta 5 hallazgos críticos/principales para atender primero, cada uno con su justificación técnica (`prioridad: [{hallazgo_id, razon}]`).
   - Pasa por el candado de aceptación de IA (RN-09) y el consumo de cuota diaria (RN-04).
   - Códigos de respuesta especificados:
     - `200 OK`: Devuelve `{resumen, prioridad: [{hallazgo_id, razon}], modelo, version, tokens}` cumpliendo con `resumen.schema.json`.
     - `401 Unauthorized`: Sin sesión o token inválido.
     - `403 Forbidden`: Sin aceptación vigente de envío al modelo de IA («Falta aceptar el envío a la IA»).
     - `404 Not Found`: Proyecto o análisis no encontrado (o ajeno al usuario, RN-05).
     - `422 Unprocessable Entity`: Análisis sin datos analizables o estado inválido.
     - `429 Too Many Requests`: Cuota diaria de IA agotada («Ya usaste tus consultas de hoy»).
     - `503 Service Unavailable`: Proveedor de IA caído o inalcanzable (RNF-12).

2. **`POST /proyectos/{id}/reglas/probar` (SP6-A25, SP6-A18, SP6-A30):**
   - Evaluación ad-hoc de una regla de negocio escrita en español natural libre (hasta 300 caracteres) contra los archivos analizables del proyecto.
   - Responde con las coincidencias encontradas `{coincidencias: [{archivo, linea, razon}], modelo, version, tokens}`, marcadas con `[IA]`.
   - Las coincidencias son sugerencias de IA y **no** se guardan como hallazgos del motor ni alteran los conteos del tablero.
   - Pasa por el candado de IA (RN-09) y cuota diaria (RN-04).
   - Códigos de respuesta especificados:
     - `200 OK`: Devuelve coincidencias cumpliendo con `regla-ahora.schema.json`.
     - `401 Unauthorized`: Sin sesión o token inválido.
     - `403 Forbidden`: Sin aceptación vigente de envío al modelo de IA.
     - `404 Not Found`: Proyecto no encontrado o ajeno.
     - `422 Unprocessable Entity`: Regla vacía (longitud 0) o que excede el límite de 300 caracteres.
     - `429 Too Many Requests`: Cuota diaria de IA agotada.
     - `503 Service Unavailable`: Proveedor de IA caído o inalcanzable.

---

### 1.2 Esquemas JSON Schema y validación (SP6-A20.2)

1. **`resumen.schema.json`:**
   - JSON Schema Draft 2020-12 estricto (`additionalProperties: false`).
   - Campos requeridos: `resumen` (string no vacío), `prioridad` (array con `maxItems: 5`, cada elemento con `hallazgo_id` y `razon`), `modelo`, `version`, `tokens` (objeto o entero).
   - Rechaza respuestas con citas incompletas o más de 5 hallazgos priorizados.

2. **`regla-ahora.schema.json`:**
   - JSON Schema Draft 2020-12 estricto (`additionalProperties: false`).
   - Campos requeridos: `coincidencias` (array, donde cada elemento exige `archivo`, `linea` como entero ≥ 1 y `razon`), `modelo`, `version`, `tokens` (objeto o entero).
   - Acepta lista vacía `[]` cuando no hay coincidencias con la regla evaluada.

---

## 2. Evidencia de pruebas automatizadas (`pytest`)

Ejecución de las suites de prueba en `api/tests/`:

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.4.2, pluggy-1.7.0
rootdir: C:\Users\Jessica Toribio\Documents\GitHub\sentinels\api
configfile: pyproject.toml
collected 30 items

api\tests\test_resumen_schema.py::test_el_esquema_es_un_json_schema_valido PASSED [  3%]
api\tests\test_resumen_schema.py::test_un_resumen_completo_pasa PASSED   [  6%]
api\tests\test_resumen_schema.py::test_cada_campo_es_obligatorio[resumen] PASSED [ 10%]
api\tests\test_resumen_schema.py::test_cada_campo_es_obligatorio[prioridad] PASSED [ 13%]
api\tests\test_resumen_schema.py::test_cada_campo_es_obligatorio[modelo] PASSED [ 16%]
api\tests\test_resumen_schema.py::test_cada_campo_es_obligatorio[version] PASSED [ 20%]
api\tests\test_resumen_schema.py::test_cada_campo_es_obligatorio[tokens] PASSED [ 23%]
api\tests\test_resumen_schema.py::test_resumen_vacio_se_rechaza PASSED   [ 26%]
api\tests\test_resumen_schema.py::test_prioridad_vacia_es_valida PASSED  [ 30%]
api\tests\test_resumen_schema.py::test_prioridad_maximo_5_hallazgos PASSED [ 33%]
api\tests\test_resumen_schema.py::test_item_prioridad_incompleto_se_rechaza PASSED [ 36%]
api\tests\test_resumen_schema.py::test_tokens_como_entero_pasa PASSED    [ 40%]
api\tests\test_resumen_schema.py::test_campo_adicional_se_rechaza PASSED [ 43%]
api\tests\test_resumen_schema.py::test_lo_que_no_es_objeto_se_rechaza PASSED [ 46%]
api\tests\test_resumen_schema.py::test_el_contrato_openapi_define_endpoint_y_esquema_resumen PASSED [ 50%]
api\tests\test_regla_ahora_schema.py::test_el_esquema_es_un_json_schema_valido PASSED [ 53%]
api\tests\test_regla_ahora_schema.py::test_una_respuesta_completa_pasa PASSED [ 56%]
api\tests\test_regla_ahora_schema.py::test_cada_campo_es_obligatorio[coincidencias] PASSED [ 60%]
api\tests\test_regla_ahora_schema.py::test_cada_campo_es_obligatorio[modelo] PASSED [ 63%]
api\tests\test_regla_ahora_schema.py::test_cada_campo_es_obligatorio[version] PASSED [ 66%]
api\tests\test_regla_ahora_schema.py::test_cada_campo_es_obligatorio[tokens] PASSED [ 70%]
api\tests\test_regla_ahora_schema.py::test_cero_coincidencias_es_valido PASSED [ 73%]
api\tests\test_regla_ahora_schema.py::test_coincidencia_sin_archivo_se_rechaza PASSED [ 76%]
api\tests\test_regla_ahora_schema.py::test_linea_menor_a_1_se_rechaza PASSED [ 80%]
api\tests\test_regla_ahora_schema.py::test_linea_decimal_o_texto_se_rechaza PASSED [ 83%]
api\tests\test_regla_ahora_schema.py::test_coincidencia_sin_razon_se_rechaza PASSED [ 86%]
api\tests\test_regla_ahora_schema.py::test_tokens_como_entero_pasa PASSED [ 90%]
api\tests\test_regla_ahora_schema.py::test_campo_adicional_se_rechaza PASSED [ 93%]
api\tests\test_regla_ahora_schema.py::test_lo_que_no_es_objeto_se_rechaza PASSED [ 96%]
api\tests\test_regla_ahora_schema.py::test_el_contrato_openapi_define_endpoint_y_esquema_regla_ahora PASSED [100%]

============================= 30 passed in 0.75s ==============================
```

### Comprobación de no-regresión con esquemas previos
Se verificó que los esquemas previos de `hallazgo` y `correccion` sigan pasando sin alteraciones:
`121 passed in 1.17s`.
