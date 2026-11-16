# Insumo SP8-A13 — Contrato de la API v0.8

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Miércoles 11 de noviembre de 2026 (entregado antes del jueves 12-nov 20:00 🕗)  
**Carga:** M (2 puntos)  
**Rama:** `feat/plataforma/contrato-v08`  
**Archivos entregados:**
- `docs/insumos/sprint-08/toribio-api-v0-8.yaml` (Contrato OpenAPI 3.1.0 v0.8)
- `api/app/ia/error.schema.json` (Esquema JSON Draft 2020-12 de `Error`)
- `api/app/ia/alternativas-v08.schema.json` (Esquema JSON Draft 2020-12 de alternativas v0.8 con `tiempos` y `descartadas`)
- `api/app/ia/alternativas.schema.json` (Compatible con `tiempos` y `descartadas` para la transición hacia SP8-A07)
- `api/app/esquemas_s8.py` (Validadores `validar_error`, `validar_alternativas_v08` y reglas de negocio de `tiempos`)
- `api/tests/test_contrato_v08.py` (Suite de 32 pruebas unitarias, estructurales y de paridad con FastAPI)
- `docs/insumos/sprint-08/toribio-api-s8.md` (Este informe de evidencia)

---

## 1. Resumen de lo entregado

Para desbloquear las tareas del Sprint 8 (Sergio SP8-A07, Jorge SP8-A08, Diego SP8-A18–A20, Juan José SP8-A15, Francisco SP8-A04 y la implementación de errores SP8-A14), se fija el contrato oficial v0.8 partiendo de `toribio-api-v0-7.yaml` del Sprint 7.

### 1.1 Contrato OpenAPI v0.8 (`toribio-api-v0-8.yaml` — SP8-A13.1 🕗)

1. **`tiempos` y `descartadas` en `POST /proyectos/{id}/hallazgos/{hid}/alternativas` (RF-20, RF-35):**
   - Cada elemento de `alternativas` admite `tiempos` (`AlternativaTiempos`, opcional/nulo cuando el hallazgo no es de optimización):
     - Cuando `estado == "medido"`: exige `original_ms` (>= 0), `optimizada_ms` (>= 0), `mejora_pct` (número con signo: positivo si mejora, negativo si empeora), `corridas` (entero >= 1) y `motivo` (`string | null`).
     - Cuando `estado == "no medido"`: exige `motivo` no vacío y prohíbe cifras (`original_ms`, `optimizada_ms`, `mejora_pct` y `corridas` deben ser `null`). Sin `corridas` válidas nunca existe `mejora_pct`.
   - En la raíz de `AlternativasRespuesta` se exige `descartadas` como arreglo de `{diff, motivo}` (`AlternativaDescartada`), aceptando `diff: null` si alguna propuesta del modelo no incluyó diff.

