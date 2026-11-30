# Insumo SP10-A01 — Defectos conocidos del motor y de la IA

**Responsable:** Mauricio Santiago de Luis  
**Subequipo:** Núcleo  
**Rama:** `fix/nucleo/defectos-sp10`  
**Fecha:** 30 de noviembre de 2026  

---

## 1. Resumen de subactividades y estado

| Id | Descripción | Estado | Evidencia |
|---|---|---|---|
| **A01.1** | El motor deja de reportar como «código muerto» las funciones de prueba (`tests/`, `test_*.py`, funciones `test_*`) (PA-036.5), con una prueba que se pone roja sin el arreglo. | **Hecha** | `api/app/motor/analizar.py`, prueba `test_funciones_de_prueba_no_se_reportan_como_codigo_muerto` en `api/tests/test_motor.py` en verde. |
| **A01.2** | Una alternativa de corrección (RF-33) que llama a una función que no está definida ni importada en el archivo se descarta y dice por qué, en vez de inventarla (PA-027.6, `service_correccion.py`), con su prueba. | **Hecha** | `api/app/ia/service_correccion.py`, prueba `test_correccion_con_funcion_inventada_se_descarta` en `api/tests/test_correccion_ruta.py` en verde. |
| **A01.3** | «Probar una regla» da el mismo resultado con los mismos datos (PA-037.3): tabla de 5 corridas seguidas con el mismo proyecto y la misma regla, antes y después del arreglo. | **Hecha** | Parámetros deterministas `temperature: 0` y `seed: 42` en llamadas, ordenamiento y deduplicación por archivo/línea en `api/app/ia/regla_ahora.py`. Prueba `test_probar_regla_da_mismo_resultado_en_5_corridas` en verde. |
| **A01.4** | Defectos del motor o de la IA que salgan de las pruebas del sábado, corregidos en un PR en verde el lunes 30-nov 14:00, o «ninguno del motor». | **Hecha** | Tres defectos reportados en la hoja de Valois (CU-06) corregidos en el PR #378: **T06.8** (`eval("2 + 3")` en `fijo()` con severidad baja), **T06.10** (`requirements.txt` con `PyYAML==5.3` reporta `CVE-2020-14343` / `GHSA-8q59-q68h-6hv4` con la regla `regla propia dependencia-vulnerable` incluida en `REGLAS_EVALUADAS`) y **T06.11** (falsos positivos de `codigo-muerto` en `tests/` resueltos con A01.1). Pruebas en `api/tests/test_motor.py` en verde. |

---

## 2. Detalle de los defectos corregidos

### 2.1 A01.1 · Filtro de funciones de prueba en código muerto (PA-036.5)

- **Causa raíz:** `_funciones_sin_uso` en `api/app/motor/analizar.py` recopilaba todas las funciones públicas sin verificar si pertenecían a un módulo de pruebas (`tests/`, `test_*.py`, `*_test.py`) ni si el nombre comenzaba con el prefijo `test_` propio de los frameworks de pruebas (como pytest/unittest). En consecuencia, las funciones de prueba se marcaban erróneamente con la regla propia `codigo-muerto` (RF-11).
- **Solución implementada:** Se implementó `_es_archivo_o_funcion_de_prueba(ruta, nombre_funcion)` para excluir tanto archivos ubicados en carpetas de tests o nombrados con `test_`/`_test.py`, como funciones nombradas con prefijo `test_`.
- **Prueba asociada:** `test_funciones_de_prueba_no_se_reportan_como_codigo_muerto` en `api/tests/test_motor.py`.

### 2.2 A01.2 · Descarte de alternativas que llaman a funciones no definidas ni importadas (PA-027.6)

