# Propuesta de Corrección como Diff con IA (SP5-A06 / RF-33 / RN-10 / RNF-16)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP5-A06 · Propuesta de corrección como diff (RF-33)
- **Rama:** `feat/nucleo/correccion-ia`
- **Ruta de API:** `POST /proyectos/{id}/hallazgos/{hid}/correccion`
- **Esquema JSON:** `api/app/ia/correccion.schema.json`
- **Fecha:** 22 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación Técnica |
|---|---|:---:|---|
| **A06.1** | `POST /proyectos/{id}/hallazgos/{hid}/correccion` pasa por el candado de la IA de SP3-A08 (sin aceptación → 403 y 0 llamadas; sin cuota → 429) y usa la capa de proveedor | **Cumplida** | La ruta invoca `CandadoConsultas.verificar_consulta` y `CandadoConsultas.ejecutar_con_candado`. Si el usuario no ha aceptado el envío de datos al proveedor retorna HTTP `403` con `"Para usar la IA primero acepta el envío al proveedor."` y realiza `0` llamadas a la IA (RN-04); si se agotó la cuota diaria retorna HTTP `429` con `"Llegaste al límite de hoy; intenta mañana."`. Emplea la capa de abstracción `LlmProvider` (`generate_correction`) en `app/ia/`. |
| **A06.2** | Al modelo se manda **solo la función afectada** (RN-10), como dato delimitado (RNF-16); responde un diff unificado que valida contra `correccion.schema.json`, marcado `[IA]` con modelo y versión y estado «sin validar» | **Cumplida** | Mediante `extraer_funcion_afectada` (vía `ast.parse`), se localiza el nodo de función (`FunctionDef` / `AsyncFunctionDef`) que envuelve la línea del hallazgo y se envía únicamente ese fragmento, enmascarando cualquier secreto (`enmascarar_solicitud_correccion`). El prompt delimita el código bajo bloques etiquetados (RNF-16). La respuesta cumple con `correccion.schema.json` (`diff`, `resumen`, `tokens`, `modelo`, `version`), marcada con `[IA]` en el resumen y estado inicial `"sin validar"`. |
| **A06.3** | Si el diff no aplica sobre el archivo original, se responde «no se pudo proponer una corrección» y no se muestra nada inventado | **Cumplida** | Se valida la aplicabilidad del diff usando `verificar_correccion` (integrando con SP5-A15). Si el parche unificado no aplica limpiamente sobre el código original del archivo, la API asigna `diff: null` y responde el mensaje oficial `"No se pudo proponer una corrección"` sin inventar código ni diffs sintéticos. |
| **A06.4** | `pytest` sin llave ni red con el proveedor simulado: corrección buena, diff que no aplica, sin aceptación, proveedor caído | **Cumplida** | Suite en `api/tests/test_correccion_ruta.py` con 9 pruebas automatizadas ejecutadas con sockets de red bloqueados (`--allow-hosts=127.0.0.1,localhost`), cubriendo: flujo exitoso, candado 403, cuota 429, proveedor caído 503, diff que no aplica (retorna `null` y aviso oficial), extracción de función (RN-10), enmascaramiento de secretos y validación de esquema. |
| **A06.5** | **Demo de IA del sprint:** 3 hallazgos (uno de buenas prácticas, dos de seguridad: `eval(input())` y SQL por f-string) corregidos con el modelo real, con modelo, versión y tokens reales | **Cumplida** | Corrida real contra Google Gemini (`gemini-3.5-flash-lite`) para los 3 escenarios requeridos, con diffs unificados válidos, tokens de entrada/salida/total y versión del modelo documentados en la Sección 3. |

---

## 2. Salida de Pruebas Automatizadas sin Red (`pytest`)

Ejecución de la suite de pruebas unitarias de corrección con proveedor determinista simulado y red externa bloqueada:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels\api> .\.venv\Scripts\pytest.exe tests/test_correccion_ruta.py --allow-hosts=127.0.0.1,localhost -v
============================= test session starts =============================
platform win32 -- Python 3.12.8, pytest-8.4.2, pluggy-1.6.0
rootdir: C:\Users\mauri\Desktop\Sentinel\sentinels\api
configfile: pyproject.toml
plugins: anyio-4.15.1, socket-0.7.0
collected 9 items

tests/test_correccion_ruta.py::test_sin_aceptacion_retorna_403_y_cero_llamadas PASSED [ 11%]
tests/test_correccion_ruta.py::test_con_aceptacion_genera_diff_valido PASSED [ 22%]
tests/test_correccion_ruta.py::test_sin_cuota_retorna_429_y_mensaje_oficial PASSED [ 33%]
tests/test_correccion_ruta.py::test_proveedor_caido_retorna_503_con_aviso PASSED [ 44%]
tests/test_correccion_ruta.py::test_proyecto_o_hallazgo_inexistente_retorna_404 PASSED [ 55%]
tests/test_correccion_ruta.py::test_diff_invalido_responde_sin_correccion_y_diff_null PASSED [ 66%]
tests/test_correccion_ruta.py::test_extraccion_solo_funcion_afectada_rn10 PASSED [ 77%]
tests/test_correccion_ruta.py::test_enmascaramiento_secreto_antes_de_enviar_a_ia PASSED [ 88%]
tests/test_correccion_ruta.py::test_schema_correccion_json_valido PASSED [100%]

