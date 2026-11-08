# SP7-A11.5 · Alternativas de corrección con el modelo real (RF-35)

> **Nota sobre el conjunto A.** El motor de Sentinels no detecta los problemas sembrados del conjunto SP7-A23: no están en su lista cerrada de reglas (ruff N/D/E501/F y las reglas propias). La revisión «la regla ya no salta» compara lo que el motor encuentra antes y después del cambio; como antes no encuentra nada, responde «no hay qué resolver» y ninguna alternativa de A cumple las tres revisiones. Por eso, aun con entorno aislado, en A no puede haber «recomendada» (ADR-0011). El conjunto B usa hallazgos que el motor sí produce, que son los que un usuario ve en Vercel.

- Actividad: SP7-A11.5 · Demo de IA del sprint
- Responsable: Luis Fernando Martínez González
- Fecha: 2026-11-08 01:08
- Proveedor: `gemini` · llamadas al modelo: 2 (tope 6 en total, sin reintentos)
- Entorno aislado: apagado (SANDBOX_ENABLED=false)
- Comando: `py -3.12 herramientas/sp07/medir_alternativas.py --salida docs/insumos/sprint-07/martinez-alternativas-s7.md`
- **Medición parcial: 1 de 6 casos con respuesta.**
  - **f01:** respondió (abajo).
  - **f02:** el modelo respondió, pero la lista de alternativas quedó vacía y el contrato la rechazó (`AlternativasInvalida: alternativas: [] should be non-empty`). La corrida no distingue si el modelo no mandó ninguna alternativa utilizable o si el código descartó las que mandó porque su diff no aplicaba. Es lo mismo que en la web aparece como «respuesta inválida» (503).
  - **f03 y el conjunto B:** no se llamaron. El script se detiene ante cualquier error, no solo ante 429/5xx, y solo había una corrida permitida (S029-P3b.1). Quedan pendientes.
  - **Intento anterior:** el de las 01:04 (S029-P3b) recibió un HTTP 503 de Gemini en la primera llamada.
- Servicio: `AlternativesService` (el de la ruta), sin Supabase ni HTTP. Al modelo viaja solo
  la función afectada, enmascarada. Las revisiones son estáticas; «recomendada» la calcula el
  código (ADR-0011), nunca el modelo.

## Conjunto A · SP7-A23 (lo pide el LEEME; el motor no tiene estas reglas, ver nota)

Criterio (fijado antes de llamar al modelo): una carpeta por categoría del LEEME del corpus y,
en cada categoría, la de número más bajo con pruebas.

### f01_sql_fstring · seguridad · «SQL construido con f-string» (original.py:6, severidad media)

- Modelo: `gemini-3.5-flash-lite` · versión: `gemini-3.5-flash-lite` · tokens: entrada 476, salida 321, total 797 · tiempo de la llamada: 1.9 s
- Alternativas devueltas: 1 · razón de una sola: «La consulta parametrizada con tuplas es el estándar universal y la única forma segura y nativa en conectores de bases de datos de Python para evitar la inyección SQL sin alterar la semántica de la consulta.»

| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |
|---|---|---|---|---|---|---|---|
| `alt-1` | 2 | Se reemplaza la interpolación directa mediante f-string por una consulta parametrizada utilizando el marcador '?' y pasando una tupla con los parámetros a 'cursor.execute'. | Evita la inyección SQL al separar el código SQL de los datos, asegurando que el motor de la base de datos trate la variable 'rol' estrictamente como un valor literal y no como código ejecutable. | Se conserva la lógica de negocio completa: la selección del nombre de la tabla usuarios filtrando por el rol proporcionado y ordenando alfabéticamente por nombre. | no cumple: regla_resuelta — sintaxis: sí (el archivo corregido se lee sin errores de sintaxis); regla_resuelta: no (el motor no encuentra SQL construido con f-string en original.py en el original; no hay qué resolver); sin_hallazgos_nuevos: sí (no aparece ningún hallazgo nuevo) | no se pudo validar: entorno aislado apagado | no |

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

No se obtuvo respuesta: AlternativasInvalida: alternativas: [] should be non-empty

### f03_range_len · buenas prácticas · «range(len(...)) para recorrer» (original.py:7, severidad media)

No se obtuvo respuesta: no se corrió: la corrida se detuvo tras un error anterior

## Conjunto B · hallazgos que el motor produce (lo que se ve en Vercel)

Criterio (fijado antes de llamar al modelo): los hallazgos del motor en `tienda` (proyecto con
contexto de la demo), sin los de solo estilo ni código muerto; quedan 3, de reglas distintas.

### tienda/pedidos.py:25 · «regla propia except-silencioso» (pedidos.py:25, severidad media)

No se obtuvo respuesta: no se corrió: la corrida se detuvo tras un error anterior

### tienda/pedidos.py:8 · «regla propia eval-dato-externo» (pedidos.py:8, severidad crítica)

No se obtuvo respuesta: no se corrió: la corrida se detuvo tras un error anterior

### tienda/pedidos.py:13 · «regla propia sql-armado-execute» (pedidos.py:13, severidad crítica)

No se obtuvo respuesta: no se corrió: la corrida se detuvo tras un error anterior

## Lo que falta: validar en la computadora de Sergio con Docker

Sin entorno aislado la validación responde «no se pudo validar» y, por ADR-0011, no hay
recomendada. Falta correr este mismo script con `--sandbox` en una computadora con Docker y la
imagen del entorno aislado, para ver «conserva» o «rompe» (en A, con las pruebas del corpus).