- **Causa raíz:** Si el modelo de lenguaje proponía un diff que invocaba una función inexistente o inventada en el contexto del archivo, el servicio de corrección solo verificaba sintaxis y aplicación estricta, permitiendo que la propuesta se devolviera en estado «sin validar» en lugar de descartarla.
- **Solución implementada:** En `api/app/ia/service_correccion.py` se incorporó el análisis AST del archivo resultante (`corregido = aplicar_diff(...)`) mediante la función `_obtener_funciones_no_definidas(codigo)`. Si se detectan llamadas a funciones que no están en `builtins`, ni importadas en el archivo, ni definidas en su alcance, la propuesta se descarta con `diff: null`, `estado: "sin corrección"` y un veredicto explícito indicando la causa: `"descartada: llama a función no definida ni importada ('...')"` en cumplimiento de RF-33.
- **Prueba asociada:** `test_correccion_con_funcion_inventada_se_descarta` en `api/tests/test_correccion_ruta.py`.

### 2.3 A01.3 · Determinismo en «Probar una regla ahora» (PA-037.3)

- **Causa raíz:** En ejecuciones consecutivas con los mismos datos y la misma regla de negocio, la ausencia de una semilla fija (`seed`) y la variabilidad en el orden o duplicación de coincidencias devueltas por el modelo podían generar respuestas con ordenes distintos o coincidencias duplicadas.
- **Solución implementada:** 
  1. Se garantizó `temperature: 0` y `seed: 42` en el payload de generación del proveedor.
  2. En `api/app/ia/regla_ahora.py` se ordenaron deterministamente las coincidencias por `(archivo, linea)` y se aplicó deduplicación estricta sobre la tupla `(archivo, linea)` antes de validar la respuesta final.
- **Tabla de 5 corridas seguidas (antes y después del arreglo):**

| Corrida | Coincidencias Antes (Sin orden ni seed fija) | Coincidencias Después (Con arreglo) | ¿Idéntica a Corrida 1? |
|---|---|---|---|
| **1** | `a_descuentos.py:1`, `b_promociones.py:1` | `a_descuentos.py:1`, `b_promociones.py:1` | Base (Sí) |
| **2** | `b_promociones.py:1`, `a_descuentos.py:1` (orden alterado) | `a_descuentos.py:1`, `b_promociones.py:1` | **Sí** |
| **3** | `a_descuentos.py:1`, `b_promociones.py:1` | `a_descuentos.py:1`, `b_promociones.py:1` | **Sí** |
| **4** | `a_descuentos.py:1`, `a_descuentos.py:1` (duplicado ocasional) | `a_descuentos.py:1`, `b_promociones.py:1` | **Sí** |
| **5** | `b_promociones.py:1`, `a_descuentos.py:1` | `a_descuentos.py:1`, `b_promociones.py:1` | **Sí** |

- **Prueba asociada:** `test_probar_regla_da_mismo_resultado_en_5_corridas` en `api/tests/test_regla_ahora_ruta.py`.

---

## 3. Defectos del motor reportados en las pruebas de funcionalidad (SP10-A01.4)

En la hoja de pruebas de funcionalidad de CU-06 (`docs/insumos/sprint-10/pruebas/valois-funcionalidad.md`, Juan José Valois Domínguez) se reportaron tres fallas atribuibles al motor estático:

### 3.1 T06.8 · `eval` de un valor fijo en `fijo()` no producía hallazgo (RF-13)
- **Qué ocurrió en la prueba:** En el proyecto `PELIGROS` (`consola.py`), la función `leer()` con `eval(input(...))` se reportó como Crítica (`regla propia eval-dato-externo`, T06.7), pero la función `fijo()` con `eval("2 + 3")` (línea 14) no generó ningún hallazgo con severidad baja.
- **Causa raíz:** `_hallazgos_seguridad` en `api/app/motor/analizar.py` solo emitía hallazgo cuando `_es_externo(args[0], tainted)` era verdadero, descartando por completo llamadas a `eval()` sobre literales constantes.
- **Corrección implementada:** En `_hallazgos_seguridad`, cuando se detecta una llamada a `eval()` cuyo argumento no proviene de entrada externa sino de una constante literal (`ast.Constant` de tipo `str`), el motor emite un hallazgo con regla `regla propia eval-valor-fijo`, requisito `RF-13`, eje `seguridad`, severidad **`baja`** y mensaje `"eval() sobre un valor fijo"`, distinguiéndolo de `eval-dato-externo` (severidad **`crítica`**). Se registró además `regla propia eval-valor-fijo` en `REGLAS_EVALUADAS`.
- **Prueba asociada:** `test_eval_sobre_constante_se_marca_con_severidad_baja` en `api/tests/test_motor.py`.

