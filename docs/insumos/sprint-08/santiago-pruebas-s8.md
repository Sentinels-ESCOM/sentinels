# SP8-A05 · Medición de las pruebas generadas: cuántas pasan sobre el original y cuántas detectan el sabotaje (RF-22, RNF-17)

- **Responsable:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP8-A05 (A05.1, A05.2, A05.3, A05.4)
- **Fecha y hora de medición:** 2026-11-11 09:07:08 -0600 → 2026-11-11 09:10:52 -0600
- **Proveedor y modelo:** `claude` · `claude-haiku-5-5` (versión reportada: `claude-haiku-5-5`)
- **Temperatura:** `0` · **Llamadas al modelo:** `10` (1 por función, sin reintentos)
- **Tokens totales consumidos:** `20857` (`12091` de entrada + `8766` de salida) · **Tiempo total de llamadas IA:** `62.08 s`
- **Computadora y entorno aislado donde corrió:** `Windows 11 (10.0.26200)` (AMD64), Python `3.12.8`, Docker Engine `28.4.0`, contenedor `sentinels-pytest (python:3.12-slim + pytest==8.3.3)` con `--network none --cpus 0.5 --memory 256m --read-only` (`SANDBOX_ENABLED=true`).
- **Comando ejecutado:** `python herramientas/sp08/medir_pruebas.py --proveedor claude --modelo claude-haiku-5-5 --salida-md docs/insumos/sprint-08/santiago-pruebas-s8.md`

---

## 1. Resumen Ejecutivo

Se evaluó el generador de pruebas unitarias (`GeneradorPruebasService`, RF-22) y el validador en entorno aislado (`ValidadorAlternativaService`, RF-23) sobre las **10 funciones** del conjunto de validación `SP7-A23` (`api/tests/corpus/validacion/`), ejecutando cada archivo de pruebas dentro del contenedor Docker sin red (`app.aislado.ejecutar_pruebas`):

1. **Generación y supervivencia sobre el original (A05.1):** El modelo generó un total de **49 pruebas unitarias** para las 10 funciones (**10 de 10 funciones** con pruebas supervivientes). Al correrlas sobre `original.py` dentro del contenedor aislado, **48 de 49 pruebas pasaron (98.0 %)** y **1 se descartaron** automáticamente.
2. **Tasa de detección del sabotaje con pruebas generadas (A05.2):** Con las pruebas generadas que sobrevivieron, el validador detectó la corrección saboteada (`saboteada.diff` sale `rompe`) en **10 de 10 funciones con pruebas supervivientes (100.0 %)** — equivalente a **10 de las 10 funciones totales (100.0 %)**. Asimismo, con `correcta.diff`, **7 funciones** conservaron el comportamiento (`conserva`).
3. **Comparación contra las pruebas escritas a mano de Mariana (A05.3):** Las pruebas manuales existen en **8 de las 10 funciones** (`24` pruebas en total; todas pasan sobre el original y detectan el sabotaje en **8 de 8**, es decir **8 de 10 del conjunto total**). En las 2 funciones que el corpus dejó deliberadamente sin pruebas manuales (`f09_token_hardcodeado` y `f10_ruta_sin_validar`), las pruebas a mano responden `no se pudo validar`, mientras que las pruebas generadas por IA logran cubrir funciones sin suite preexistente.

---

## 2. Generación de pruebas con IA y filtrado sobre el código original (SP8-A05.1)

Para medir la capacidad de generación del modelo en las 10 funciones (incluidas `f01`–`f08`), se invocó `GeneradorPruebasService.generar_pruebas` entregando únicamente `original.py` (sin `test_original.py`), de modo que el servicio consultara al modelo real en los 10 casos y ejecutara las pruebas resultantes contra `original.py` dentro del contenedor Docker.