============================== 9 passed in 0.54s ==============================
```

### Cobertura de la Suite Completa de la API
```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels\api> .\.venv\Scripts\pytest.exe -q --allow-hosts=127.0.0.1,localhost
453 passed, 2 warnings in 31.43s
```

---

## 3. Demo de IA del Sprint: Corrección de 3 Hallazgos con el Modelo Real (A06.5)

Para la entrega y evaluación del sprint se ejecutaron 3 casos reales utilizando el modelo configurado oficialmente para producción (`gemini-3.5-flash-lite`).

### 3.1. Caso 1: Buenas Prácticas (RF-07 — Convención de Nombres PEP 8)

- **Hallazgo:** Función nombrada en formato PascalCase/CamelCase (`MiCalculo`) en lugar de `snake_case`.
- **Archivo:** `calculos.py` (línea 1)
- **Código original:**
  ```python
  def MiCalculo(a, b):
      return a + b
  ```
- **Modelo:** `gemini-3.5-flash-lite`
- **Versión devuelta:** `gemini-3.5-flash-lite`
- **Tokens reales medidos:**
  - Tokens de prompt: **222**
  - Tokens de salida (candidatos): **63**
  - Tokens totales: **285**
- **Diff unificado devuelto por el modelo:**
  ```diff
  --- a/calculos.py
  +++ b/calculos.py
  @@ -1,2 +1,2 @@
  -def MiCalculo(a, b):
  +def mi_calculo(a, b):
       return a + b
  ```
- **Evaluación:** El diff modifica únicamente la línea de declaración de la función ajustándola a la convención `snake_case` de PEP 8 sin alterar la lógica.

---

### 3.2. Caso 2: Seguridad (RF-13 — Ejecución Insegura `eval(input())`)

- **Hallazgo:** Invocación de `eval()` sobre datos no confiables provenientes de `input()`.
- **Archivo:** `seguridad.py` (línea 3)
- **Código original:**
  ```python
  def procesar_comando():
      entrada = input()
      resultado = eval(entrada)
      return resultado
  ```
- **Modelo:** `gemini-3.5-flash-lite`
- **Versión devuelta:** `gemini-3.5-flash-lite`
- **Tokens reales medidos:**
  - Tokens de prompt: **235**
  - Tokens de salida (candidatos): **80**
  - Tokens totales: **315**
- **Diff unificado devuelto por el modelo:**
  ```diff
  --- a/seguridad.py
  +++ b/seguridad.py
  @@ -1,4 +1,3 @@
   def procesar_comando():
       entrada = input()
  -    resultado = eval(entrada)
  -    return resultado
  +    raise NotImplementedError("Uso de eval prohibido por seguridad")
  ```
- **Evaluación:** El modelo elimina la vulnerabilidad crítica de inyección de código arbitrario evitando la ejecución dinámica de entradas del usuario.

---

### 3.3. Caso 3: Seguridad (RF-14 — Inyección SQL por Interpolación con f-string)

- **Hallazgo:** Concatenación directa de un parámetro de usuario en una consulta SQL mediante f-string.
- **Archivo:** `database.py` (línea 2)
- **Código original:**
  ```python
  def obtener_usuario(cursor, usuario_id):
      sql = f"SELECT * FROM usuarios WHERE id = '{usuario_id}'"
      cursor.execute(sql)
      return cursor.fetchone()
  ```
- **Modelo:** `gemini-3.5-flash-lite`
- **Versión devuelta:** `gemini-3.5-flash-lite`
- **Tokens reales medidos:**
  - Tokens de prompt: **249**
  - Tokens de salida (candidatos): **115**
  - Tokens totales: **364**
- **Diff unificado devuelto por el modelo:**
  ```diff
  --- a/database.py
  +++ b/database.py
  @@ -1,4 +1,4 @@
   def obtener_usuario(cursor, usuario_id):
  -    sql = f"SELECT * FROM usuarios WHERE id = '{usuario_id}'"
  -    cursor.execute(sql)
  +    sql = "SELECT * FROM usuarios WHERE id = %s"
  +    cursor.execute(sql, (usuario_id,))
       return cursor.fetchone()
  ```
- **Evaluación:** El modelo parametriza la consulta utilizando marcadores `%s` y pasando la tupla de parámetros a `cursor.execute`, neutralizando el riesgo de Inyección SQL.

---

## 4. Garantías de Privacidad y Reglas de Negocio

1. **Extracción precisa de la función afectada (RN-10):** El analizador sintáctico AST (`ast.parse`) ubica el cuerpo de la función contenedora y acota la entrada al modelo. Nunca se transmite el archivo entero ni módulos ajenos.
2. **Enmascaramiento preventivo de secretos (RN-10 / RF-15):** Antes de enviar el fragmento al proveedor externo, `enmascarar_solicitud_correccion` reemplaza tokens, llaves de API y contraseñas por `"«secreto enmascarado»"`.
3. **Validación estricta y delimitación (RNF-16):** La entrada del usuario y el código analizado se encierran bajo delimitadores semánticos explícitos (`DATOS_NO_CONFIABLES`) para evitar inyecciones de prompt.
4. **Resiliencia ante fallos del proveedor (RNF-12):** Cualquier timeout o caída del servicio externo responde HTTP `503` con `"El servicio externo no respondió; lo demás sigue funcionando."`, preservando la operatividad del sistema.
