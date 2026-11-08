# SP7-A11.5 · Alternativas de corrección con el modelo real (RF-35)

> **Nota sobre el conjunto A.** El motor de Sentinels no detecta los problemas sembrados del conjunto SP7-A23: no están en su lista cerrada de reglas (ruff N/D/E501/F y las reglas propias). La revisión «la regla ya no salta» compara lo que el motor encuentra antes y después del cambio; como antes no encuentra nada, responde «no hay qué resolver» y ninguna alternativa de A cumple las tres revisiones. Por eso, aun con entorno aislado, en A no puede haber «recomendada» (ADR-0011). El conjunto B usa hallazgos que el motor sí produce, que son los que un usuario ve en Vercel.

- Actividad: SP7-A11.5 · Demo de IA del sprint
- Responsable: Luis Fernando Martínez González
- Fecha: 2026-11-08 16:45
- Proveedor: `gemini` · llamadas al modelo: 6 (tope 6 en total, sin reintentos)
- Entorno aislado: apagado (SANDBOX_ENABLED=false)
- Comando: `py -3.12 herramientas/sp07/medir_alternativas.py --salida docs/insumos/sprint-07/martinez-alternativas-s7.md`
- **Casos con respuesta válida: 3 de 6** (6 llamadas, ninguna falla del proveedor):
  - **Respondieron:** A · `f01_sql_fstring` (1 alternativa), B · `tienda/pedidos.py:8` (1) y B · `tienda/pedidos.py:13` (2).
  - **Sin respuesta válida:** A · `f02_concatenacion_bucle`, A · `f03_range_len` y B · `tienda/pedidos.py:25`. El modelo respondió, pero la lista de alternativas quedó vacía y el contrato la rechazó (`AlternativasInvalida: alternativas: [] should be non-empty`). La corrida no distingue si el modelo no mandó ninguna utilizable o si el código descartó las que mandó porque su diff no aplicaba. Es lo mismo que en la web aparece como «respuesta inválida» (503).
- **Historial de intentos:**
  - **2026-11-08 01:04 (S029-P3b):** HTTP 503 de Gemini en la primera llamada; sin medición.
  - **01:08 (S029-P3b.1):** 2 llamadas; f01 respondió y f02 quedó sin alternativas válidas; la corrida se detuvo porque el script paraba ante cualquier error.
  - **16:45 (S030-P2):** esta corrida, con el script corregido para seguir ante respuestas fuera de contrato y con la llave nueva (la anterior estuvo expuesta y se rotó).
- Servicio: `AlternativesService` (el de la ruta), sin Supabase ni HTTP. Al modelo viaja solo
  la función afectada, enmascarada. Las revisiones son estáticas; «recomendada» la calcula el
  código (ADR-0011), nunca el modelo.

## Conjunto A · SP7-A23 (lo pide el LEEME; el motor no tiene estas reglas, ver nota)

Criterio (fijado antes de llamar al modelo): una carpeta por categoría del LEEME del corpus y,
en cada categoría, la de número más bajo con pruebas.

### f01_sql_fstring · seguridad · «SQL construido con f-string» (original.py:6, severidad media)

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 476, salida 375, total 851 · tiempo de la llamada: 1.7 s
- Alternativas devueltas: 1 · razón de una sola: «El uso de consultas parametrizadas es la única forma estándar y segura en Python para evitar la inyección SQL cuando se interactúa con bases de datos relacionales mediante un cursor.»

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 2 | Se reemplaza el uso de una f-string para construir la consulta SQL por una consulta parametrizada utilizando signos de interrogaciRn como marcadores de posiciSn y se pasa el parSmetro rol como una tupla en el mStodo execute. | Previene la inyecciRn SQL al asegurar que el motor de base de datos trate el valor del rol estrictamente como un dato y no como parte de la sentencia ejecutable. | Se conserva la lSgica exacta de la consulta, incluyendo la tabla consultada, el campo devuelto, la condiciRn de filtrado y el ordenamiento ascendente por nombre. | no cumple: regla_resuelta — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: no (el motor no encuentra SQL construido con f-string en original.py en el original; no hay qué resolver); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |

Diff de `alt-1`:

```diff
--- a/original.py
+++ b/original.py
@@ -4,5 +4,5 @@
 def buscar_por_rol(cursor, rol):
     """Devuelve usuarios activos del rol solicitado."""
-    consulta = f"SELECT nombre FROM usuarios WHERE rol = '{rol}' ORDER BY nombre"
-    cursor.execute(consulta)
+    consulta = "SELECT nombre FROM usuarios WHERE rol = ? ORDER BY nombre"
+    cursor.execute(consulta, (rol,))
     return cursor.fetchall()
```

