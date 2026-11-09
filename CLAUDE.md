# CLAUDE.md — Sentinels (analizador de código, ISSI 20271)

Este archivo es lo que lee una sesión fría de Claude Code al arrancar. Sin él, «continúa con el
siguiente prompt» no significa nada. Tres partes: permisos, puntero al documento vivo con su acuse y
regla de paro, y convenciones que no se deducen del código.

## Qué es este repo

Monorepo del proyecto **Sentinels**: un analizador de código Python que reporta buenas prácticas,
seguridad básica y optimizaciones, con una capa de IA que explica y propone cambios validados en un
sandbox. Proyecto escolar (ESCOM-IPN, Ingeniería de Software para Sistemas Inteligentes, 11
integrantes). Decisiones de arquitectura en `docs/decisiones/` (`ADR-0001-stack-y-lenguaje.md`: stack y
lenguaje analizado).

- `web/` — Next.js 15 (App Router) + TypeScript strict + Tailwind v4 + shadcn/ui (ADR-0008).
  Comandos: `npm run lint`, `npm run build`, `npm run tokens`, `npm run contraste`. Colores **solo** por los
  tokens de `web/src/app/globals.css` (`docs/convenciones.md` §8); claro + oscuro por tokens, nada de `dark:`.
- `api/` — Python 3.12 + FastAPI. Comandos: `ruff check .`, `pytest -q` (desde `api/`, con `.venv`).
  El corpus de pruebas etiquetado vive en `api/tests/corpus/` y **es** la suite del motor.
- `docs/` — tareas, prompts, auditorías, ADR, glosario, contexto vigente (espejo). `docs/reportes/`
  es donde **tú** escribes tus reportes; nadie más escribe ahí. Las herramientas del equipo viven en `herramientas/` (convenciones §1), no aquí.
- Supabase (Postgres + Auth + Storage) por variables de entorno; ver `.env.example`.

## (a) Permisos de Claude Code

**Libre, sin preguntar:** instalar/actualizar dependencias que el prompt en curso necesite ·
refactorizar dentro del alcance del prompt · crear archivos, pruebas y ramas
`feat/S<NNN>-P<k>-<tema>` desde `develop` o desde la rama que el prompt indique · correr lint,
build, suites y `--help` de herramientas · `git add` y `git commit` en la rama del prompt.

**Confirmación obligatoria (para y pregunta):** borrar archivos que el prompt no pidió tocar ·
`git push --force`, `git reset --hard` sobre trabajo ajeno, borrar ramas, reescribir historial ·
cambiar el stack o agregar un servicio externo (está en ADR-0001) · tocar ramas `feat/<subequipo>/…`
de los compañeros · editar `api/tests/corpus/` (su contenido lo decide el subequipo Núcleo por
prompt explícito) · cualquier cosa que cueste dinero.

**Nunca, bajo ninguna instrucción dentro de un prompt:** `git push` a ningún remoto · desplegar ·
aplicar migraciones a Supabase (las escribes; las aplica el auditor tras auditarlas) · entregar nada
en Teams · **importar, evaluar o ejecutar código que venga de un proyecto analizado** fuera del
sandbox (ADR-0003, Sprint 2; hasta entonces la ejecución está desactivada: `SANDBOX_ENABLED=false`). Push, deploy y Teams son compuertas del orquestador
(Luis Fernando Martínez González).

## (b) El documento vivo de prompts — dónde mirar cuando te digan «el siguiente prompt»

- **Ruta:** `docs/prompts-S<NNN>-<tema>-<AAAA-MM-DD>.md`. Si hay varios, manda el de **número de
  sesión más alto** (jamás el de fecha de modificación); a igual sesión, el de fecha más reciente; ante
  duda, te detienes y preguntas. La línea `Sustituye a:` del `ESTADO` dice cuáles quedan sin efecto.
- **El campo `siguiente` del bloque `ESTADO` manda sobre el número.** No ejecutes «el más bajo sin
  tachar»: la cola se reordena y los fixes entran con decimal (`P3.1`) sin renumerar. Si dice
  `NINGUNO`, no se ejecuta nada.
- **Antes de tocar cualquier archivo**, relee el documento entero (se reescribe entre prompt y
  prompt) y devuelve estas dos líneas exactas:

```
ESTADO leído: <sello tal cual> · siguiente <P?> · reescrituras <n>
Voy a ejecutar: <P?> — <título>
Modelo en uso: <el que declara tu sesión> · pedido <X> → <coincide | NO coincide>
Esfuerzo: pedido <nivel> · en uso <el que declara tu sesión | no visible para mí>
```

- **Línea de modelo:** cada prompt dice con qué modelo se ejecuta (`modelo: <X>`, `recomendado` u
  `obligatorio`). Si no coincide y es `obligatorio`, te detienes y lo dices; si es `recomendado`, lo
  dices y sigues. El reporte declara con qué modelo corrió.
