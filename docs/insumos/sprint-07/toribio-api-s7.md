# Insumo SP7-A14 — Contrato de la API v0.7

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Miércoles 4 de noviembre de 2026 (entregado antes del jueves 5-nov 20:00 🕗)  
**Carga:** M (2 puntos)  
**Rama:** `feat/plataforma/contrato-v07`  
**Archivos entregados:**
- `docs/insumos/sprint-07/toribio-api-v0-7.yaml` (Contrato OpenAPI v0.7)
- `api/app/ia/alternativas.schema.json` (Esquema Draft 2020-12 de alternativas de corrección)
- `api/app/esquemas_s7.py` (Validador y reglas de negocio de alternativas)
- `api/tests/test_alternativas_schema.py` (Suite de pruebas automatizadas con 44 pruebas)
- `api/app/ia/regla-ahora.schema.json` (Ajuste de descripción «o numeración» en archivos omitidos)
- `docs/insumos/sprint-07/toribio-api-s7.md` (Este informe de evidencia)

---

## 1. Resumen de lo entregado

En cumplimiento de la actividad bloqueante **SP7-A14** (requerida para que Luis A11, Mau A12, Jorge A16 y Juan José A17 puedan avanzar), se entrega el contrato v0.7 de la API y el esquema JSON con sus validaciones correspondientes para las alternativas de corrección y detección de código ineficiente.

### 1.1 Contrato OpenAPI v0.7 (`toribio-api-v0-7.yaml` — SP7-A14.1 🕗)
Mantiene todas las operaciones de la versión 0.6 e incorpora:

1. **`POST /proyectos/{id}/hallazgos/{hid}/alternativas` (RF-35, SP7-A11):**
   - El sistema solicita al modelo hasta 3 alternativas de corrección. Si solo existe una forma razonable, lo explica en `razon_una_sola`.
   - Cada alternativa incorpora su explicación en tres partes (`que_cambia`, `por_que_resuelve`, `que_conserva`), marcada `[IA]`.
   - Cada alternativa pasa por las 3 revisiones sin ejecutar (RF-33) y por la validación de pruebas ejecutadas en el entorno aislado (RF-23): sobre el código original y sobre el corregido.
   - `recomendada` no lo decide el modelo: es `true` como máximo en **una** alternativa, y únicamente si `cumple == true` en sus revisiones y `estado == "conserva"` en su validación.
   - Pasa por el candado de IA (RN-09) y consume 1 consulta de la cuota diaria (RN-04).
   - Códigos de error y respuestas especificadas:
     - `200 OK`: Devuelve `{alternativas, razon_una_sola, pruebas, modelo, version, tokens}` cumpliendo con `alternativas.schema.json`.
     - `401 Unauthorized`: Sin sesión o token de Supabase inválido.
     - `403 Forbidden`: Sin aceptación vigente de envío al modelo de IA (`SinAceptacion`).
     - `404 Not Found`: Proyecto o hallazgo no encontrado o ajeno al usuario (RN-05).
     - `422 Unprocessable Entity`: Hallazgo no procesable (archivo no analizable o fuera de límites).
     - `429 Too Many Requests`: Cuota diaria de IA agotada (`CuotaAgotada`).
     - `503 Service Unavailable`: Proveedor de IA o servicio no disponible (`ServicioExterno`).

2. **Tipo «Optimización» en los hallazgos (RF-18, SP7-A01, SP7-A18):**
   - El esquema `Hallazgo` admite en su campo `eje` los valores `buenas prácticas`, `seguridad` y `optimización` / `Optimización`.
   - El patrón de `rf` cubre las nuevas reglas de código ineficiente (`RF-18`).

3. **Descripción de `archivos_omitidos` (SP7-A15.3, H1 de SP6-A20):**
   - Se actualizó la descripción para señalar que los archivos pueden omitirse por presupuesto de tokens o por su numeración de líneas.

---

### 1.2 Esquema JSON y validador de alternativas (`alternativas.schema.json` y `esquemas_s7.py` — SP7-A14.2)