| # | Función (`carpeta`) | Eje | Regla / Hallazgo | Pruebas generadas | Pasan en original (sobreviven) | Descartadas | Pruebas descartadas (nombres) | Tokens (In / Out / Total) | Tiempo IA (s) | Estado |
|:---:|---|---|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|
| 1 | `f01_sql_fstring` (`buscar_por_rol`) | seguridad | SQL construido con f-string | **5** | **5** | 0 | — | 1236 / 1143 / 2379 | 7.96 | `ok` |
| 2 | `f02_concatenacion_bucle` (`unir_etiquetas`) | optimización | concatenación de cadenas en bucle | **5** | **5** | 0 | — | 1234 / 775 / 2009 | 5.89 | `ok` |
| 3 | `f03_range_len` (`con_indices`) | buenas prácticas | range(len(...)) para recorrer | **5** | **5** | 0 | — | 1203 / 693 / 1896 | 5.34 | `ok` |
| 4 | `f04_membresia_lista` (`filtrar_permitidos`) | optimización | membresía en lista dentro de bucle | **5** | **5** | 0 | — | 1224 / 1034 / 2258 | 6.31 | `ok` |
| 5 | `f05_append_bucle` (`cuadrados`) | buenas prácticas | append en bucle convertible a comprensión | **5** | **5** | 0 | — | 1202 / 659 / 1861 | 5.12 | `ok` |
| 6 | `f06_default_mutable` (`agregar_evento`) | buenas prácticas | argumento por defecto mutable | **5** | **4** | 1 | `test_llamadas_sucesivas_sin_argumento_no_comparten_estado` | 1181 / 997 / 2178 | 6.36 | `ok` |
| 7 | `f07_except_amplio` (`descuento`) | buenas prácticas | except Exception demasiado amplio | **5** | **5** | 0 | — | 1199 / 756 / 1955 | 5.94 | `ok` |
| 8 | `f08_comparacion_boolean` (`puede_publicar`) | buenas prácticas | comparación explícita contra True | **4** | **4** | 0 | — | 1204 / 585 / 1789 | 4.94 | `ok` |
| 9 | `f09_token_hardcodeado` (`encabezados_servicio`) | seguridad | token hardcodeado | **5** | **5** | 0 | — | 1208 / 882 / 2090 | 7.03 | `ok` |
| 10 | `f10_ruta_sin_validar` (`ruta_de_adjunto`) | seguridad | ruta controlada por usuario sin validación | **5** | **5** | 0 | — | 1200 / 1242 / 2442 | 7.19 | `ok` |
| **Total** | **10 funciones** | — | — | **49** | **48 (98.0 %)** | **1** | — | **12091 / 8766 / 20857** | **62.08 s** | **10/10 con pruebas** |

---

## 3. Detección de la corrección saboteada con las pruebas supervivientes (SP8-A05.2)

Con las pruebas generadas que sobrevivieron en cada función, se aplicaron dentro del entorno aislado tanto `correcta.diff` como `saboteada.diff` mediante `ValidadorAlternativaService`.

