# SP7-A06 · Generación de pruebas con el modelo de lenguaje (RF-22)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Fecha:** Miércoles 4 de noviembre de 2026
- **Rama:** `feat/nucleo/pruebas-generadas`
- **Requisito asociado:** RF-22 (Generación automatizada de pruebas unitarias con LLM)

---

## 1. Resumen de la Implementación

Se implementó el componente de generación de pruebas unitarias automatizadas (`pytest`) para funciones afectadas por hallazgos en proyectos que no cuentan con suite propia de pruebas. El diseño garantiza seguridad, determinismo y reproducibilidad:

1. **A06.1 — Generación y validación estricta sin ejecución en la API:**
   - La API nunca importa ni ejecuta código de usuario ni código generado por el LLM.
   - La salida del modelo se valida estrictamente contra el esquema JSON (`pruebas.schema.json`) y su sintaxis Python se analiza con `ast.parse`.
   - Se extraen las funciones de prueba (`test_*`) mediante inspección de nodos AST sin ejecutar el archivo.

2. **A06.2 — Validación sobre el código original y descarte de pruebas que fallan:**
   - Las pruebas generadas se ejecutan primero contra el **código original** en el contenedor aislado sin red (`app.aislado.ejecutar_pruebas`).
   - Las pruebas que fallen sobre el código original se descartan inmediatamente, ya que una prueba que no pasa sobre el original no es válida para comprobar regresiones.
   - El servicio reporta el total generado, las pruebas descartadas y las supervivientes.
   - Si todas las pruebas fallan sobre el código original, el estado reportado es `todas_descartadas`.

3. **A06.3 — Reutilización de pruebas existentes del proyecto (0 llamadas a la IA):**
   - Antes de llamar al LLM, la función `buscar_pruebas_existentes` analiza los archivos de prueba del proyecto (`tests/`, `test_*.py`, etc.) con AST.
   - Si ya existen funciones `test_*` que importan o invocan la función afectada, se reutilizan esas pruebas y **no se invoca al modelo de lenguaje** (ahorro total de cuota y tokens).

4. **A06.4 — Suite de pruebas automatizadas sin llaves ni red:**
   - Implementada en `api/tests/test_generador_pruebas.py` con 12 pruebas unitarias pasando al 100%.
   - Cubre: pruebas válidas, descarte parcial, descarte total, pruebas con error de sintaxis, reutilización de existentes sin llamadas a red, y comportamiento seguro cuando `SANDBOX_ENABLED=false` (entorno aislado apagado).

---

## 2. Contratos y Esquema

- **Prompt versionado:** `api/app/ia/prompts/pruebas-v1.md`
- **Esquema JSON:** `api/app/ia/pruebas.schema.json`
- **Contratos:** `TestGenerationRequest`, `TestGenerationResponse`, `TestGenerationOutcome` en `api/app/ia/contracts.py`.

---

## 3. Verificación de la Suite

```text
======================== 12 passed in 0.09s ========================
tests/test_generador_pruebas.py::test_test_generation_response_valida_sintaxis_correcta PASSED
tests/test_generador_pruebas.py::test_test_generation_response_rechaza_sintaxis_invalida PASSED
tests/test_generador_pruebas.py::test_test_generation_response_rechaza_sin_funciones_test PASSED
tests/test_generador_pruebas.py::test_extraer_nombre_funcion_afectada PASSED
tests/test_generador_pruebas.py::test_filtrar_archivo_pruebas_por_funciones PASSED
tests/test_generador_pruebas.py::test_reutiliza_pruebas_existentes_sin_llamar_al_llm PASSED
tests/test_generador_pruebas.py::test_buscar_pruebas_existentes_no_encuentra_si_no_hay PASSED
tests/test_generador_pruebas.py::test_pruebas_validas_con_proveedor_simulado PASSED
tests/test_generador_pruebas.py::test_descarte_de_pruebas_que_fallan_en_original PASSED
tests/test_generador_pruebas.py::test_todas_las_pruebas_descartadas_si_todas_fallan PASSED
tests/test_generador_pruebas.py::test_entorno_apagado_conserva_pruebas_con_advertencia PASSED
tests/test_generador_pruebas.py::test_pruebas_que_no_se_leen_error_de_sintaxis PASSED

Suite completa de la API: 808 passed, 2 skipped en 64s.
```
