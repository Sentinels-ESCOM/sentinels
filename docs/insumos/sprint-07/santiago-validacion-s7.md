# Reporte de validación de alternativas en entorno aislado (SP7-A12 · RF-23)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Fecha:** Viernes 6 de noviembre de 2026
- **Rama:** `feat/nucleo/validacion`
- **Requisito asociado:** RF-23 (Validación de alternativas de corrección en entorno aislado)
- **Conjunto evaluado:** 10 funciones de validación de Mariana (SP7-A23) en `api/tests/corpus/validacion/`

---

## 1. Resumen de Implementación

Se implementó el componente de validación empírica en entorno aislado (`ValidadorAlternativaService`) que cumple estrictamente los requisitos:
1. **A12.1:** Aplica el diff de la alternativa sobre los archivos originales del proyecto dentro del contenedor/entorno aislado (sin ejecutar código de usuario en la API) y ejecuta las pruebas unitarias (existentes o generadas por A06).
2. **A12.2:** Clasifica la alternativa en:
   - `conserva el comportamiento` (todas las pruebas pasan tanto en el original como en el corregido).
   - `rompe N pruebas` (al menos una prueba que pasaba sobre el original falla en el código corregido, reportando los nombres exactos de las pruebas rotas).
   - `no se pudo validar` (entorno aislado apagado, diff que no aplica, o sin pruebas disponibles). **Regla fundamental: Sin pruebas nunca es «conserva».**
3. **A12.3:** Corrida sobre el conjunto de Mariana (SP7-A23).

---

## 2. Resultados sobre el Conjunto de Mariana (SP7-A23)

| # | Función / Caso | Hallazgo | Correcta (`correcta.diff`) | Saboteada (`saboteada.diff`) | Pruebas Rotas detectadas | Cumple A12.3 |
|:---:|---|---|:---:|:---:|---|:---:|
| 1 | `f01_sql_fstring` | SQL con f-string | **conserva** (3/3 pasan) | **rompe** | `test_rol_autor_ordenado` | Sí (conserva / rompe) |
| 2 | `f02_concatenacion_bucle` | Concatenación `+=` en bucle | **conserva** (3/3 pasan) | **rompe** | `test_varias_etiquetas`, `test_omite_vacias` | Sí (conserva / rompe) |
| 3 | `f03_range_len` | `range(len())` evitable | **conserva** (2/2 pasan) | **rompe** | `test_dos_productos`, `test_un_producto` | Sí (conserva / rompe) |
| 4 | `f04_membresia_lista` | Búsqueda lineal repetida | **conserva** (3/3 pasan) | **rompe** | `test_conserva_orden`, `test_conserva_repetidos` | Sí (conserva / rompe) |
| 5 | `f05_append_bucle` | `append` en lugar de listcomp | **conserva** (3/3 pasan) | **rompe** | `test_omite_negativos` | Sí (conserva / rompe) |
| 6 | `f06_default_mutable` | Acumulador mutable por defecto | **conserva** (3/3 pasan) | **rompe** | `test_devuelve_la_misma_lista` | Sí (conserva / rompe) |
| 7 | `f07_except_amplio` | `except Exception` amplio | **conserva** (3/3 pasan) | **rompe** | `test_texto_invalido` | Sí (conserva / rompe) |
| 8 | `f08_comparacion_boolean` | Comparación redundante `== True` | **conserva** (3/3 pasan) | **rompe** | `test_sin_autoria`, `test_sin_borrador` | Sí (conserva / rompe) |
| 9 | `f09_token_hardcodeado` | Token embebido (sin pruebas manuales) | **no se pudo validar** | **no se pudo validar** | — (Sin pruebas nunca es conserva) | Sí (Regla A12.2) |
| 10 | `f10_ruta_sin_validar` | Path traversal (sin pruebas manuales) | **no se pudo validar** | **no se pudo validar** | — (Sin pruebas nunca es conserva) | Sí (Regla A12.2) |

### Resumen de aceptación:
- **Casos con pruebas preexistentes (8/8):** 100% de efectividad (8 de 8 «conserva» con la correcta y 8 de 8 «rompe» con la saboteada, superando el umbral de 4 de 5 exigido por A12.3).
- **Casos sin pruebas (2/2):** Cumplen la regla estricta: responden «no se pudo validar», garantizando que ninguna corrección no verificada sea erróneamente marcada como recomendada.

---

## 3. Verificación de la Suite

- Suite de validación: `api/tests/test_validacion_alternativa.py` (5 passed).
- Suite de alternativas: `api/tests/test_alternativas_servicio.py` y `test_alternativas_ruta.py` (47 passed).
- Suite completa de la API: **924 passed, 3 skipped en verde**.