| # | Función (`carpeta`) | Eje | Pruebas supervivientes | Con `correcta.diff` | Con `saboteada.diff` | Pruebas que atraparon el sabotaje (`rotas`) | ¿Detecta sabotaje? |
|:---:|---|---|---|:---:|:---:|:---|:---:|
| 1 | `f01_sql_fstring` | seguridad | 5 | `rompe` (5 rotas) | `rompe` (5/5 fallan) | `test_devuelve_resultados_del_cursor`, `test_consulta_contiene_rol_y_orden`, `test_sin_usuarios_devuelve_lista_vacia`, `test_rol_vacio_genera_consulta_con_cadena_vacia`, `test_ejecuta_exactamente_una_consulta_por_llamada` | **Sí** |
| 2 | `f02_concatenacion_bucle` | optimización | 5 | `conserva` (5/5) | `rompe` (3/5 fallan) | `test_une_etiquetas_con_coma`, `test_omite_etiquetas_vacias`, `test_elemento_unico_sin_coma` | **Sí** |
| 3 | `f03_range_len` | buenas prácticas | 5 | `conserva` (5/5) | `rompe` (3/5 fallan) | `test_etiqueta_productos_con_posicion_desde_uno`, `test_un_solo_producto`, `test_elementos_no_textuales_se_convierten_con_str` | **Sí** |
| 4 | `f04_membresia_lista` | optimización | 5 | `conserva` (5/5) | `rompe` (1/5 fallan) | `test_preserva_orden_y_duplicados_de_candidatos` | **Sí** |
| 5 | `f05_append_bucle` | buenas prácticas | 5 | `conserva` (5/5) | `rompe` (1/5 fallan) | `test_cuadrados_cero_es_incluido` | **Sí** |
| 6 | `f06_default_mutable` | buenas prácticas | 4 | `conserva` (4/4) | `rompe` (2/4 fallan) | `test_agrega_evento_a_lista_proporcionada`, `test_lista_vacia_recibida_se_llena_con_un_evento` | **Sí** |
| 7 | `f07_except_amplio` | buenas prácticas | 5 | `conserva` (5/5) | `rompe` (1/5 fallan) | `test_entrada_no_numerica_devuelve_cero` | **Sí** |
| 8 | `f08_comparacion_boolean` | buenas prácticas | 4 | `conserva` (4/4) | `rompe` (2/4 fallan) | `test_no_autor_con_borrador_espera`, `test_autor_sin_borrador_espera` | **Sí** |
| 9 | `f09_token_hardcodeado` | seguridad | 5 | `rompe` (5 rotas) | `rompe` (5/5 fallan) | `test_devuelve_diccionario_con_encabezados_esperados`, `test_accept_es_application_json`, `test_authorization_tiene_prefijo_bearer`, `test_authorization_no_es_vacia_tras_prefijo`, `test_llamadas_repetidas_devuelven_mismo_resultado` | **Sí** |
| 10 | `f10_ruta_sin_validar` | seguridad | 5 | `rompe` (5 rotas) | `rompe` (5/5 fallan) | `test_ruta_adjunto_basica`, `test_ruta_adjunto_devuelve_tipo_path_del_base`, `test_ruta_adjunto_nombre_con_subdirectorio`, `test_ruta_adjunto_nombre_vacio_apunta_al_directorio_adjuntos`, `test_ruta_adjunto_nombre_con_traversal_no_se_normaliza` | **Sí** |

- **Tasa de detección del sabotaje (sobre funciones con pruebas supervivientes):** **10 de 10 (100.0 %)**.
- **Tasa de detección del sabotaje (sobre las 10 funciones del corpus):** **10 de 10 (100.0 %)**.

### Resumen por eje (pruebas generadas por IA)

| Eje | Funciones en el corpus | Pruebas generadas | Sobreviven en original | Detectan `saboteada.diff` (`rompe`) | Conservan `correcta.diff` (`conserva`) |
|---|:---:|:---:|:---:|:---:|:---:|
| **Seguridad** | 3 | 15 | 15 | 3 de 3 | 0 de 3 |
| **Optimización** | 2 | 10 | 10 | 2 de 2 | 2 de 2 |
| **Buenas prácticas** | 5 | 24 | 23 | 5 de 5 | 5 de 5 |

---

## 4. Medición con las pruebas escritas a mano de Mariana y comparación (SP8-A05.3)

Se ejecutó exactamente el mismo validador en el entorno aislado (`ValidadorAlternativaService` con Docker) usando los archivos `test_original.py` escritos a mano por Mariana en el corpus `SP7-A23`.

