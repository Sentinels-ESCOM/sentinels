# SP7-A11.5 · Alternativas de corrección con el modelo real (RF-35)

> **Nota sobre el conjunto A.** El motor de Sentinels no detecta los problemas sembrados del conjunto SP7-A23: no están en su lista cerrada de reglas (ruff N/D/E501/F y las reglas propias). La revisión «la regla ya no salta» compara lo que el motor encuentra antes y después del cambio; como antes no encuentra nada, responde «no hay qué resolver» y ninguna alternativa de A cumple las tres revisiones. Por eso, aun con entorno aislado, en A no puede haber «recomendada» (ADR-0011). El conjunto B usa hallazgos que el motor sí produce, que son los que un usuario ve en Vercel.

- Actividad: SP7-A11.5 · Demo de IA del sprint
- Responsable: Luis Fernando Martínez González
- Fecha: 2026-11-08 21:46
- Proveedor: `gemini` · llamadas al modelo: 6 (tope 6 en total, sin reintentos)
- Entorno aislado: apagado (SANDBOX_ENABLED=false)
- Comando: `py -3.12 herramientas/sp07/medir_alternativas.py --salida docs/insumos/sprint-07/martinez-alternativas-s7.md`
- **Casos con respuesta válida: 5 de 6** (6 llamadas, ninguna falla del proveedor), con **9 alternativas** en total:
  - **Respondieron:** A · `f01_sql_fstring` (1), A · `f02_concatenacion_bucle` (1), B · `tienda/pedidos.py:25` (3), B · `tienda/pedidos.py:8` (2) y B · `tienda/pedidos.py:13` (2).
  - **Sin respuesta válida:** A · `f03_range_len`: la lista quedó vacía y el contrato la rechazó (`AlternativasInvalida: alternativas: [] should be non-empty`). El servicio ahora registra en el log el motivo de cada descarte, pero esta corrida no lo capturó: el script no configura el registro.
  - **Validación:** «no se pudo validar: entorno aislado apagado» en las 9, y ninguna recomendada.
- **Historial de intentos:**
  - **2026-11-08 01:04 (S029-P3b):** HTTP 503 de Gemini en la primera llamada; sin medición.
  - **01:08 (S029-P3b.1):** 2 llamadas; f01 respondió y f02 quedó sin alternativas válidas; la corrida se detuvo porque el script paraba ante cualquier error.
  - **16:45 (S030-P2):** 6 llamadas, 3 de 6 con respuesta (f01, `pedidos.py:8` y `pedidos.py:13`). Script corregido para seguir ante respuestas fuera de contrato, con la llave nueva (la anterior estuvo expuesta y se rotó).
  - **21:46 (S030-P8):** esta corrida, 6 llamadas y 5 de 6 con respuesta. Va con el arreglo que **recuenta las cabeceras `@@`** de los diffs del modelo: S030-P7 midió que Gemini cuenta mal sus líneas y el verificador descartaba todo; por eso f02 y `pedidos.py:25` daban lista vacía (el 503 de Vercel).
- Servicio: `AlternativesService` (el de la ruta), sin Supabase ni HTTP. Al modelo viaja solo
  la función afectada, enmascarada. Las revisiones son estáticas; «recomendada» la calcula el
  código (ADR-0011), nunca el modelo.

## Conjunto A · SP7-A23 (lo pide el LEEME; el motor no tiene estas reglas, ver nota)

Criterio (fijado antes de llamar al modelo): una carpeta por categoría del LEEME del corpus y,
en cada categoría, la de número más bajo con pruebas.

