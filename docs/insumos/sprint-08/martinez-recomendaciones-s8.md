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
| `df1e54b` | `gemini` · `gemini-3.5-flash-lite` | apagado | 2026-11-11 16:40:30 -0600 → 2026-11-11 17:51:14 -0600 | 12 (15) | 3575 / 2404 |

Se corrió en partes: 2026-11-11 16:40:30 -0600 → 2026-11-11 16:40:42 -0600: 4 llamada(s); 2026-11-11 17:50:54 -0600 → 2026-11-11 17:51:14 -0600: 8 llamada(s).

### Por eje (A06.1, entorno aislado apagado)

| Eje | Funciones | Con respuesta | Alternativas | Cumplen las 3 revisiones | Conservan | Rompen | No se pudieron validar | Con recomendada |
|---|---|---|---|---|---|---|---|---|
| buenas prácticas | 5 | 4 | 4 | 1 | 0 | 0 | 4 | 0 |
| seguridad | 3 | 2 | 3 | 0 | 0 | 0 | 3 | 0 |
| optimización | 2 | 1 | 1 | 1 | 0 | 0 | 1 | 0 |
| **Total** | 10 | 7 | 8 | 2 | 0 | 0 | 8 | 0 |

De dónde sale cada número: «Alternativas» son las que devolvió el servicio (las repetidas o las que no aplican
se descartan antes); «Cumplen las 3 revisiones» = `veredicto.cumple` del verificador (sintaxis, la regla se
resuelve, sin hallazgos nuevos); «Conservan / Rompen / No se pudieron validar» = `validacion.estado` exacto
(«no se pudo validar» nunca cuenta como «conserva»); «Con recomendada» = funciones donde ADR-0011 eligió una.

### Por función

| Función | Eje | Hallazgo (origen) | Alternativas | Cumplen 3 revisiones | Validación | Recomendada | Tokens entrada / salida | Tiempo |
|---|---|---|---|---|---|---|---|---|
| `f01_sql_fstring` | seguridad | SQL construido con f-string (conjunto; el motor no lo detecta) | 2 | 0 de 2 | no se pudo validar (entorno aislado apagado), no se pudo validar (entorno aislado apagado) | ninguna recomendable | 513 / 573 | 5.6 s |
| `f02_concatenacion_bucle` | optimización | regla propia concatenacion-en-bucle (motor) | sin respuesta: respuesta fuera del contrato: 1 motivo(s) | — | — | — | — | 1.6 s |
| `f03_range_len` | buenas prácticas | regla propia range-len (motor) | 1 | 1 de 1 | no se pudo validar (entorno aislado apagado) | ninguna recomendable | 524 / 287 | 2.9 s |
| `f04_membresia_lista` | optimización | regla propia in-lista-en-bucle (motor) | 1 | 1 de 1 | no se pudo validar (entorno aislado apagado) | ninguna recomendable | 522 / 349 | 3.3 s |
| `f05_append_bucle` | buenas prácticas | append en bucle convertible a comprensión (conjunto; el motor no lo detecta) | 1 | 0 de 1 | no se pudo validar (entorno aislado apagado) | ninguna recomendable | 510 / 291 | 2.9 s |
| `f06_default_mutable` | buenas prácticas | argumento por defecto mutable (conjunto; el motor no lo detecta) | 1 | 0 de 1 | no se pudo validar (entorno aislado apagado) | ninguna recomendable | 493 / 303 | 2.7 s |
| `f07_except_amplio` | buenas prácticas | except Exception demasiado amplio (conjunto; el motor no lo detecta) | sin respuesta: respuesta fuera del contrato: 1 motivo(s) | — | — | — | — | 1.6 s |
| `f08_comparacion_boolean` | buenas prácticas | comparación explícita contra True (conjunto; el motor no lo detecta) | 1 | 0 de 1 | no se pudo validar (entorno aislado apagado) | ninguna recomendable | 519 / 324 | 3.0 s |
| `f09_token_hardcodeado` | seguridad | token hardcodeado (conjunto; el motor no lo detecta) | sin respuesta: respuesta fuera del contrato: 1 motivo(s) | — | — | — | — | 1.6 s |
| `f10_ruta_sin_validar` | seguridad | ruta controlada por usuario sin validación (conjunto; el motor no lo detecta) | 1 | 0 de 1 | no se pudo validar (entorno aislado apagado) | ninguna recomendable | 494 / 277 | 3.1 s |

## A06.2 · Con el entorno aislado encendido (16-nov)

Las 8 alternativas que respondió el modelo en A06.1 (`gemini-3.5-flash-lite`, las dos corridas del 11-nov) se
**revalidaron con Docker encendido sin volver a llamar al modelo**: `herramientas/sp08/revalidar_a06.py` toma los
JSON de A06.1, corre `validar_alternativa` (el mismo camino que la API) y recalcula la recomendada con ADR-0011.

- **Dónde:** contenedor Linux del coordinador (Linux 6.18 x86_64, Python 3.12.3), imagen `sentinels-pytest`
  (Python 3.12 + pytest 8.3.3), `--network none --cpus 0.5 --memory 256m --read-only`. 16-nov 20:18 → 20:18:53.
- **Contraste:** Mauricio Santiago corrió lo mismo con Docker en su computadora (Windows 11, Docker 28.4.0) el 15-nov
  (`santiago-pruebas-s8.md` §6.1 a). **Las dos tablas coinciden celda por celda.**
- Salida completa: `evidencias-martinez/revalidacion-a06.2-docker-2026-11-16.json`.