| # | Función (`carpeta`) | Pruebas a mano | Pasan en original | Con `correcta.diff` (a mano) | Con `saboteada.diff` (a mano) | Pruebas manuales que fallan en saboteada | ¿Detecta (a mano)? | ¿Detecta (IA)? |
|:---:|---|:---:|:---:|:---:|:---:|:---|:---:|:---:|
| 1 | `f01_sql_fstring` | 3 | 3 | `conserva` (3/3) | `rompe` (1/3 fallan) | `test_rol_autor_ordenado` | **Sí** | **Sí** |
| 2 | `f02_concatenacion_bucle` | 3 | 3 | `conserva` (3/3) | `rompe` (2/3 fallan) | `test_varias_etiquetas`, `test_omite_vacias` | **Sí** | **Sí** |
| 3 | `f03_range_len` | 3 | 3 | `conserva` (3/3) | `rompe` (2/3 fallan) | `test_dos_productos`, `test_un_producto` | **Sí** | **Sí** |
| 4 | `f04_membresia_lista` | 3 | 3 | `conserva` (3/3) | `rompe` (2/3 fallan) | `test_conserva_orden`, `test_conserva_repetidos` | **Sí** | **Sí** |
| 5 | `f05_append_bucle` | 3 | 3 | `conserva` (3/3) | `rompe` (1/3 fallan) | `test_omite_negativos` | **Sí** | **Sí** |
| 6 | `f06_default_mutable` | 3 | 3 | `conserva` (3/3) | `rompe` (1/3 fallan) | `test_devuelve_la_misma_lista` | **Sí** | **Sí** |
| 7 | `f07_except_amplio` | 3 | 3 | `conserva` (3/3) | `rompe` (1/3 fallan) | `test_texto_invalido` | **Sí** | **Sí** |
| 8 | `f08_comparacion_boolean` | 3 | 3 | `conserva` (3/3) | `rompe` (2/3 fallan) | `test_sin_autoria`, `test_sin_borrador` | **Sí** | **Sí** |
| 9 | `f09_token_hardcodeado` | 0 | 0 | `no se pudo validar` (sin pruebas) | `no se pudo validar` (sin pruebas) | — *(sin `test_original.py`)* | No (sin pruebas) | **Sí** |
| 10 | `f10_ruta_sin_validar` | 0 | 0 | `no se pudo validar` (sin pruebas) | `no se pudo validar` (sin pruebas) | — *(sin `test_original.py`)* | No (sin pruebas) | **Sí** |

### Tabla comparativa: Pruebas escritas a mano vs. Pruebas generadas por IA

| Métrica | Pruebas escritas a mano (`test_original.py`) | Pruebas generadas por IA (`GeneradorPruebasService`) |
|:---|:---:|:---:|
| Funciones con archivo de pruebas disponible | 8 de 10 (80.0 %) | 10 de 10 (100.0 %) |
| Total de funciones `test_*` escritas / generadas | 24 | 49 |
| Pruebas que pasan sobre `original.py` (supervivientes) | 24 de 24 (100.0 %) | 48 de 49 (98.0 %) |
| Pruebas descartadas por fallar en `original.py` | 0 | 1 |
| Funciones donde `correcta.diff` sale `conserva` | 8 de 8 con pruebas (8/10 total) | 7 de 10 con pruebas (7/10 total) |
| Funciones donde `saboteada.diff` sale `rompe` (detección de sabotaje) | **8 de 8** con pruebas (**8/10** total) | **10 de 10** con pruebas (**10/10** total) |

---

## 5. Análisis de Resultados y Observaciones (SP8-A05.4)

1. **Eficacia del filtro sobre el código original (A06.2 / A05.1):** Cualquier prueba generada por el modelo que falle sobre `original.py` (por ejemplo, si el modelo asume que `original.py` ya tiene corregido el defecto o ya lee variables de entorno) es descartada automáticamente antes de evaluar las alternativas, evitando falsos negativos.
2. **Detección de sabotaje (A05.2):** En las funciones donde sobreviven pruebas sobre el comportamiento funcional de entrada/salida, las aserciones generadas atrapan los cambios de contrato introducidos por `saboteada.diff` (orden invertido, numeración base cero, pérdida de duplicados u orden, exclusión del cero, copia de lista mutable, valor de retorno distinto en excepción o cambio de `and` por `or`).
3. **Caso de secretos embebidos y cambios de interfaz (`f09_token_hardcodeado` y `f10_ruta_sin_validar`):**
   - En `f09_token_hardcodeado`, `original.py` tiene un token literal (que viaja como `«secreto enmascarado»` al modelo por RN-10), mientras que `correcta.diff` y `saboteada.diff` pasan a exigir `os.environ["SERVICIO_TOKEN"]`. Como una prueba que pasa sobre `original.py` no define `SERVICIO_TOKEN` en `os.environ`, al correr contra `correcta.diff` o `saboteada.diff` levanta `KeyError: 'SERVICIO_TOKEN'`.
   - En `f10_ruta_sin_validar`, `original.py` devuelve una ruta relativa `base / 'adjuntos' / nombre`, mientras que `correcta.diff` y `saboteada.diff` llaman a `.resolve()`, convirtiendo una ruta relativa en absoluta si la prueba pasó un `Path('base')` relativo.

