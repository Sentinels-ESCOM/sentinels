# SP1-A05 — Comparativa de herramientas de análisis estático para Python

Responsable: Sergio Alejandro Vera Martínez (Núcleo)
Sprint 1 — Sentinels

## Resumen

| Herramienta | Qué detecta | Cómo se llama desde Python | ¿Da JSON? |
|---|---|---|---|
| **ruff** | Estilo (PEP 8), imports/variables sin usar, muchas reglas de pyflakes/pycodestyle/flake8-bugbear reimplementadas en Rust; con plugins también detecta parte de seguridad y complejidad. Es el más rápido del grupo. | No tiene API pública estable de Python; se invoca como subproceso: `subprocess.run(["ruff", "check", "--output-format=json", ruta], capture_output=True)`. Existe el paquete `ruff` en PyPI, pero es un wrapper del binario, no una librería importable con funciones de análisis. | Sí, nativo: `--output-format=json` (antes `--format=json`). |
| **pylint** | Estilo, errores probables, "refactor" (código mejorable), convenciones, y puede señalar falta de docstrings (`missing-docstring`, ahora `missing-function-docstring` / `missing-class-docstring`). Es el más exhaustivo pero también el más ruidoso (más falsos positivos que ruff/flake8). | Tiene API real: `from pylint.lint import Run` o usando `pylint.lint.pylinter`. También se puede invocar como subproceso: `pylint --output-format=json archivo.py`. | Sí, nativo: `--output-format=json`. |
| **flake8** | Estilo PEP 8 (vía pycodestyle) + errores lógicos simples (vía pyflakes): variables no usadas, nombres no definidos, imports duplicados. No detecta seguridad ni complejidad por sí solo. | API "legacy": `from flake8.api import legacy as flake8_legacy; style_guide = flake8_legacy.get_style_guide(); report = style_guide.check_files([ruta])`. También por subproceso. | No de forma nativa — el formato por defecto es texto. Se necesita el plugin `flake8-json` para `--format=json`. |
| **bandit** | Seguridad básica: `eval`/`exec` sobre datos externos, `subprocess` con `shell=True`, contraseñas y tokens escritos en el código, uso de `pickle`, `yaml.load` sin `Loader` seguro, `md5`/`sha1` para contraseñas, etc. Justo lo que necesitamos para RF-13 a RF-16. | API real: `from bandit.core import manager as b_manager` (más código de por medio), o más simple por subproceso: `bandit -r ruta -f json`. | Sí, nativo: `-f json`. |
| **semgrep** | Igual que bandit pero basado en reglas declarativas propias (patrones tipo "buscar este código"), más flexible para casos que no cubren las reglas fijas de bandit (por ejemplo, SQL armado con f-string, que bandit no cubre bien de fábrica). Permite escribir reglas propias en YAML para el corpus del equipo. | Tiene bindings de Python, pero lo más estable sigue siendo por subproceso: `semgrep --config=auto --json ruta` (o con un `.yml` de reglas propias en vez de `auto`). | Sí, nativo: `--json`. |
| **radon** | Complejidad ciclomática (RF-10), métricas "raw" (líneas de código, comentarios, blancos) e índice de mantenibilidad. No detecta seguridad ni estilo. | API real y cómoda: `from radon.complexity import cc_visit; from radon.raw import analyze`. | Sí: por subproceso con `radon cc -j ruta` / `radon raw -j ruta`; la API de Python devuelve objetos que hay que serializar a mano. |
| **vulture** | Código muerto: funciones, clases y variables que nunca se usan/llaman dentro del proyecto (RF-11, parte "código muerto"). No detecta duplicados (eso lo cubriría otra herramienta, p. ej. buscando bloques idénticos por hash). Es propenso a falsos positivos con código dinámico (decoradores, `getattr`), por lo que conviene revisar antes de reportar. | API real: `from vulture import Vulture; v = Vulture(); v.scavenge([ruta]); v.get_unused_code()`. | No tiene salida JSON nativa — solo texto plano (o whitelist de falsos positivos). Hay que parsear los objetos que devuelve `get_unused_code()` en Python y armar el JSON nosotros mismos. |

## Notas para el motor (RF-24)

- Todo lo anterior son [estático]: cada hallazgo debe traer, además de archivo/línea/regla, el nombre de la herramienta que lo originó, tal como pide RF-24.
- Cobertura por eje de Sentinels:
  - **Buenas prácticas (RF-07 a RF-12):** ruff + pylint cubren nombres/estilo/docstrings; radon cubre complejidad; vulture cubre código muerto.
  - **Seguridad básica (RF-13 a RF-17):** bandit cubre la mayoría; semgrep tapa huecos específicos (SQL con f-string, reglas propias del corpus).
  - **Optimización (RF-18 a RF-20):** ninguna de estas herramientas propone diffs de optimización ni mide tiempos — eso lo genera el modelo de lenguaje (capa de IA), no el análisis estático.
- Como todas (menos vulture y flake8 sin plugin) dan JSON nativo, conviene normalizar todo a un único formato interno de "hallazgo" desde el Sprint 4, en vez de parsear texto.
- Falta validar versiones exactas y flags contra la documentación oficial de cada herramienta antes de fijarlas en el ADR del stack (SP1-A03), porque los nombres de flags cambian entre versiones (p. ej. `--format` → `--output-format` en ruf recientes).