1. **`alternativas.schema.json`:**
   - JSON Schema Draft 2020-12 estricto (`additionalProperties: false`).
   - Ubicado exclusivamente en `api/app/ia/` según el acuerdo de arquitectura.
   - Estructura validada:
     - Raíz requerida: `alternativas`, `razon_una_sola`, `pruebas`, `modelo`, `version`, `tokens`.
     - `alternativas`: array de 1 a 3 elementos (`minItems: 1`, `maxItems: 3`).
     - Cada elemento exige: `id`, `diff`, `explicacion` (`que_cambia`, `por_que_resuelve`, `que_conserva`), `veredicto` (`cumple`), `validacion` (`estado`, `pasan_original`, `pasan_corregido`, `total`, `rotas`, `motivo`), `lineas_cambiadas` y `recomendada`.
     - `validacion.estado` restringido a enum: `["conserva", "rompe", "no se pudo validar"]`.
     - `pruebas`: objeto con `origen` (`"proyecto"` | `"ia"`) y `archivo` (ruta o contenido).

2. **Validador en Python (`esquemas_s7.py`):**
   - Valida la sintaxis Draft 2020-12 mediante `Draft202012Validator`.
   - Aplica las reglas de negocio de RF-35:
     - **Rechaza** cualquier respuesta donde una alternativa tenga `recomendada: true` pero su validación no sea `"conserva"`.
     - **Rechaza** cualquier respuesta donde `recomendada: true` pero su veredicto no sea `cumple: true`.
     - **Rechaza** respuestas con más de una alternativa marcada como recomendada.
     - **Acepta** respuestas con todas las alternativas en `recomendada: false` cuando ninguna cumple o conserva.
     - **Acepta** respuestas de 1 sola alternativa con su explicación en `razon_una_sola`.

---

## 2. Evidencia de pruebas automatizadas (`pytest`)

### 2.1 Suite de pruebas de alternativas (`test_alternativas_schema.py`)

Se ejecutaron las 44 pruebas unitarias sin red ni llaves:

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.4.2, pluggy-1.6.0
rootdir: C:\Users\Jessica Toribio\Documents\GitHub\sentinels\api
configfile: pyproject.toml
collected 44 items

