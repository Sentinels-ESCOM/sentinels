# herramientas/sp08

## `medir_resumen.py` · SP8-A11.1 y A11.3

Corre el agente del resumen (`AgenteDiagnostico`, RF-34) con el modelo real sobre `tienda`,
`biblioteca`, `reservas` y `reportes` del conjunto v2 (`api/tests/corpus/evaluacion-v2/`), sin
Supabase ni HTTP, y cuenta cuántas razones nombran un identificador del contexto del proyecto.
Guarda también las herramientas pedidas, las rechazadas y las líneas WARNING de `app.ia.agente`
(caso sembrado P-A01 de `reportes`).

### Uso (desde la raíz del repo, Python 3.12 con `api/requirements.txt`)

```
python herramientas/sp08/medir_resumen.py --salida-json <ruta>.json --etiqueta despues --sha <SHA>
python herramientas/sp08/medir_resumen.py --salida-json <ruta>.json --etiqueta despues --proyectos reservas reportes --tope 20
python herramientas/sp08/medir_resumen.py --combinar a.json b.json ... --salida-md docs/insumos/sprint-08/martinez-resumen-s8.md
```

- Lee `LLM_PROVEEDOR`, `LLM_MODELO` y `LLM_API_KEY` del entorno o de `api/.env` (`--env` para otra
  ruta). Exige un proveedor real y una llave; si falta algo, sale con código 2 sin llamar al modelo.
- No imprime ni escribe la llave: toda la salida pasa por `limpiar`.
- Tope duro de llamadas (`--tope`, 60 por omisión) y ningún reintento. Un 503 o el tope detienen la
  corrida; los proyectos que faltan se repiten con `--proyectos`, y `--combinar` une las partes con
  la misma etiqueta.
- Para medir otra versión del código: `git worktree add ../sentinels-antes <SHA>`, copiar ahí el
  script (sin commitearlo), correrlo con `--env <ruta del api/.env>` y borrar el worktree al final.
- `--ensayo` usa el simulado; la salida sale marcada y no es medición.

### Pruebas (sin red)

```
api/.venv/Scripts/python.exe -m pytest herramientas/sp08 -q
```
