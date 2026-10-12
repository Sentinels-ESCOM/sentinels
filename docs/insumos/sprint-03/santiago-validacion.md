# Validación de Ingesta y Pruebas Hostiles (SP3-A04)

- **Autor:** Mauricio Santiago (Núcleo · DevSecOps Lead)
- **Actividad:** SP3-A04 (A04.1…A04.5)
- **Rama:** `feat/nucleo/ingesta-validacion`
- **Fecha:** 2026-10-11

---

## 1. Resumen de correcciones y mejoras aplicadas

En atención a la revisión técnica del líder del proyecto, se completaron los siguientes puntos:

1. **Prevención robusta de Zip Slip / Path Traversal:**
   Se reemplazó la validación ingenua de cadenas por inspección estructural de segmentos mediante `pathlib.PurePosixPath(filename.replace('\\', '/')).parts`, verificando que `'..'` no esté contenido en ninguna de las partes de la ruta, bloqueando además prefijos absolutos (`/`, `\\`, `:`) y enlaces simbólicos (`external_attr`).

2. **Detección exhaustiva de byte nulo (`\x00`):**
   Se refactorizó la lectura de contenido a un bucle por chunks de 8 KB que analiza la totalidad del flujo de bytes del archivo. Esto neutraliza la posibilidad de evasión con bytes nulos colocados después de los primeros 1024 bytes.

3. **Límites estrictos de seguridad:**
   Se garantizó la activación de todas las reglas de contención:
   - Tamaño del archivo ZIP > 5 MB (`SENTINELS_MAX_ZIP_SIZE_BYTES`).
   - Número de archivos > 200 (`SENTINELS_MAX_FILES`).
   - Tamaño descomprimido > 20 MB (`SENTINELS_MAX_UNCOMPRESSED_BYTES`).
   - Tasa de compresión > 100:1 (`SENTINELS_MAX_RATIO`) para Zip Bombs tanto a nivel de archivo individual como del ZIP completo.
   - Manejo limpio de valores por defecto en variables de entorno con `int(os.getenv(...) or DEFAULT)`.

4. **Corpus físico de pruebas hostiles (A04.4):**
   Se creó el script generador `api/tests/generar_corpus.py` que deposita en disco los casos hostiles en `api/tests/corpus_ingesta/`:
   - `zip_valido.zip` (caso limpio con `.py` analizable y `.txt` no analizable según RN-01).
   - `zip_slip.zip` (caso con `../escape.py`).
   - `enlace_simbolico.zip` (symlink a archivo de destino).
   - `byte_nulo.zip` (byte nulo oculto más allá de los 1024 bytes).
   - `extension_prohibida.zip` (archivo con extensión `.exe`).
   - `exceso_archivos.zip` (205 archivos en el archivo comprimido).
   - `tamano_excedido.zip` (5.2 MB comprimido con almacenamiento plano).
   - `descomprimido_excedido.zip` (~21.6 MB descomprimidos con ratio controlado ~5.9:1).
   - `ratio_excedido.zip` (2 MB descomprimidos en ~2 KB comprimidos, ratio ~1000:1).

5. **Configuración de herramientas (`pyproject.toml`):**
   Se excluyó `corpus_ingesta` de `norecursedirs` en pytest y de `extend-exclude` en Ruff.

---

## 2. Prueba en rojo (mutación de Zip Slip)

Al comentar la validación de zip slip, la prueba falló exitosamente detectando la vulnerabilidad.

Evidencia de la corrida con la validación comentada temporalmente:

