# SP8-A06 · Recomendaciones del modelo, validadas en el entorno aislado

- Actividad: SP8-A06 · Responsable: Luis Fernando Martínez González
- Conjunto: `api/tests/corpus/validacion/` (SP7-A23, Mariana Flores López): 10 funciones, cada una con su
  corrección correcta (`conserva`) y su saboteada (`rompe`).
- Método (A06.1): `herramientas/sp08/medir_recomendaciones.py` llama al mismo servicio de alternativas que la
  ruta (`AlternativesService`), sin HTTP ni Supabase, con el verificador de las tres revisiones y el validador
  tal cual. La recomendada la decide ADR-0011 (tres revisiones **y** «conserva»; menos líneas).

## A06.1 · Corrida con el modelo real

| Código | Proveedor · modelo | Entorno aislado | Inicio → fin | Llamadas (tope) | Tokens entrada / salida |
|---|---|---|---|---|---|
| `df1e54b` | `gemini` · `gemini-3.5-flash-lite` | apagado | 2026-11-11 16:40:30 -0600 → 2026-11-11 16:40:42 -0600 | 4 (15) | 1037 / 860 |

### Por eje (A06.1, entorno aislado apagado)

| Eje | Funciones | Con respuesta | Alternativas | Cumplen las 3 revisiones | Conservan | Rompen | No se pudieron validar | Con recomendada |
|---|---|---|---|---|---|---|---|---|
| buenas prácticas | 5 | 1 | 1 | 1 | 0 | 0 | 1 | 0 |
| seguridad | 3 | 1 | 2 | 0 | 0 | 0 | 2 | 0 |
| optimización | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | 10 | 2 | 3 | 1 | 0 | 0 | 3 | 0 |

De dónde sale cada número: «Alternativas» son las que devolvió el servicio (las repetidas o las que no aplican
se descartan antes); «Cumplen las 3 revisiones» = `veredicto.cumple` del verificador (sintaxis, la regla se
resuelve, sin hallazgos nuevos); «Conservan / Rompen / No se pudieron validar» = `validacion.estado` exacto
(«no se pudo validar» nunca cuenta como «conserva»); «Con recomendada» = funciones donde ADR-0011 eligió una.

### Por función

| Función | Eje | Hallazgo (origen) | Alternativas | Cumplen 3 revisiones | Validación | Recomendada | Tokens entrada / salida | Tiempo |
|---|---|---|---|---|---|---|---|---|
| `f01_sql_fstring` | seguridad | SQL construido con f-string (conjunto; el motor no lo detecta) | 2 | 0 de 2 | no se pudo validar (entorno aislado apagado), no se pudo validar (entorno aislado apagado) | ninguna recomendable | 513 / 573 | 5.6 s |
| `f02_concatenacion_bucle` | optimización | regla propia concatenacion-en-bucle (motor) | sin respuesta: respuesta fuera del contrato: 1 motivo(s) | — | — | — | — | 1.7 s |
| `f03_range_len` | buenas prácticas | regla propia range-len (motor) | 1 | 1 de 1 | no se pudo validar (entorno aislado apagado) | ninguna recomendable | 524 / 287 | 2.9 s |
| `f04_membresia_lista` | optimización | regla propia in-lista-en-bucle (motor) | sin respuesta: ProviderUnavailableError: Gemini rechazó la solicitud (HTTP 503). | — | — | — | — | 1.2 s |
| `f05_append_bucle` | buenas prácticas | append en bucle convertible a comprensión (conjunto; el motor no lo detecta) | sin respuesta: no se corrió: la corrida se detuvo antes (ProviderUnavailableError) | — | — | — | — | — s |
| `f06_default_mutable` | buenas prácticas | argumento por defecto mutable (conjunto; el motor no lo detecta) | sin respuesta: no se corrió: la corrida se detuvo antes (ProviderUnavailableError) | — | — | — | — | — s |
| `f07_except_amplio` | buenas prácticas | except Exception demasiado amplio (conjunto; el motor no lo detecta) | sin respuesta: no se corrió: la corrida se detuvo antes (ProviderUnavailableError) | — | — | — | — | — s |
| `f08_comparacion_boolean` | buenas prácticas | comparación explícita contra True (conjunto; el motor no lo detecta) | sin respuesta: no se corrió: la corrida se detuvo antes (ProviderUnavailableError) | — | — | — | — | — s |
| `f09_token_hardcodeado` | seguridad | token hardcodeado (conjunto; el motor no lo detecta) | sin respuesta: no se corrió: la corrida se detuvo antes (ProviderUnavailableError) | — | — | — | — | — s |
| `f10_ruta_sin_validar` | seguridad | ruta controlada por usuario sin validación (conjunto; el motor no lo detecta) | sin respuesta: no se corrió: la corrida se detuvo antes (ProviderUnavailableError) | — | — | — | — | — s |

## A06.2 · Corrida con el entorno aislado encendido

**[PENDIENTE A06.2]** Se llena al correr el mismo comando con `SANDBOX_ENABLED=true` (Docker en la computadora
de Sergio o el servidor de SP8-A09): la misma tabla por eje, con «conservan / rompen» medidos.

## A06.3 · Arrastre de SP7-A11.5

**[PENDIENTE A06.3]** Las alternativas de `martinez-alternativas-s7.md` validadas con Docker, y la corrección
saboteada de Mariana debe salir «rompe» (AC-S7-04).

## Lo que no se pudo medir y por qué (A06.4, parcial)

- Con el entorno aislado apagado ninguna alternativa se puede validar; por eso ninguna puede ser «recomendada»
  (ADR-0011 exige «conserva»). No es un 0 % de calidad: es «no medido» hasta A06.2.
- En las funciones donde el motor no detecta el problema sembrado, la revisión «la regla se resuelve» no se puede
  confirmar («no hay qué resolver»): es la brecha motor/conjunto (PA-029.7), no un defecto de la alternativa.

## Anexo · diffs propuestos

### `f01_sql_fstring` · alt-1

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

### `f01_sql_fstring` · alt-2

```diff
--- a/original.py
+++ b/original.py
@@ -4,5 +4,5 @@
 def buscar_por_rol(cursor, rol):
     """Devuelve usuarios activos del rol solicitado."""
-    consulta = f"SELECT nombre FROM usuarios WHERE rol = '{rol}' ORDER BY nombre"
-    cursor.execute(consulta)
+    consulta = "SELECT nombre FROM usuarios WHERE rol = %(rol)s ORDER BY nombre"
+    cursor.execute(consulta, {"rol": rol})
     return cursor.fetchall()
```

### `f03_range_len` · alt-1

```diff
--- a/original.py
+++ b/original.py
@@ -4,6 +4,6 @@
 def con_indices(productos):
     """Etiqueta cada producto con su posición visible."""
     salida = []
-    for indice in range(len(productos)):
-        salida.append(f"{indice + 1}: {productos[indice]}")
+    for indice, producto in enumerate(productos, start=1):
+        salida.append(f"{indice}: {producto}")
     return salida
```

