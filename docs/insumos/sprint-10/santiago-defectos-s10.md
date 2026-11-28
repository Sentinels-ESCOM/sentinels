# Insumo SP10-A01 — Defectos conocidos del motor y de la IA

**Responsable:** Mauricio Santiago de Luis  
**Subequipo:** Núcleo  
**Rama:** `fix/nucleo/defectos-sp10`  
**Fecha:** 27 de noviembre de 2026  

---

## 1. Resumen de subactividades y estado

| Id | Descripción | Estado | Evidencia |
|---|---|---|---|
| **A01.1** | El motor deja de reportar como «código muerto» las funciones de prueba (`tests/`, `test_*.py`, funciones `test_*`) (PA-036.5), con una prueba que se pone roja sin el arreglo. | **Hecha** | `api/app/motor/analizar.py`, prueba `test_funciones_de_prueba_no_se_reportan_como_codigo_muerto` en `api/tests/test_motor.py` en verde. |
| **A01.2** | Una alternativa de corrección (RF-33) que llama a una función que no está definida ni importada en el archivo se descarta y dice por qué, en vez de inventarla (PA-027.6, `service_correccion.py`), con su prueba. | **Hecha** | `api/app/ia/service_correccion.py`, prueba `test_correccion_con_funcion_inventada_se_descarta` en `api/tests/test_correccion_ruta.py` en verde. |
| **A01.3** | «Probar una regla» da el mismo resultado con los mismos datos (PA-037.3): tabla de 5 corridas seguidas con el mismo proyecto y la misma regla, antes y después del arreglo. | **Hecha** | Parámetros deterministas `temperature: 0` y `seed: 42` en llamadas, ordenamiento y deduplicación por archivo/línea en `api/app/ia/regla_ahora.py`. Prueba `test_probar_regla_da_mismo_resultado_en_5_corridas` en verde. |
| **A01.4** | Defectos del motor o de la IA que salgan de las pruebas del sábado, corregidos en un PR en verde el lunes 30-nov 14:00, o «ninguno del motor». | **Pendiente / En regla** | Ninguno del motor reportado hasta el momento de cierre de código. |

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

## 3. Estado de A01.4

Al momento del cierre de código de la versión candidata: **«ninguno del motor»** adicional reportado. Las correcciones requeridas para A01.1, A01.2 y A01.3 se encuentran completadas con la suite de pruebas unitarias en verde (73 passed).

---

## Qué hice, con mis palabras

Resolví los tres defectos asignados al Núcleo en el Sprint 10: impedí que el motor marque funciones de prueba como código muerto, aseguré que cualquier corrección que invente o llame a funciones no definidas se descarte informando el motivo exacto, y corregí el determinismo de «Probar una regla» fijando semilla, deduplicación y orden canónico por archivo y línea con sus 5 corridas verificadas.
