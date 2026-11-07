# herramientas/sp07

## `medir_alternativas.py` · SP7-A11.5

Pide alternativas de corrección (RF-35) con el mismo servicio que usa la ruta (`AlternativesService`),
sin Supabase ni HTTP, y escribe un `.md` con una tabla por hallazgo: alternativas, las tres revisiones
sin ejecutar, la validación, «recomendada», modelo, versión, tokens y tiempo. Dos conjuntos, que se
reportan por separado:

- **A · SP7-A23** (`api/tests/corpus/validacion/`, lo que pide el LEEME): `f01_sql_fstring`
  (línea 6), `f02_concatenacion_bucle` (línea 9) y `f03_range_len` (línea 7), uno por categoría del
  `LEEME.md` del corpus.
- **B · lo que el motor produce** (`api/tests/corpus/evaluacion-v2/proyectos/tienda/`):
  `pedidos.py:25` `except-silencioso`, `pedidos.py:8` `eval-dato-externo` y `pedidos.py:13`
  `sql-armado-execute`. Antes de llamar al modelo, el script comprueba que el motor siga
  produciendo cada uno; si no, ese caso no gasta llamada.

### Uso (desde la raíz del repo, Python 3.12 con `api/requirements.txt`)

```
py -3.12 herramientas/sp07/medir_alternativas.py --salida docs/insumos/sprint-07/martinez-alternativas-s7.md
```

- Lee `LLM_PROVEEDOR`, `LLM_MODELO` y `LLM_API_KEY` de `api/.env` (ignorado por git) o del entorno.
  Exige `LLM_PROVEEDOR=gemini` y una llave; si falta algo, sale con código 2 sin llamar al modelo.
- No imprime ni escribe la llave; los mensajes de error se recortan y se limpian.
- A lo más 6 llamadas al modelo en total (3 + 3) y ningún reintento: si el proveedor falla, lo
  anota y se detiene.
- `SANDBOX_ENABLED` se fuerza a `false`; la validación sale «no se pudo validar: entorno aislado
  apagado». Con `--sandbox` lo deja como esté: solo en una computadora con Docker y la imagen del
  entorno aislado (las pruebas del corpus corren dentro del contenedor, nunca en este proceso).
- `--ensayo` usa el proveedor simulado y marca el `.md` como «ENSAYO CON EL SIMULADO — no es
  medición». Sirve para probar el script; no es evidencia.

### Lo que hay que saber al leer el resultado

En el conjunto A, el motor de Sentinels no detecta los hallazgos sembrados del corpus (no están en
su lista cerrada de reglas). Por eso la revisión «la regla ya no salta» responde «el motor no
encuentra … no hay qué resolver», y ninguna alternativa de A cumple las tres revisiones: aunque
hubiera entorno aislado, no habría «recomendada» (ADR-0011). En el conjunto B sí puede cumplirlas.
