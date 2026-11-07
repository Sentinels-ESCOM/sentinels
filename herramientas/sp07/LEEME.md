# herramientas/sp07

## `medir_alternativas.py` · SP7-A11.5

Pide alternativas de corrección (RF-35) para 3 casos del conjunto de validación SP7-A23
(`api/tests/corpus/validacion/`) con el mismo servicio que usa la ruta (`AlternativesService`), sin
Supabase ni HTTP, y escribe un `.md` con una tabla por hallazgo: alternativas, las tres revisiones
sin ejecutar, la validación, «recomendada», modelo, versión, tokens y tiempo.

Casos fijos: `f01_sql_fstring` (línea 6), `f02_concatenacion_bucle` (línea 9) y `f03_range_len`
(línea 7), uno por categoría del `LEEME.md` del corpus.

### Uso (desde la raíz del repo, Python 3.12 con `api/requirements.txt`)

```
py -3.12 herramientas/sp07/medir_alternativas.py --salida docs/insumos/sprint-07/martinez-alternativas-s7.md
```

- Lee `LLM_PROVEEDOR`, `LLM_MODELO` y `LLM_API_KEY` de `api/.env` (ignorado por git) o del entorno.
  Exige `LLM_PROVEEDOR=gemini` y una llave; si falta algo, sale con código 2 sin llamar al modelo.
- No imprime ni escribe la llave; los mensajes de error se recortan y se limpian.
- A lo más 6 llamadas al modelo y ningún reintento: si el proveedor falla, lo anota y se detiene.
- `SANDBOX_ENABLED` se fuerza a `false`; la validación sale «no se pudo validar: entorno aislado
  apagado». Con `--sandbox` lo deja como esté: solo en una computadora con Docker y la imagen del
  entorno aislado (las pruebas del corpus corren dentro del contenedor, nunca en este proceso).
- `--ensayo` usa el proveedor simulado y marca el `.md` como «ENSAYO CON EL SIMULADO — no es
  medición». Sirve para probar el script; no es evidencia.

### Lo que hay que saber al leer el resultado

El motor de Sentinels no detecta los hallazgos sembrados del corpus (no están en su lista cerrada
de reglas). Por eso la revisión «la regla ya no salta» responde «el motor no encuentra … no hay qué
resolver», y ninguna alternativa cumple las tres revisiones: aunque hubiera entorno aislado, no
habría «recomendada» (ADR-0011).