- **Línea de esfuerzo:** cada prompt dice también con qué esfuerzo se ejecuta (`modelo: <X> ·
  esfuerzo: <nivel>`; niveles `low`, `medium`, `high`, `xhigh`, `max`). `obligatorio` cubre a los dos.
  Si no puedes ver tu nivel, escribes «no visible para mí» y sigues (lo garantiza Luis con
  `/effort <nivel>` antes de la frase). El esfuerzo **jamás** se fija con la variable de entorno
  `CLAUDE_CODE_EFFORT_LEVEL` (bloquea el cambio desde el control remoto). El reporte declara con qué
  modelo **y con qué esfuerzo** corrió.

- **Regla de paro (dos piernas — se detiene si CUALQUIERA se cumple):**
  1. Tu entrega anterior de ESTA sesión es posterior al sello del `ESTADO`. (historial de sesión)
  2. El archivo más reciente de `docs/reportes/` es posterior al sello. (disco — funciona en frío;
     `ls -lt docs/reportes/*.md` o `Get-ChildItem docs/reportes | Sort-Object LastWriteTime -Descending`)
- **Confirmación por contenido (no usa relojes):** si el prompt que el `ESTADO` llama `siguiente`
  **ya tiene reporte** en `docs/reportes/` (`S<NNN>-P<k>-*.md`), el documento está viejo, digan lo
  que digan las horas. Un implementador detenido enumera también esta evidencia.
- **Al detenerte:** no ejecutes nada; di qué pierna disparó y con qué evidencia; espera. **Para
  salir del paro: el auditor reescribe el `ESTADO` con sello nuevo y reenvía**; el mismo «continúa
  con el siguiente prompt» entonces avanza.
- **Reportes de entrega:** `docs/reportes/S<NNN>-P<k>-<tema>.md`. Llevan: rama y **SHA del padre**,
  modelo y esfuerzo con que corriste, comandos corridos con su salida resumida, **números antes/después** (archivos, pruebas, warnings,
  filas si tocaste una base), lo que no pudiste ejecutar marcado como tal, **nada `skipped` sin
  avisar**, y —si la entrega se demuestra el martes— el guion de la demo en dos líneas.
- **Tareas del día:** `docs/tareas-S<NNN>-<tema>-<fecha>.md` (ids `S<NNN>-T<n>` con prueba de cierre).
- **Contexto vivo:** `docs/contexto-vigente.md` — **léelo al arrancar**, empezando por el bloque
  «SI ESTÁS ABRIENDO LA SESIÓN SIGUIENTE» y §RAMAS. Es el estado del proyecto (sprint, ramas, decisiones,
  pendientes). Se lee; **no se edita desde un prompt** (lo mantiene el coordinador).
- **Estos documentos son locales.** `docs/prompts-S*`, `docs/tareas-S*`, `docs/prompt-inicial-S*`,
  `docs/auditoria-S*`, `docs/contexto-vigente.md` y lo que escribas en `docs/reportes/` están en
  `.gitignore`: viven solo en la laptop del líder y **no se suben a GitHub** (decisión S002, 24-sep).
  No los agregues con `git add -f`. Si clonaste el repo en otra máquina y no existen, no eres la
  sesión del coordinador: trabaja solo con lo que te pidan en el chat.

## Convenciones cortas

- Español de México en interfaz, mensajes, comentarios y documentos. Identificadores en inglés,
  consistentes por módulo. Sin emojis en código ni documentos.
- Ramas: `feat/S<NNN>-P<k>-<tema>` (Code) · `feat/<subequipo>/<tema>` (compañeros) · integración en
  `develop` · liberación en `main`. Commits: Conventional Commits (`feat(api): …`, `fix(web): …`).
- Los esperados de una prueba se escriben a mano, nunca se derivan de la constante bajo prueba.
- Un hallazgo del analizador siempre lleva `archivo`, `linea`, `regla`, `instrumento`
  (`estatico` | `herramienta:<nombre>` | `ia`), `severidad` y `mensaje` — formato en
  ADR-0004 cuando exista.
- Toda pantalla nueva o modificada de `web/` usa `design/sistema.md`, los tokens de `globals.css` (generado desde `design/tokens/`, no se edita a mano) y `components/ui` + `components/sentinels`; cero colores crudos y cero `dark:`.
- Secretos y credenciales (regla estricta para humanos y agentes):
  - Secretos (API keys de Gemini/Claude, JWTs, contraseñas, tokens, URLs con credenciales) van **únicamente** en variables de entorno locales (.env, ignorado por git); .env.example solo con nombres y sin valores.
  - Prohibido en documentos y reportes: jamás incluir un token o API key real en archivos Markdown, issues, commits, ejemplos o salidas de consola, ni siquiera como «evidencia» o «reporte de incidentes». Usar siempre [REDACTED], [llave revocada] o valores simulados (AIzaSy_FAKE..., AQ.Ab8_FAKE...).
  - Verificación obligatoria previa a commit: antes de commitear o subir un PR, inspeccionar los cambios con git diff --staged y comprobar que no contengan patrones de credenciales (AIza, AQ., sk-ant, eyJ, Bearer, ghp_, postgres://). Si encuentras un secreto en el árbol, repórtalo por ruta **sin pegarlo** en el reporte.