| Eje | Funciones | Con respuesta | Alternativas | Cumplen 3 revisiones | Conservan | Rompen | No validadas | Con recomendada |
|---|---|---|---|---|---|---|---|---|
| Buenas prácticas | 5 | 4 | 4 | 1 | 4 | 0 | 0 | 1 (`f03` alt-1) |
| Seguridad | 3 | 2 | 3 | 0 | 1 (`f01` alt-1) | 1 (`f01` alt-2) | 1 (`f10`, sin pruebas) | 0 |
| Optimización | 2 | 1 | 1 | 1 | 1 (`f04` alt-1) | 0 | 0 | 1 (`f04` alt-1) |
| **Total** | **10** | **7** | **8** | **2** | **6** | **1** | **1** | **2** |

Lectura: con el entorno aislado encendido, **6 de 8 alternativas conservan el comportamiento, 1 lo rompe (y por eso
no se recomienda) y 1 no se pudo validar** porque `f10` no tiene pruebas. Solo 2 funciones tienen recomendada porque
ADR-0011 exige además las tres revisiones, y en 5 funciones el motor no detecta el problema sembrado (brecha
motor/conjunto, PA-029.7).

## A06.3 · Arrastre de SP7-A11.5 y AC-S7-04 (16-nov)

La correcta y la saboteada de cada función del conjunto SP7-A23, validadas en la misma corrida:

| Función | Correcta | Saboteada (pruebas que rompe) |
|---|---|---|
| f01_sql_fstring | conserva | rompe 1 (`test_rol_autor_ordenado`) |
| f02_concatenacion_bucle | conserva | rompe 2 (`test_varias_etiquetas`, `test_omite_vacias`) |
| f03_range_len | conserva | rompe 2 (`test_dos_productos`, `test_un_producto`) |
| f04_membresia_lista | conserva | rompe 2 (`test_conserva_orden`, `test_conserva_repetidos`) |
| f05_append_bucle | conserva | rompe 1 (`test_omite_negativos`) |
| f06_default_mutable | conserva | rompe 1 (`test_devuelve_la_misma_lista`) |
| f07_except_amplio | conserva | rompe 1 (`test_texto_invalido`) |
| f08_comparacion_boolean | conserva | rompe 2 (`test_sin_autoria`, `test_sin_borrador`) |
| f09_token_hardcodeado | no se pudo validar (sin pruebas) | no se pudo validar (sin pruebas) |
| f10_ruta_sin_validar | no se pudo validar (sin pruebas) | no se pudo validar (sin pruebas) |

**AC-S7-04 pasa en las 8 funciones con pruebas:** la correcta conserva y la saboteada rompe, con los mismos nombres
que obtuvo Sergio Vera en su computadora (`vera-servidor-s8.md`). Las alternativas de `martinez-alternativas-s7.md`
(conjunto A: `f01` alt-1 y `f02` alt-1) salen «conserva 3/3» en la corrida de Mauricio (`santiago-pruebas-s8.md` §6.2).

## Lo que no se pudo medir y por qué (A06.4, parcial)

- En A06.1 (entorno apagado) ninguna alternativa se podía validar; con A06.2 ya está medido (arriba).
- `f02`, `f07` y `f09` no tienen alternativas: el modelo respondió fuera del contrato o con 503 en la corrida del
  11-nov y no se volvió a llamar (no se gastaron consultas extra).
- La validación corrió en un contenedor Linux y en la computadora de Mauricio, **no en un servidor del equipo**:
  SP8-A09.2 (servidor) no se hizo.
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

### `f04_membresia_lista` · alt-1

```diff
--- a/original.py
+++ b/original.py
@@ -4,7 +4,4 @@
 def filtrar_permitidos(candidatos, permitidos):
     """Conserva candidatos presentes en la lista permitida."""
-    resultado = []
-    for candidato in candidatos:
-        if candidato in permitidos:
-            resultado.append(candidato)
-    return resultado
+    permitidos_set = set(permitidos)
+    return [candidato for candidato in candidatos if candidato in permitidos_set]
```

### `f05_append_bucle` · alt-1

```diff
--- a/original.py
+++ b/original.py
@@ -4,7 +4,3 @@
 def cuadrados(enteros):
     """Calcula cuadrados de los números no negativos."""
-    resultado = []
-    for entero in enteros:
-        if entero >= 0:
-            resultado.append(entero * entero)
-    return resultado
+    return [entero * entero for entero in enteros if entero >= 0]
```

### `f06_default_mutable` · alt-1

```diff
--- a/original.py
+++ b/original.py
@@ -4,4 +4,6 @@
-def agregar_evento(evento, eventos=[]):
+def agregar_evento(evento, eventos=None):
+    if eventos is None:
+        eventos = []
     """Agrega un evento y devuelve el acumulado."""
     eventos.append(evento)
     return eventos
```

### `f08_comparacion_boolean` · alt-1

```diff
--- a/original.py
+++ b/original.py
@@ -4,5 +4,5 @@
 def puede_publicar(es_autor, tiene_borrador):
     """Indica si el autor puede publicar su borrador."""
-    if es_autor == True and tiene_borrador == True:
+    if es_autor and tiene_borrador:
         return "publicar"
     return "esperar"
```

### `f10_ruta_sin_validar` · alt-1

```diff
--- a/original.py
+++ b/original.py
@@ -4,3 +4,4 @@
 def ruta_de_adjunto(base, nombre):
     """Devuelve la ruta solicitada dentro de adjuntos."""
-    return base / "adjuntos" / nombre
+    nombre_seguro = pathlib.Path(nombre).name
+    return (base / "adjuntos" / nombre_seguro).resolve()
```