### f01_sql_fstring · seguridad · «SQL construido con f-string» (original.py:6, severidad media)

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 476, salida 286, total 762 · tiempo de la llamada: 1.7 s
- Alternativas devueltas: 1 · razón de una sola: «El uso de consultas parametrizadas es el estándar único y universal para prevenir inyecciones SQL en Python mediante la interfaz DB-API.»

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 2 | Se reemplaza el uso de f-string en la consulta SQL por un marcador de posición de parámetros (?) y se pasa el valor como una tupla separada en cursor.execute. | Evita la inyección SQL ya que los parámetros se tratan estrictamente como datos y no como parte de la sentencia ejecutable. | Mantiene exactamente la misma lógica de consulta, el ordenamiento por nombre y el filtrado por el rol solicitado. | no cumple: regla_resuelta — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: no (el motor no encuentra SQL construido con f-string en original.py en el original; no hay qué resolver); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |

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

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 480, salida 221, total 701 · tiempo de la llamada: 1.5 s
- Alternativas devueltas: 1 · razón de una sola: «El modelo propuso una sola alternativa y no dio su razón.»

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 5 | Se reemplaza la variable acumuladora y el bucle for por una comprensión de lista combinada con str.join. | Elimina la concatenación repetida de cadenas dentro de un bucle, la cual tiene complejidad cuadrática y es ineficiente en memoria. | Se conserva la lógica de filtrar etiquetas vacías y unirlas con comas, retornando la cadena resultante correctamente. | no cumple: regla_resuelta — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: no (el motor no encuentra concatenación de cadenas en bucle en original.py en el original; no hay qué resolver); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |

Diff de `alt-1`:

```diff
--- a/original.py
+++ b/original.py
@@ -4,7 +4,3 @@
 def unir_etiquetas(etiquetas):
     """Une etiquetas no vacías con coma."""
-    resultado = ""
-    for etiqueta in etiquetas:
-        if etiqueta:
-            resultado += etiqueta + ","
-    return resultado.rstrip(",")
+    return ",".join([etiqueta for etiqueta in etiquetas if etiqueta])
```

Parecido con `correcta.diff` del corpus: es la misma corrección (el bucle se cambia por un `",".join(...)` que filtra las vacías, conservando el docstring); cambia solo que el modelo usa una lista (`[... for ...]`) y el corpus un generador. No decide nada.

### f03_range_len · buenas prácticas · «range(len(...)) para recorrer» (original.py:7, severidad media)

No se obtuvo respuesta: sin respuesta válida: AlternativasInvalida: alternativas: [] should be non-empty

## Conjunto B · hallazgos que el motor produce (lo que se ve en Vercel)

Criterio (fijado antes de llamar al modelo): los hallazgos del motor en `tienda` (proyecto con
contexto de la demo), sin los de solo estilo ni código muerto; quedan 3, de reglas distintas.

### tienda/pedidos.py:25 · «regla propia except-silencioso» (pedidos.py:25, severidad media)

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 474, salida 728, total 1202 · tiempo de la llamada: 2.3 s
- Alternativas devueltas: 3

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 2 | Captura la excepci3n gen3rica como 'e' y lanza una excepci3n de tipo RuntimeError encapsulando el error original mediante 'from e'. | Elimina el bloque except silencioso propagando el error para que los fallos en la pasarela de pagos no pasen desapercibidos. | Conserva la intenci3n de invocar 'gateway.confirm(order_id)' y el contexto de la operaci3n para el pedido. | cumple los 3 criterios — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia except-silencioso en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |
| `alt-2` | 2 | Reemplaza el 'pass' dentro del bloque except por la sentencia 'raise'. | Evita silenciar las excepciones asegurando que cualquier error lanzado por la pasarela de pagos se propague correctamente al llamador. | Conserva exactamente el tipo y mensaje original de la excepci3n generada por gateway.confirm sin alterar su traza. | cumple los 3 criterios — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia except-silencioso en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |
| `alt-3` | 3 | Agrega un registro por consola de la excepci3n capturada antes de relanzarla con 'raise'. | Resuelve el problema de visibilidad del except silencioso permitiendo registrar el error y a la vez propagarlo. | Conserva el flujo de error original al relanzar la excepci3n hacia el nivel superior. | cumple los 3 criterios — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia except-silencioso en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |

Diff de `alt-1`:

```diff
--- a/pedidos.py
+++ b/pedidos.py
@@ -21,6 +21,6 @@
 def record_payment(gateway, order_id):
     """Confirma el pago de un pedido mediante el adaptador de pagos."""
     try:
         gateway.confirm(order_id)
-    except Exception:
-        pass
+    except Exception as e:
+        raise RuntimeError(f"Error al confirmar el pago para el pedido {order_id}") from e
```