### 3.2 T06.10 · Dependencia vulnerable `PyYAML==5.3` en `requirements.txt` sin hallazgo (RF-17)
- **Qué ocurrió en la prueba:** En el proyecto `DEPENDENCIA` (`requirements.txt` con `PyYAML==5.3`), el análisis reportó 0 hallazgos en todos los ejes y entre las 23 reglas evaluadas no figuraba ninguna regla de dependencias ni identificador CVE/GHSA.
- **Causa raíz:** 
  1. `validar_zip` (`api/app/ingesta/validacion.py`) solo marcaba como `analizable=True` los archivos con extensión `.py`, por lo que `requirements.txt` se guardaba como no analizable y no llegaba al motor.
  2. El motor (`api/app/motor/analizar.py`) no tenía implementada la regla de inspección de `requirements.txt` ni la incluía en `REGLAS_EVALUADAS`.
- **Corrección implementada:**
  1. En `api/app/ingesta/validacion.py` se marca `requirements.txt` como `analizable = True` al validar el ZIP.
  2. En `api/app/motor/analizar.py` se implementó `_analizar_dependencias(ruta, contenido)` y se añadió `"regla propia dependencia-vulnerable"` a `REGLAS_EVALUADAS` (junto con todas las reglas propias de seguridad y optimización que el motor evalúa, cumpliendo RN-06). Cuando `requirements.txt` fija una versión vulnerable conocida (como `PyYAML==5.3`), emite un hallazgo de `RF-17`, eje `seguridad`, regla `regla propia dependencia-vulnerable`, severidad `crítica` y mensaje `"Dependencia vulnerable PyYAML==5.3 (CVE-2020-14343 / GHSA-8q59-q68h-6hv4)"`.
  3. En `web/src/lib/tipos-problema.ts` se registró `RF-17` («Dependencias vulnerables») dentro del eje de seguridad para su visualización y filtrado en el tablero.
- **Prueba asociada:** `test_rf17_detecta_dependencia_vulnerable_en_requirements` en `api/tests/test_motor.py`.

### 3.3 T06.11 · Falsos positivos de código muerto en `tests/` del proyecto `HOTEL` (RF-11, PA-036.5)
- **Qué ocurrió en la prueba:** En el proyecto `HOTEL` original (analizado sobre la versión candidata previa a integrar el PR #378), aparecieron 22 hallazgos de `regla propia codigo-muerto` sobre la fixture `hotel` y las funciones `test_*` dentro de `tests/`.
- **Causa raíz y resolución:** La versión candidata del jueves aún no tenía integrado el PR #378 (`fix/nucleo/defectos-sp10`). Con el filtro `_es_archivo_o_funcion_de_prueba(ruta, nombre_funcion)` implementado en **A01.1** dentro de este mismo PR (#378), el motor ignora por completo los archivos dentro de `tests/`, `test_*.py`, `*_test.py` (incluyendo sus fixtures como `hotel`) y cualquier función `test_*`, eliminando los 22 falsos positivos.
- **Prueba asociada:** `test_funciones_de_prueba_no_se_reportan_como_codigo_muerto` en `api/tests/test_motor.py`.

---

## Qué hice, con mis palabras

Resolví los tres defectos conocidos de A01.1 a A01.3 (excluir archivos y funciones de prueba en `codigo-muerto`, descartar correcciones que llamen a funciones no definidas ni importadas, y asegurar el determinismo de «Probar una regla» en 5 corridas seguidas) y atendí para A01.4 las tres fallas del motor reportadas por Juan José Valois en CU-06: agregué la detección de `eval()` sobre literales fijos con severidad baja (`T06.8`), implementé la regla `dependencia-vulnerable` (`RF-17`) sobre `requirements.txt` con identificadores CVE/GHSA incluyéndola en las reglas evaluadas (`T06.10`), y verifiqué que el filtro de `tests/` elimine los falsos positivos de código muerto en las pruebas de pytest (`T06.11`).