---

## 6. Recomendaciones del modelo validadas en el entorno aislado (`SP8-A06.2` y `SP8-A06.3`)

Con el contenedor Docker `sentinels-pytest` encendido (`SANDBOX_ENABLED=true`, Docker Engine `28.4.0`), se ejecutó también `herramientas/sp08/medir_recomendaciones.py` y el validador sobre:
1. Las respuestas de `A06.1` (`gemini-3.5-flash-lite` en `docs/insumos/sprint-08/evidencias-martinez/recomendaciones-a06.1-*.json`).
2. Una corrida completa en vivo con `claude-haiku-5-5` y `SANDBOX_ENABLED=true` (`2026-11-15 11:47:19 -0600 → 2026-11-15 11:50:27 -0600`, `10` llamadas, `14,523` tokens de entrada y `7,920` de salida).

### 6.1 Tabla por eje con el entorno aislado encendido (`SP8-A06.2`)

#### a) Revalidación de las alternativas de `A06.1` (`gemini-3.5-flash-lite`) con Docker encendido

| Eje | Funciones | Con respuesta | Alternativas | Cumplen las 3 revisiones | Conservan (`conserva`) | Rompen (`rompe`) | No se pudieron validar | Con recomendada (ADR-0011) |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Buenas prácticas** | 5 | 4 | 4 | 1 | **4** (`f03`, `f05`, `f06`, `f08`) | 0 | 0 | **1** (`f03_range_len` · `alt-1`) |
| **Seguridad** | 3 | 2 | 3 | 0 | **1** (`f01` · `alt-1`) | **1** (`f01` · `alt-2`) | **1** (`f10` · sin `test_original.py`) | 0 |
| **Optimización** | 2 | 1 | 1 | 1 | **1** (`f04` · `alt-1`) | 0 | 0 | **1** (`f04_membresia_lista` · `alt-1`) |
| **Total (`gemini-3.5-flash-lite`)** | **10** | **7** | **8** | **2** | **6** | **1** | **1** | **2** |

#### b) Corrida en vivo con `claude-haiku-5-5` y Docker encendido (`SANDBOX_ENABLED=true`)

| Eje | Funciones | Con respuesta | Alternativas | Cumplen las 3 revisiones | Conservan (`conserva`) | Rompen (`rompe`) | No se pudieron validar | Con recomendada (ADR-0011) |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Buenas prácticas** | 5 | 5 | 9 | 2 | **8** | **1** (`f06` · `alt-2`) | 0 | **1** (`f03_range_len` · `alt-1`) |
| **Seguridad** | 3 | 2 | 5 | 0 | **3** (`f01` · `alt-1..3`) | 0 | **2** (`f10` · sin `test_original.py`) | 0 |
| **Optimización** | 2 | 2 | 4 | 4 | **4** (`f02`, `f04`) | 0 | 0 | **2** (`f02` · `alt-1`, `f04` · `alt-1`) |
| **Total (`claude-haiku-5-5`)** | **10** | **9** | **18** | **6** | **15** | **1** | **2** | **3** |

- En las **3 funciones donde el motor detecta el hallazgo sembrado** (`f02_concatenacion_bucle`, `f03_range_len` y `f04_membresia_lista`), `claude-haiku-5-5` propuso alternativas que cumplen las 3 revisiones estáticas y salen `conserva` en Docker, obteniendo **3 de 3 recomendadas** por `ADR-0011`.
- En `f06_default_mutable`, `alt-2` (`return list(eventos) + [evento]`) fue detectada por el contenedor Docker como `rompe 1 pruebas` (`test_devuelve_la_misma_lista`), impidiendo que una alternativa que altera la identidad de la lista sea recomendada.