Parecido con `correcta.diff` del corpus: es la misma corrección (consulta parametrizada y la tupla `(rol,)` en `execute`, mismas 2 líneas); cambia solo el marcador, `?` en lugar de `%s`. No decide nada.

### f02_concatenacion_bucle · optimización · «concatenación de cadenas en bucle» (original.py:9, severidad media)

No se obtuvo respuesta: sin respuesta válida: AlternativasInvalida: alternativas: [] should be non-empty

### f03_range_len · buenas prácticas · «range(len(...)) para recorrer» (original.py:7, severidad media)

No se obtuvo respuesta: sin respuesta válida: AlternativasInvalida: alternativas: [] should be non-empty

## Conjunto B · hallazgos que el motor produce (lo que se ve en Vercel)

Criterio (fijado antes de llamar al modelo): los hallazgos del motor en `tienda` (proyecto con
contexto de la demo), sin los de solo estilo ni código muerto; quedan 3, de reglas distintas.

### tienda/pedidos.py:25 · «regla propia except-silencioso» (pedidos.py:25, severidad media)

No se obtuvo respuesta: sin respuesta válida: AlternativasInvalida: alternativas: [] should be non-empty

### tienda/pedidos.py:8 · «regla propia eval-dato-externo» (pedidos.py:8, severidad crítica)

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 453, salida 468, total 921 · tiempo de la llamada: 2.3 s
- Alternativas devueltas: 1 · razón de una sola: «El modelo propuso 2; se quitó 1 que no se pudo leer o aplicar.»

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 1 | Se reemplaza el uso de la función eval por una conversión explícita a float. | Elimina la ejecución arbitraria de código permitiendo únicamente interpretar el valor como un número decimal seguro. | Conserva la capacidad de procesar valores numéricos simples ingresados como cadenas. | cumple los 3 criterios — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia eval-dato-externo en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |

Diff de `alt-1`:

```diff
--- a/pedidos.py
+++ b/pedidos.py
@@ -6,3 +6,3 @@
 def coupon_value(expression):
     """Calcula el valor de la fórmula enviada por el comprador."""
-    return eval(expression)
+    return float(expression)
```

### tienda/pedidos.py:13 · «regla propia sql-armado-execute» (pedidos.py:13, severidad crítica)

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 471, salida 483, total 954 · tiempo de la llamada: 1.8 s
- Alternativas devueltas: 2

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 1 | Se reemplaza la interpolación de cadenas f-string por el uso de parámetros posicionales con interrogación (?) en la consulta SQL. | Evita la inyección SQL al tratar la entrada del usuario como un parámetro y no como parte de la sentencia ejecutable. | Se mantiene la lógica de consulta por el campo buyer y la obtención de todos los registros mediante fetchall(). | cumple los 3 criterios — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia sql-armado-execute en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |
| `alt-2` | 1 | Se reemplaza la f-string por una consulta parametrizada utilizando un diccionario con nombre (:buyer). | Previene ataques de inyección SQL utilizando el mecanismo nativo de escape del controlador de base de datos para parámetros con nombre. | Conserva la funcionalidad de buscar los pedidos del comprador especificado y retornar el resultado en formato de lista con fetchall(). | no cumple: sin_hallazgos_nuevos — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia sql-armado-execute en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: no (aparecen hallazgos nuevos: ruff E501 en pedidos.py (0 → 1)) | no se pudo validar: entorno aislado apagado | no |

Diff de `alt-1`:

```diff
--- a/pedidos.py
+++ b/pedidos.py
@@ -11,3 +11,3 @@
 def find_orders(cursor, buyer):
     """Busca los pedidos asociados al nombre del comprador."""
-    return cursor.execute(f"SELECT id FROM orders WHERE buyer = '{buyer}'").fetchall()
+    return cursor.execute("SELECT id FROM orders WHERE buyer = ?", (buyer,)).fetchall()
```

Diff de `alt-2`:

```diff
--- a/pedidos.py
+++ b/pedidos.py
@@ -11,3 +11,3 @@
 def find_orders(cursor, buyer):
     """Busca los pedidos asociados al nombre del comprador."""
-    return cursor.execute(f"SELECT id FROM orders WHERE buyer = '{buyer}'").fetchall()
+    return cursor.execute("SELECT id FROM orders WHERE buyer = :buyer", {"buyer": buyer}).fetchall()
```

## Lo que falta: validar en la computadora de Sergio con Docker

Sin entorno aislado la validación responde «no se pudo validar» y, por ADR-0011, no hay
recomendada. Falta correr este mismo script con `--sandbox` en una computadora con Docker y la
imagen del entorno aislado, para ver «conserva» o «rompe» (en A, con las pruebas del corpus).