api\tests\test_alternativas_schema.py::test_el_esquema_es_un_json_schema_valido PASSED [  2%]
api\tests\test_alternativas_schema.py::test_una_respuesta_completa_pasa PASSED [  4%]
api\tests\test_alternativas_schema.py::test_una_sola_alternativa_con_razon_pasa PASSED [  6%]
api\tests\test_alternativas_schema.py::test_ninguna_recomendada_es_valido_cuando_ninguna_cumple_y_conserva PASSED [  9%]
api\tests\test_cada_campo_raiz_es_obligatorio[alternativas] PASSED       [ 11%]
api\tests\test_cada_campo_raiz_es_obligatorio[razon_una_sola] PASSED     [ 13%]
api\tests\test_cada_campo_raiz_es_obligatorio[pruebas] PASSED            [ 15%]
api\tests\test_cada_campo_raiz_es_obligatorio[modelo] PASSED             [ 18%]
api\tests\test_cada_campo_raiz_es_obligatorio[version] PASSED            [ 20%]
api\tests\test_cada_campo_raiz_es_obligatorio[tokens] PASSED             [ 22%]
api\tests\test_cada_campo_de_alternativa_es_obligatorio[id] PASSED       [ 25%]
api\tests\test_cada_campo_de_alternativa_es_obligatorio[diff] PASSED     [ 27%]
api\tests\test_cada_campo_de_alternativa_es_obligatorio[explicacion] PASSED [ 29%]
api\tests\test_cada_campo_de_alternativa_es_obligatorio[veredicto] PASSED [ 31%]
api\tests\test_cada_campo_de_alternativa_es_obligatorio[validacion] PASSED [ 34%]
api\tests\test_cada_campo_de_alternativa_es_obligatorio[lineas_cambiadas] PASSED [ 36%]
api\tests\test_cada_campo_de_alternativa_es_obligatorio[recomendada] PASSED [ 38%]
api\tests\test_cada_campo_de_explicacion_es_obligatorio[que_cambia] PASSED [ 40%]
api\tests\test_cada_campo_de_explicacion_es_obligatorio[por_que_resuelve] PASSED [ 43%]
api\tests\test_cada_campo_de_explicacion_es_obligatorio[que_conserva] PASSED [ 45%]
api\tests\test_cada_campo_de_validacion_es_obligatorio[estado] PASSED    [ 47%]
api\tests\test_cada_campo_de_validacion_es_obligatorio[pasan_original] PASSED [ 50%]
api\tests\test_cada_campo_de_validacion_es_obligatorio[pasan_corregido] PASSED [ 52%]
api\tests\test_cada_campo_de_validacion_es_obligatorio[total] PASSED     [ 54%]
api\tests\test_cada_campo_de_validacion_es_obligatorio[rotas] PASSED     [ 56%]
api\tests\test_cada_campo_de_validacion_es_obligatorio[motivo] PASSED    [ 59%]
api\tests\test_alternativas_schema.py::test_rechaza_recomendada_con_estado_rompe PASSED [ 61%]
api\tests\test_alternativas_schema.py::test_rechaza_recomendada_con_estado_no_se_pudo_validar PASSED [ 63%]
api\tests\test_alternativas_schema.py::test_rechaza_recomendada_si_no_cumple_veredicto PASSED [ 65%]
api\tests\test_alternativas_schema.py::test_rechaza_multiples_alternativas_recomendadas PASSED [ 68%]
api\tests\test_alternativas_schema.py::test_estados_de_validacion_permitidos[conserva] PASSED [ 70%]
api\tests\test_alternativas_schema.py::test_estados_de_validacion_permitidos[rompe] PASSED [ 72%]
api\tests\test_alternativas_schema.py::test_estados_de_validacion_permitidos[no se pudo validar] PASSED [ 75%]
api\tests\test_alternativas_schema.py::test_estado_de_validacion_invalido_se_rechaza PASSED [ 77%]
api\tests\test_alternativas_schema.py::test_mas_de_tres_alternativas_se_rechaza PASSED [ 79%]
api\tests\test_alternativas_schema.py::test_lista_vacia_de_alternativas_se_rechaza PASSED [ 81%]
api\tests\test_alternativas_schema.py::test_tokens_como_entero_pasa PASSED [ 84%]
api\tests\test_alternativas_schema.py::test_tokens_como_objeto_pasa PASSED [ 86%]
api\tests\test_alternativas_schema.py::test_pruebas_origen_proyecto_o_ia PASSED [ 88%]
api\tests\test_alternativas_schema.py::test_campo_adicional_en_raiz_se_rechaza PASSED [ 90%]
api\tests\test_alternativas_schema.py::test_campo_adicional_en_alternativa_se_rechaza PASSED [ 93%]
api\tests\test_alternativas_schema.py::test_lo_que_no_es_objeto_se_rechaza PASSED [ 95%]
api\tests\test_alternativas_schema.py::test_esquema_alternativas_vive_solo_en_ia_y_no_en_motor PASSED [ 97%]
api\tests\test_alternativas_schema.py::test_el_contrato_openapi_v07_define_endpoint_alternativas_y_optimizacion PASSED [100%]

======================== 44 passed, 1 warning in 0.55s ========================
```

---

### 2.2 Verificación de no-regresión con esquemas de Sprint anteriores

Pruebas conjuntas de `test_alternativas_schema.py`, `test_regla_ahora_schema.py`, `test_resumen_schema.py` y `test_correccion_schema.py`:

```text
======================== 104 passed, 1 warning in 1.45s =======================
```

### 2.3 Suite completa de pruebas de la API

Se corrió la suite completa de `api/tests`:

```text
================ 840 passed, 2 skipped, 1 warning in 43.63s =================
```

---

## 3. Estado de la entrega

- [x] Contrato OpenAPI v0.7 en `docs/insumos/sprint-07/toribio-api-v0-7.yaml`.
- [x] Endpoint `POST /proyectos/{id}/hallazgos/{hid}/alternativas` con 401, 403, 404, 422, 429, 503.
- [x] Tipo «Optimización» en hallazgos (RF-18).
- [x] `alternativas.schema.json` Draft 2020-12 en `api/app/ia/`.
- [x] Validador `validar_alternativas` con reglas de negocio completas.
- [x] 44 pruebas automatizadas en `test_alternativas_schema.py` en verde.
- [x] Todo listo antes de la fecha límite del jueves 5 de noviembre a las 20:00 🕗.