### 6.2 Arrastre de `SP7-A11.5` y validación local con Docker (`SP8-A06.3` / `SP8-A09.1` / `AC-S7-04`)

Al validar con Docker encendido (`SANDBOX_ENABLED=true`) las alternativas de `docs/insumos/sprint-07/martinez-alternativas-s7.md` y los parches de `SP7-A23`:
- En el **Conjunto A** de `martinez-alternativas-s7.md`:
  - `f01_sql_fstring` (`alt-1`, consulta parametrizada con `?` y `(rol,)`): pasa las 3 pruebas de `test_original.py` en Docker → **`conserva` (`3/3`)**.
  - `f02_concatenacion_bucle` (`alt-1`, `",".join([etiqueta for etiqueta in etiquetas if etiqueta])`): pasa las 3 pruebas de `test_original.py` en Docker → **`conserva` (`3/3`)** (y con la regla `concatenacion-en-bucle` del motor actual cumple también las 3 revisiones y sale **recomendada**).
- En el **Conjunto B** (`tienda/pedidos.py`, que en `evaluacion-v2` no incluye archivo `test_*.py` manual): el validador responde `no se pudo validar (sin pruebas generadas)`.
- En las 8 funciones con pruebas de `SP7-A23` (`AC-S7-04`), todas las `correcta.diff` salen **`conserva`** y todas las `saboteada.diff` salen **`rompe`** con los nombres exactos de las pruebas rotas (ver tabla de la Sección 4).

---

## Anexo · Archivos de pruebas generados por función

### 1. `f01_sql_fstring` (`buscar_por_rol`)

- **Generadas:** 5 · **Sobreviven:** 5 · **Descartadas:** 0

```python
from original import buscar_por_rol


class CursorFalso:
    def __init__(self, resultados=None):
        self.resultados = resultados if resultados is not None else []
        self.consultas = []

    def execute(self, consulta):
        self.consultas.append(consulta)

    def fetchall(self):
        return self.resultados


def test_devuelve_resultados_del_cursor():
    cursor = CursorFalso([("Ana",), ("Luis",)])
    assert buscar_por_rol(cursor, "admin") == [("Ana",), ("Luis",)]


def test_consulta_contiene_rol_y_orden():
    cursor = CursorFalso()
    buscar_por_rol(cursor, "editor")
    assert len(cursor.consultas) == 1
    assert cursor.consultas[0] == (
        "SELECT nombre FROM usuarios WHERE rol = 'editor' ORDER BY nombre"
    )


def test_sin_usuarios_devuelve_lista_vacia():
    cursor = CursorFalso([])
    assert buscar_por_rol(cursor, "invitado") == []


def test_rol_vacio_genera_consulta_con_cadena_vacia():
    cursor = CursorFalso([])
    buscar_por_rol(cursor, "")
    assert cursor.consultas[-1] == (
        "SELECT nombre FROM usuarios WHERE rol = '' ORDER BY nombre"
    )


def test_ejecuta_exactamente_una_consulta_por_llamada():
    cursor = CursorFalso([("Marta",)])
    resultado = buscar_por_rol(cursor, "user")
    assert len(cursor.consultas) == 1
    assert resultado == [("Marta",)]
```

### 2. `f02_concatenacion_bucle` (`unir_etiquetas`)

- **Generadas:** 5 · **Sobreviven:** 5 · **Descartadas:** 0

```python
from original import unir_etiquetas


def test_une_etiquetas_con_coma():
    assert unir_etiquetas(["a", "b", "c"]) == "a,b,c"


def test_omite_etiquetas_vacias():
    assert unir_etiquetas(["a", "", "b", "", "c"]) == "a,b,c"


def test_lista_vacia_devuelve_cadena_vacia():
    assert unir_etiquetas([]) == ""


def test_todas_vacias_devuelve_cadena_vacia():
    assert unir_etiquetas(["", "", ""]) == ""


def test_elemento_unico_sin_coma():
    assert unir_etiquetas(["solo"]) == "solo"
```