2. **Esquema único `Error` (`{codigo, mensaje}`) y estado HTTP de `tiempo_agotado` y `error_interno`:**
   - Todas las respuestas de error y ejemplos del contrato sustituyen `detail` por `{codigo, mensaje}` cumpliendo `api/app/ia/error.schema.json`.
   - Se adopta la lista cerrada de **11 códigos oficiales** (10 definidos en el LEEME / diseño §2 más `ia_intentos_agotados` de ADR-0012):
     - `sin_sesion` → HTTP `401`
     - `sin_permiso` → HTTP `403`
     - `no_encontrado` → HTTP `404`
     - `entrada_invalida` → HTTP `400` / `422` *(nota: en el conflicto `409` del editor se usa provisionalmente mientras Luis Fernando confirma si corresponde un código específico)*
     - `sin_aceptacion` → HTTP `403`
     - `sin_cuota` → HTTP `429`
     - `ia_intentos_agotados` → HTTP `429` *(tope diario de 20 consultas de IA fallidas, ADR-0012)*
     - `ia_no_responde` → HTTP `503`
     - `entorno_no_disponible` → HTTP `503`
     - `tiempo_agotado` → HTTP **`504`** *(definido en v0.8 según `design/pantallas/sp08/README.md` #3)*
     - `error_interno` → HTTP **`500`** *(definido en v0.8; también cubre fallas internas y rechazo de guarda de esquemas)*

3. **Rutas nuevas integradas en `develop` el 11-nov (SP8-A31 y SP8-A32):**
   - `GET /inicio` (`api/app/rutas/inicio.py`, esquema `Inicio`).
   - `GET /health` ampliado (`api/app/main.py`, esquema `HealthResponse` con `status`, `version`, `motor`, `ia: {proveedor, modelo}` y `entorno_aislado`).
   - `GET /proyectos/{id}` (`api/app/rutas/proyectos.py`).
   - `GET /proyectos/{id}/contexto/elementos` (`api/app/rutas/proyectos.py`, esquema `ElementosGuardados`).
   - `GET /proyectos/{id}/archivos` actualizado a `ListaArchivosConVersion` (`archivos` + `version`).
   - Rutas del editor (`api/app/rutas/editor.py`, ADR-0013):
     - `GET /proyectos/{id}/archivos/contenido?ruta=` (`ContenidoArchivo`)
     - `PUT /proyectos/{id}/archivos/contenido` (`ArchivoEditado` → `ArchivoGuardado`, respuestas `200`, `401`, `404`, `409`, `422`, `500`, `503`)
     - `GET /proyectos/{id}/versiones` (`ListaVersiones`)

---

### 1.2 Esquemas JSON y validador en Python (`esquemas_s8.py` — SP8-A13.2)

- Los esquemas Draft 2020-12 viven exclusivamente en `api/app/ia/` (`error.schema.json` y `alternativas-v08.schema.json`).
- `validar_error` rechaza cualquier cuerpo sin `codigo`, sin `mensaje`, con espacios vacíos, con campos extra (`additionalProperties: false`) o con códigos inventados fuera de la lista cerrada.
- `validar_alternativas_v08` valida la estructura completa de alternativas v0.8 y rechaza respuestas incompletas (por ejemplo: `tiempos` con `mejora_pct` y sin `corridas`, `tiempos` `"no medido"` con cifras numéricas, o ausencia de `descartadas`).

---

## 2. Evidencia de pruebas automatizadas (`pytest`)

### 2.1 Suite del contrato v0.8 (`tests/test_contrato_v08.py`)

Se ejecutaron las 32 pruebas unitarias y contractuales sin red ni llaves (`cd api && .\.venv\Scripts\pytest tests/test_contrato_v08.py -v`):

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.4.2, pluggy-1.6.0 -- C:\Users\Jessica Toribio\Documents\GitHub\sentinels\api\.venv\Scripts\python.exe
collected 32 items

tests/test_contrato_v08.py::test_esquemas_v08_son_json_schema_draft_2020_12_validos PASSED [  3%]
tests/test_contrato_v08.py::test_esquemas_v08_viven_solo_en_ia_y_no_en_motor PASSED [  6%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[sin_sesion] PASSED [  9%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[sin_permiso] PASSED [ 12%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[no_encontrado] PASSED [ 15%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[entrada_invalida] PASSED [ 18%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[sin_aceptacion] PASSED [ 21%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[sin_cuota] PASSED [ 25%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[ia_intentos_agotados] PASSED [ 28%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[ia_no_responde] PASSED [ 31%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[entorno_no_disponible] PASSED [ 34%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[tiempo_agotado] PASSED [ 37%]
tests/test_contrato_v08.py::test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada[error_interno] PASSED [ 40%]
tests/test_contrato_v08.py::test_error_sin_codigo_se_rechaza PASSED      [ 43%]
tests/test_contrato_v08.py::test_error_legacy_con_detail_sin_codigo_se_rechaza PASSED [ 46%]
tests/test_contrato_v08.py::test_error_con_codigo_inventado_se_rechaza PASSED [ 50%]
tests/test_contrato_v08.py::test_error_sin_mensaje_o_mensaje_vacio_se_rechaza PASSED [ 53%]
tests/test_contrato_v08.py::test_respuesta_alternativas_v08_completa_pasa PASSED [ 56%]
tests/test_contrato_v08.py::test_tiempos_con_alternativa_mas_lenta_pasa PASSED [ 59%]
tests/test_contrato_v08.py::test_respuesta_no_optimizacion_con_tiempos_nulo_y_descartadas_vacia_pasa PASSED [ 62%]
tests/test_contrato_v08.py::test_rechaza_tiempos_con_mejora_y_sin_corridas PASSED [ 65%]
tests/test_contrato_v08.py::test_rechaza_tiempos_medido_con_cero_corridas_o_booleano PASSED [ 68%]
tests/test_contrato_v08.py::test_rechaza_tiempos_no_medido_con_cifras[original_ms] PASSED [ 71%]
tests/test_contrato_v08.py::test_rechaza_tiempos_no_medido_con_cifras[optimizada_ms] PASSED [ 75%]
tests/test_contrato_v08.py::test_rechaza_tiempos_no_medido_con_cifras[mejora_pct] PASSED [ 78%]
tests/test_contrato_v08.py::test_rechaza_tiempos_no_medido_con_cifras[corridas] PASSED [ 81%]
tests/test_contrato_v08.py::test_rechaza_tiempos_no_medido_sin_motivo PASSED [ 84%]
tests/test_contrato_v08.py::test_rechaza_respuesta_v08_sin_descartadas_o_descartada_incompleta PASSED [ 87%]
tests/test_contrato_v08.py::test_rechaza_descartada_vacia_de_motivo_pero_acepta_diff_nulo PASSED [ 90%]
tests/test_contrato_v08.py::test_contrato_openapi_v08_es_completo_y_consistente PASSED [ 93%]
tests/test_contrato_v08.py::test_paridad_completa_entre_rutas_fastapi_y_contrato_v08 PASSED [ 96%]
tests/test_contrato_v08.py::test_health_en_vivo_cumple_esquema_de_contrato_v08 PASSED [100%]

======================== 32 passed, 1 warning in 1.05s ========================
```

### 2.2 Suite completa de la API (`pytest --ignore-glob='*/tests/corpus*' -q`)

Se verificó no-regresión en toda la API (equivalente a `.github/workflows/ci.yml`):

```text
1094 passed, 3 skipped, 1 warning in 111.69s (0:01:51)
```

*(Las 3 pruebas saltadas corresponden a las que requieren el demonio Docker encendido en el equipo local).*

---

## 3. Estado de la entrega

- [x] Contrato OpenAPI v0.8 en `docs/insumos/sprint-08/toribio-api-v0-8.yaml` (A13.1 🕗).
- [x] `tiempos` (RF-20) y `descartadas` en `POST /proyectos/{id}/hallazgos/{hid}/alternativas`.
- [x] Esquema `Error` `{codigo, mensaje}` con la lista cerrada de 11 códigos (incluyendo `ia_intentos_agotados`, HTTP `504` para `tiempo_agotado` y `500` para `error_interno`).
- [x] Rutas nuevas de `develop` agregadas: `GET /inicio`, `GET /health` ampliado, `GET /proyectos/{id}`, `GET /proyectos/{id}/contexto/elementos`, `GET /proyectos/{id}/archivos` con `version`, y las 3 del editor (`GET/PUT /archivos/contenido`, `GET /versiones`).
- [x] Esquemas JSON Draft 2020-12 en `api/app/ia/` y validadores en `api/app/esquemas_s8.py` (A13.2).
- [x] 32 pruebas nuevas en verde + 1094 pruebas en verde de toda la API sin regresiones.