```text
============================= test session starts =============================
platform win32 -- Python 3.12.8, pytest-8.4.2, pluggy-1.6.0 -- api\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: api
configfile: pyproject.toml
plugins: anyio-4.15.1
collecting ... collected 9 items

tests/test_validacion_zip.py::test_zip_valido_aceptado PASSED            [ 11%]
tests/test_validacion_zip.py::test_zip_slip_rechazado FAILED             [ 22%]
tests/test_validacion_zip.py::test_symlink_rechazado PASSED              [ 33%]
tests/test_validacion_zip.py::test_binario_rechazado PASSED              [ 44%]
tests/test_validacion_zip.py::test_extension_prohibida_rechazada PASSED  [ 55%]
tests/test_validacion_zip.py::test_exceso_archivos_rechazado PASSED      [ 66%]
tests/test_validacion_zip.py::test_tamano_zip_excedido_rechazado PASSED  [ 77%]
tests/test_validacion_zip.py::test_descomprimido_excedido_rechazado PASSED [ 88%]
tests/test_validacion_zip.py::test_ratio_compresion_excedido_rechazado PASSED [100%]

================================== FAILURES ===================================
___________________________ test_zip_slip_rechazado ___________________________

    def test_zip_slip_rechazado():
        datos = leer_zip("zip_slip.zip")
        resultado = validar_zip(datos)
>       assert resultado.aceptado is False
E       AssertionError: assert True is False
E        +  where True = ResultadoValidacion(aceptado=True, archivos=[{'ruta': '../escape.py', 'lineas': 1, 'analizable': True}], motivo=None).aceptado

tests\test_validacion_zip.py:35: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_validacion_zip.py::test_zip_slip_rechazado - AssertionError: assert True is False
========================= 1 failed, 8 passed in 0.12s =========================
```

---

## 3. Salida exitosa de Pytest

Con todas las validaciones activas y consumiendo los archivos físicos de `api/tests/corpus_ingesta/`:

### Suite específica de validación de ZIP:
`pytest -v tests/test_validacion_zip.py`

```text
============================= test session starts =============================
platform win32 -- Python 3.12.8, pytest-8.4.2, pluggy-1.6.0 -- api\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: api
configfile: pyproject.toml
plugins: anyio-4.15.1
collecting ... collected 9 items

tests/test_validacion_zip.py::test_zip_valido_aceptado PASSED            [ 11%]
tests/test_validacion_zip.py::test_zip_slip_rechazado PASSED             [ 22%]
tests/test_validacion_zip.py::test_symlink_rechazado PASSED              [ 33%]
tests/test_validacion_zip.py::test_binario_rechazado PASSED              [ 44%]
tests/test_validacion_zip.py::test_extension_prohibida_rechazada PASSED  [ 55%]
tests/test_validacion_zip.py::test_exceso_archivos_rechazado PASSED      [ 66%]
tests/test_validacion_zip.py::test_tamano_zip_excedido_rechazado PASSED  [ 77%]
tests/test_validacion_zip.py::test_descomprimido_excedido_rechazado PASSED [ 88%]
tests/test_validacion_zip.py::test_ratio_compresion_excedido_rechazado PASSED [100%]

============================== 9 passed in 0.04s ==============================
```

### Suite completa de la API:
`pytest -v tests/`