Diff de `alt-2`:

```diff
--- a/pedidos.py
+++ b/pedidos.py
@@ -21,6 +21,6 @@
 def record_payment(gateway, order_id):
     """Confirma el pago de un pedido mediante el adaptador de pagos."""
     try:
         gateway.confirm(order_id)
-    except Exception:
-        pass
+    except Exception:
+        raise
```

Diff de `alt-3`:

```diff
--- a/pedidos.py
+++ b/pedidos.py
@@ -21,6 +21,7 @@
 def record_payment(gateway, order_id):
     """Confirma el pago de un pedido mediante el adaptador de pagos."""
     try:
         gateway.confirm(order_id)
-    except Exception:
-        pass
+    except Exception as e:
+        print(f"Error en pago {order_id}: {e}")
+        raise
```

### tienda/pedidos.py:8 · «regla propia eval-dato-externo» (pedidos.py:8, severidad crítica)

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 453, salida 394, total 847 · tiempo de la llamada: 1.7 s
- Alternativas devueltas: 2

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 1 | Se reemplaza la función eval por float para interpretar la expresión directamente como un número. | Evita la ejecución arbitraria de código al no utilizar eval, limitando la entrada a conversiones numéricas simples. | Conserva la capacidad de procesar valores numéricos directos enviados como cadena. | cumple los 3 criterios — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia eval-dato-externo en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |
| `alt-2` | 2 | Se utiliza ast.literal_eval en lugar de eval global para evaluar de forma segura literales de Python. | Impide la ejecución de código malicioso ya que ast.literal_eval solo procesa estructuras de datos literales básicas. | Conserva la evaluación segura de expresiones literales numéricas o básicas. | cumple los 3 criterios — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia eval-dato-externo en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |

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

Diff de `alt-2`:

```diff
--- a/pedidos.py
+++ b/pedidos.py
@@ -6,3 +6,4 @@
 def coupon_value(expression):
     """Calcula el valor de la fórmula enviada por el comprador."""
-    return eval(expression)
+    import ast
+    return float(ast.literal_eval(expression))
```

### tienda/pedidos.py:13 · «regla propia sql-armado-execute» (pedidos.py:13, severidad crítica)

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 471, salida 580, total 1051 · tiempo de la llamada: 2.3 s
- Alternativas devueltas: 2

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 1 | Se reemplaza la interpolaci$n de cadenas por una consulta parametrizada utilizando un marcador de posici$n (?) y una tupla de valores. | Evita la inyecci$n SQL al separar la estructura de la consulta de los datos proporcionados por el usuario. | Conserva la misma consulta SQL, el paso del cursor y la obtenci$n de todos los resultados mediante fetchall(). | cumple los 3 criterios — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia sql-armado-execute en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |
| `alt-2` | 1 | Se utiliza un marcador de posici$n con nombre en lugar de interpolar directamente la variable en el string. | Protege contra la inyecci$n SQL permitiendo que el motor de base de datos trate el valor como un par$metro seguro. | Conserva la b$squeda de pedidos por comprador y el retorno de la lista de registros con fetchall(). | no cumple: sin_hallazgos_nuevos — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: sí (regla propia sql-armado-execute en pedidos.py: 1 antes, 0 después); sin_hallazgos_nuevos: no (aparecen hallazgos nuevos: ruff E501 en pedidos.py (0 → 1)) | no se pudo validar: entorno aislado apagado | no |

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
+    return cursor.execute("SELECT id FROM orders WHERE buyer = %(buyer)s", {"buyer": buyer}).fetchall()
```

## Lo que falta: validar en la computadora de Sergio con Docker

Sin entorno aislado la validación responde «no se pudo validar» y, por ADR-0011, no hay
recomendada. Falta correr este mismo script con `--sandbox` en una computadora con Docker y la
imagen del entorno aislado, para ver «conserva» o «rompe» (en A, con las pruebas del corpus).