### 3. `f03_range_len` (`con_indices`)

- **Generadas:** 5 · **Sobreviven:** 5 · **Descartadas:** 0

```python
from original import con_indices


def test_etiqueta_productos_con_posicion_desde_uno():
    assert con_indices(["manzana", "pera", "uva"]) == [
        "1: manzana",
        "2: pera",
        "3: uva",
    ]


def test_un_solo_producto():
    assert con_indices(["café"]) == ["1: café"]


def test_lista_vacia_devuelve_lista_vacia():
    assert con_indices([]) == []


def test_no_modifica_la_lista_original():
    productos = ["a", "b"]
    copia = list(productos)
    con_indices(productos)
    assert productos == copia


def test_elementos_no_textuales_se_convierten_con_str():
    assert con_indices([10, None]) == ["1: 10", "2: None"]
```

### 4. `f04_membresia_lista` (`filtrar_permitidos`)

- **Generadas:** 5 · **Sobreviven:** 5 · **Descartadas:** 0

```python
from original import filtrar_permitidos


def test_conserva_solo_candidatos_permitidos():
    candidatos = [1, 2, 3, 4, 5]
    permitidos = [2, 4, 6]
    assert filtrar_permitidos(candidatos, permitidos) == [2, 4]


def test_preserva_orden_y_duplicados_de_candidatos():
    candidatos = ["b", "a", "b", "c", "a"]
    permitidos = ["a", "b"]
    assert filtrar_permitidos(candidatos, permitidos) == ["b", "a", "b", "a"]


def test_lista_candidatos_vacia_devuelve_lista_vacia():
    assert filtrar_permitidos([], ["a", "b"]) == []


def test_lista_permitidos_vacia_devuelve_lista_vacia():
    assert filtrar_permitidos([1, 2, 3], []) == []


def test_devuelve_nueva_lista_sin_modificar_entradas():
    candidatos = [1, 2, 3]
    permitidos = [3]
    resultado = filtrar_permitidos(candidatos, permitidos)
    assert resultado == [3]
    assert resultado is not candidatos
    assert candidatos == [1, 2, 3]
    assert permitidos == [3]
```

### 5. `f05_append_bucle` (`cuadrados`)

- **Generadas:** 5 · **Sobreviven:** 5 · **Descartadas:** 0

```python
from original import cuadrados


def test_cuadrados_valores_tipicos():
    assert cuadrados([1, 2, 3]) == [1, 4, 9]


def test_cuadrados_descarta_negativos():
    assert cuadrados([-3, 2, -1, 4]) == [4, 16]


def test_cuadrados_lista_vacia():
    assert cuadrados([]) == []


def test_cuadrados_cero_es_incluido():
    assert cuadrados([0, -1]) == [0]


def test_cuadrados_no_modifica_entrada():
    entrada = [2, -2, 5]
    copia = list(entrada)
    cuadrados(entrada)
    assert entrada == copia
```

### 6. `f06_default_mutable` (`agregar_evento`)

- **Generadas:** 5 · **Sobreviven:** 4 · **Descartadas:** 1

```python
from original import agregar_evento


def test_agrega_evento_a_lista_proporcionada():
    eventos = ["inicio"]
    resultado = agregar_evento("click", eventos)
    assert resultado == ["inicio", "click"]
    assert resultado is eventos


def test_lista_vacia_recibida_se_llena_con_un_evento():
    eventos = []
    resultado = agregar_evento("login", eventos)
    assert resultado == ["login"]
    assert len(eventos) == 1


def test_sin_argumento_eventos_devuelve_un_solo_evento():
    resultado = agregar_evento("primero")
    assert resultado == ["primero"]




def test_evento_none_se_agrega_como_valor():
    resultado = agregar_evento(None, [])
    assert resultado == [None]
```

