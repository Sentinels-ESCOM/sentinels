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

## `medir_recomendaciones.py` · SP8-A06.1

Corre el conjunto de validación SP7-A23 (`api/tests/corpus/validacion/`, 10 funciones con su `conserva` y
su `rompe` esperados) con el modelo real, llamando al **mismo servicio** de alternativas que la ruta
(`AlternativesService`), sin HTTP, sin Supabase y sin la cuota, con el verificador de las tres revisiones y
el validador tal cual. Guarda por función las alternativas (diff), sus tres revisiones, su validación, la
recomendada (ADR-0011) o «ninguna recomendable», modelo, versión, tokens y tiempo, y un resumen por eje.

```
python herramientas/sp08/medir_recomendaciones.py --salida-json <ruta>.json --salida-md <ruta>.md --tope 15 --sha <SHA>
python herramientas/sp08/medir_recomendaciones.py --salida-json parte2.json --funciones f05 f06 f07 --tope 5
python herramientas/sp08/medir_recomendaciones.py --combinar parte1.json parte2.json --salida-md docs/insumos/sprint-08/martinez-recomendaciones-s8.md
python herramientas/sp08/medir_recomendaciones.py --ensayo --salida-json <ruta fuera del repo>.json
```

- Mismas reglas que `medir_resumen.py`: llave del entorno o `api/.env`, código 2 sin llamar si falta;
  `limpiar` en toda la salida (formatos `AIza…`, `AQ.…` y `sk-ant-…`, más la llave del entorno); tope duro y
  ningún reintento; un 503 o el tope detienen la corrida y lo que falta se repite con `--funciones`.
- El hallazgo de cada función: el del motor si lo detecta (f02, f03, f04); si no, el que declara
  `esperado.json`, en la línea del primer `def` (entonces `regla_resuelta` no se puede confirmar).
- Con `SANDBOX_ENABLED` apagado la validación sale «no se pudo validar» y así se guarda; nunca cuenta como
  «conserva». A06.2 es la misma corrida con el entorno aislado encendido.

### Pruebas (sin red)

```
api/.venv/Scripts/python.exe -m pytest herramientas/sp08 -q
```

---

## `medir_pruebas.py` · SP8-A05.1 a A05.4

Mide el generador de pruebas unitarias (`GeneradorPruebasService`, RF-22) y el validador en el
entorno aislado (`ValidadorAlternativaService`, RF-23) sobre las 10 funciones del conjunto de
validación `SP7-A23` (`api/tests/corpus/validacion/`), corriendo dentro del contenedor Docker sin
red (`sentinels-pytest`), y compara contra las pruebas escritas a mano de Mariana (`test_original.py`).

### Uso (desde la raíz del repo, con Docker encendido)

```
api/.venv/Scripts/python.exe herramientas/sp08/medir_pruebas.py --proveedor claude --modelo claude-haiku-5-5 --salida-json <ruta>.json --salida-md docs/insumos/sprint-08/santiago-pruebas-s8.md
api/.venv/Scripts/python.exe herramientas/sp08/medir_pruebas.py --ensayo --salida-json <ruta>.json --salida-md <ruta>.md
```