```text
============================= test session starts =============================
platform win32 -- Python 3.12.8, pytest-8.4.2, pluggy-1.6.0 -- api\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: api
configfile: pyproject.toml
plugins: anyio-4.15.1
collecting ... collected 42 items

tests/test_health.py::test_health_responde_200 PASSED                    [  2%]
tests/test_health.py::test_health_cuerpo PASSED                          [  4%]
tests/test_ia_provider.py::test_simulated_provider_returns_valid_explanation_without_network PASSED [  7%]
tests/test_ia_provider.py::test_zero_token_budget_does_not_consult_provider PASSED [  9%]
tests/test_ia_provider.py::test_timeout_from_simulated_provider_returns_static_report_notice PASSED [ 11%]
tests/test_ia_provider.py::test_invalid_schema_is_discarded PASSED       [ 14%]
tests/test_ia_provider.py::test_gemini_adapter_requests_json_schema_without_network PASSED [ 16%]
tests/test_ia_provider.py::test_factory_defaults_to_simulated_provider_without_key PASSED [ 19%]
tests/test_ia_provider.py::test_factory_configures_gemini_from_environment_without_exposing_key PASSED [ 21%]
tests/test_ia_provider.py::test_schema_rejects_explanation_longer_than_120_words PASSED [ 23%]
tests/test_ia_provider.py::test_rejects_changed_finding_or_invented_context[hallazgo_id-otro] PASSED [ 26%]
tests/test_ia_provider.py::test_rejects_changed_finding_or_invented_context[archivo-otro.py] PASSED [ 28%]
tests/test_ia_provider.py::test_rejects_changed_finding_or_invented_context[linea-99] PASSED [ 30%]
tests/test_ia_provider.py::test_rejects_changed_finding_or_invented_context[regla-inventada] PASSED [ 33%]
tests/test_ia_provider.py::test_rejects_changed_finding_or_invented_context[contexto_usado-value4] PASSED [ 35%]
tests/test_ia_provider.py::test_budget_is_shared_across_concurrent_findings PASSED [ 38%]
tests/test_ia_provider.py::test_failed_request_does_not_refund_budget_or_retry PASSED [ 40%]
tests/test_ia_provider.py::test_http_failures_are_safe_and_preserve_static_notice[400] PASSED [ 42%]
tests/test_ia_provider.py::test_http_failures_are_safe_and_preserve_static_notice[401] PASSED [ 45%]
tests/test_ia_provider.py::test_http_failures_are_safe_and_preserve_static_notice[403] PASSED [ 47%]
tests/test_ia_provider.py::test_http_failures_are_safe_and_preserve_static_notice[404] PASSED [ 50%]
tests/test_ia_provider.py::test_http_failures_are_safe_and_preserve_static_notice[429] PASSED [ 52%]
tests/test_ia_provider.py::test_http_failures_are_safe_and_preserve_static_notice[503] PASSED [ 54%]
tests/test_ia_provider.py::test_malformed_or_truncated_gemini_response_is_discarded[response0] PASSED [ 57%]
tests/test_ia_provider.py::test_malformed_or_truncated_gemini_response_is_discarded[response1] PASSED [ 59%]
tests/test_ia_provider.py::test_malformed_or_truncated_gemini_response_is_discarded[response2] PASSED [ 61%]
tests/test_ia_provider.py::test_malformed_or_truncated_gemini_response_is_discarded[response3] PASSED [ 64%]
tests/test_ia_provider.py::test_malformed_or_truncated_gemini_response_is_discarded[response4] PASSED [ 66%]
tests/test_ia_provider.py::test_gemini_joins_text_parts_ignoring_thought_parts PASSED [ 69%]
tests/test_ia_provider.py::test_spanish_configuration_names_take_precedence PASSED [ 71%]
tests/test_ia_provider.py::test_gemini_requires_key_and_rejects_url_in_model PASSED [ 73%]
tests/test_ia_provider.py::test_request_uses_header_not_url_and_respects_output_cap PASSED [ 76%]
tests/test_ia_provider.py::test_json_schema_file_matches_validation_contract PASSED [ 78%]
tests/test_validacion_zip.py::test_zip_valido_aceptado PASSED            [ 80%]
tests/test_validacion_zip.py::test_zip_slip_rechazado PASSED             [ 83%]
tests/test_validacion_zip.py::test_symlink_rechazado PASSED              [ 85%]
tests/test_validacion_zip.py::test_binario_rechazado PASSED              [ 88%]
tests/test_validacion_zip.py::test_extension_prohibida_rechazada PASSED  [ 90%]
tests/test_validacion_zip.py::test_exceso_archivos_rechazado PASSED      [ 92%]
tests/test_validacion_zip.py::test_tamano_zip_excedido_rechazado PASSED  [ 95%]
tests/test_validacion_zip.py::test_descomprimido_excedido_rechazado PASSED [ 97%]
tests/test_validacion_zip.py::test_ratio_compresion_excedido_rechazado PASSED [100%]

======================== 42 passed, 1 warning in 0.80s ========================
```

---

## 4. Verificación de Linter

`ruff check .`

```text
All checks passed!
```