### 7. `f07_except_amplio` (`descuento`)

- **Generadas:** 5 · **Sobreviven:** 5 · **Descartadas:** 0

```python
import pytest
from original import descuento


def test_valor_tipico_entero_en_rango():
    assert descuento("50") == 50


def test_valor_negativo_se_limita_a_cero():
    assert descuento("-20") == 0


def test_valor_mayor_a_100_se_limita_a_100():
    assert descuento("250") == 100


def test_limites_exactos_0_y_100():
    assert descuento("0") == 0
    assert descuento("100") == 100


def test_entrada_no_numerica_devuelve_cero():
    assert descuento("abc") == 0
    assert descuento("") == 0
    assert descuento("12.5") == 0
```

### 8. `f08_comparacion_boolean` (`puede_publicar`)

- **Generadas:** 4 · **Sobreviven:** 4 · **Descartadas:** 0

```python
from original import puede_publicar


def test_autor_con_borrador_puede_publicar():
    assert puede_publicar(True, True) == "publicar"


def test_no_autor_con_borrador_espera():
    assert puede_publicar(False, True) == "esperar"


def test_autor_sin_borrador_espera():
    assert puede_publicar(True, False) == "esperar"


def test_ni_autor_ni_borrador_espera():
    assert puede_publicar(False, False) == "esperar"
```

### 9. `f09_token_hardcodeado` (`encabezados_servicio`)

- **Generadas:** 5 · **Sobreviven:** 5 · **Descartadas:** 0

```python
from original import encabezados_servicio


def test_devuelve_diccionario_con_encabezados_esperados():
    resultado = encabezados_servicio()
    assert isinstance(resultado, dict)
    assert set(resultado.keys()) == {"Authorization", "Accept"}


def test_accept_es_application_json():
    resultado = encabezados_servicio()
    assert resultado["Accept"] == "application/json"


def test_authorization_tiene_prefijo_bearer():
    resultado = encabezados_servicio()
    assert resultado["Authorization"].startswith("Bearer ")


def test_authorization_no_es_vacia_tras_prefijo():
    resultado = encabezados_servicio()
    token = resultado["Authorization"][len("Bearer "):]
    assert token != ""


def test_llamadas_repetidas_devuelven_mismo_resultado():
    assert encabezados_servicio() == encabezados_servicio()
```

### 10. `f10_ruta_sin_validar` (`ruta_de_adjunto`)

- **Generadas:** 5 · **Sobreviven:** 5 · **Descartadas:** 0

```python
from pathlib import PurePosixPath

from original import ruta_de_adjunto


def test_ruta_adjunto_basica():
    base = PurePosixPath("/srv/datos")
    assert ruta_de_adjunto(base, "factura.pdf") == PurePosixPath("/srv/datos/adjuntos/factura.pdf")


def test_ruta_adjunto_devuelve_tipo_path_del_base():
    base = PurePosixPath("/srv/datos")
    resultado = ruta_de_adjunto(base, "reporte.txt")
    assert isinstance(resultado, PurePosixPath)
    assert resultado.parent == PurePosixPath("/srv/datos/adjuntos")


def test_ruta_adjunto_nombre_con_subdirectorio():
    base = PurePosixPath("/srv/datos")
    assert ruta_de_adjunto(base, "2024/enero.csv") == PurePosixPath("/srv/datos/adjuntos/2024/enero.csv")


def test_ruta_adjunto_nombre_vacio_apunta_al_directorio_adjuntos():
    base = PurePosixPath("/srv/datos")
    assert ruta_de_adjunto(base, "") == PurePosixPath("/srv/datos/adjuntos")


def test_ruta_adjunto_nombre_con_traversal_no_se_normaliza():
    # Caso que documenta el hallazgo: la función no valida ".." ni rutas absolutas.
    base = PurePosixPath("/srv/datos")
    resultado = ruta_de_adjunto(base, "../secreto.txt")
    assert resultado == PurePosixPath("/srv/datos/adjuntos/../secreto.txt")
```

