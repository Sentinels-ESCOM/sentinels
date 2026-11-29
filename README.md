# Sentinels

Sentinels analiza proyectos Python y presenta hallazgos de buenas prácticas, seguridad básica y
optimización. La API y la web incluyen una capa de IA que explica hallazgos y propone alternativas.

| Ruta | Servicio | Tecnología |
|---|---|---|
| `web/` | Aplicación web | Next.js 15, React, TypeScript y Tailwind CSS 4 |
| `api/` | API de análisis | Python 3.12 y FastAPI |

## Despliegue actual

- **Web:** [Sentinels en Vercel](https://sentinels-web-phi.vercel.app), con `web/` como directorio
  raíz.
- **API:** [Sentinels en Render](https://sentinels-gaa7.onrender.com), con `api/` como directorio
  raíz. Su punto de salud es [`/health`](https://sentinels-gaa7.onrender.com/health).

[docs/entornos.md](docs/entornos.md) registra esos entornos. El workflow versionado de GitHub
Actions ejecuta pruebas y build, no publica servicios. El repositorio no incluye un procedimiento
verificado para crear o publicar en Vercel o Render; este README no prescribe pasos de despliegue.

## Requisitos

- Git y acceso a internet para clonar e instalar dependencias.
- Node.js 22 y npm. Node 22 es la versión usada por CI.
- Python 3.12 y pip.

Antes de clonar, comprueba que las herramientas estén instaladas:

```bash
node --version
npm --version
python3.12 --version
python3.12 -m pip --version
```

En Windows PowerShell, comprueba Python con:

```powershell
py -3.12 --version
```

Si Python 3.12 no está instalado, sigue las instrucciones de la sección siguiente y vuelve a
comprobar la versión.

### Instalar Python 3.12

La API requiere Python 3.12; CI configura esa versión en
[ci.yml](.github/workflows/ci.yml) y `api/LEEME.md` también la declara como requisito.

macOS, con Homebrew instalado:

```bash
brew install python@3.12
```

Consulta la [fórmula de Homebrew para Python 3.12](https://formulae.brew.sh/formula/python@3.12).

Windows PowerShell, con WinGet disponible:

```powershell
winget install --id Python.Python.3.12 --exact
```

El comando usa las opciones `--id` y `--exact` del [comando install de WinGet](https://learn.microsoft.com/en-us/windows/package-manager/winget/install).
Después de instalar, verifica Python con `python3.12 --version` en macOS o `py -3.12 --version`
en Windows.

## Obtener el proyecto

Esta versión del README está en `docs/plataforma/readme-final`. Para obtenerla antes de integrarla,
clona esa rama. La guía de instalación no depende de una rama concreta y no requiere cambiar a
`develop`. [docs/convenciones.md](docs/convenciones.md) describe `develop` como integración y
`main` como liberación; no declara cuál es la rama por defecto.

```bash
git clone --branch develop https://github.com/luisfernandomtzg/sentinels.git
cd sentinels
```

## Instalar dependencias

Todos los comandos de esta sección parten de la raíz del repositorio.

### Web

```bash
(cd web && npm ci)
```

### API

macOS / Linux:

```bash
python3.12 -m venv api/.venv
api/.venv/bin/python -m pip install -r api/requirements.txt
```

Windows PowerShell:

```powershell
py -3.12 -m venv api\.venv
.\api\.venv\Scripts\python.exe -m pip install -r api\requirements.txt
```

## Variables de entorno

La plantilla está en `.env.example`, en la raíz. No copies valores de llaves ni contraseñas a este
README, capturas o commits.

Desde la raíz, crea la configuración de la API:

```bash
cp .env.example api/.env
```

En Windows PowerShell:

```powershell
Copy-Item .env.example api/.env
```

Para la web, crea `web/.env.local` solo con las variables públicas de la plantilla. Así no se
copian variables exclusivas del servidor a la web.

macOS / Linux:

```bash
awk -F= '/^NEXT_PUBLIC_/ && !seen[$1]++' .env.example > web/.env.local
```

Windows PowerShell:

```powershell
$keys = Get-Content .env.example | Where-Object { $_ -match '^NEXT_PUBLIC_' } | ForEach-Object { ($_ -split '=', 2)[0] } | Select-Object -Unique
$lines = [string[]]($keys | ForEach-Object { "$_=" })
[System.IO.File]::WriteAllLines((Join-Path (Get-Location) 'web/.env.local'), $lines, [System.Text.UTF8Encoding]::new($false))
```

Configura localmente los valores que correspondan a un proyecto Supabase al que tengas acceso.
Nunca pongas `SUPABASE_SERVICE_ROLE_KEY` ni `LLM_API_KEY` en `web/.env.local`.

### Variables mínimas según lo que quieras probar

| Uso | Variable | Archivo | Requisito |
|---|---|---|---|
| Seleccionar IA simulada en la API | `LLM_PROVEEDOR` | `api/.env` | El valor `simulado` está en la plantilla. Si no se define, [la fábrica de IA](api/app/ia/factory.py) usa `simulado` por defecto. No necesita llave de proveedor. Una configuración de proveedor guardada por una persona administradora en Supabase puede prevalecer. |
| Autenticación y datos desde la API | `SUPABASE_URL`, `SUPABASE_ANON_KEY` | `api/.env` | Se requieren valores válidos de un proyecto Supabase autorizado. Sin ellos, las rutas que los necesitan responden con servicio no disponible. |
| Cliente web y middleware | `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | `web/.env.local` | Se requieren valores válidos del proyecto Supabase para autenticación, rutas protegidas y funciones de datos. Son públicos y no sustituyen una llave secreta. |
| Llamadas de la web a la API local | `NEXT_PUBLIC_API_URL` | `web/.env.local` | Para uso local, usa `http://localhost:8000`. |

Para comprobar únicamente que la API está viva, Supabase no es necesario: `GET /health` no accede a
la base ni al proveedor. La API usa el proveedor simulado por defecto; no hacen falta `LLM_API_KEY`
ni `LLM_MODELO` para ese modo. La llave `SUPABASE_SERVICE_ROLE_KEY` no la usa la API actual.

Sin acceso válido a Supabase, el servidor web puede iniciarse y algunas pantallas públicas pueden
mostrarse, pero no se puede completar la autenticación ni usar las rutas privadas o las funciones
que dependen de datos. El middleware de las rutas protegidas necesita la configuración pública de
Supabase.

### Acceso y esquema de Supabase

[docs/entornos.md](docs/entornos.md) identifica un proyecto de pruebas, su región y los nombres de
variables y archivos donde se usan. No documenta cómo crear un proyecto, obtener las llaves,
conceder acceso ni aplicar las tablas y migraciones. Por eso esta guía no asume que una persona
externa tenga acceso al proyecto compartido ni afirma que una base nueva quede lista siguiendo
solo estos pasos. Para autenticación y datos, usa un proyecto autorizado cuyo esquema requerido
haya sido preparado por sus responsables.

## Ejecutar localmente

Todos los comandos parten de la raíz. Inicia la API en una terminal:

macOS / Linux:

```bash
api/.venv/bin/python -m uvicorn app.main:app --app-dir api --reload --env-file api/.env --port 8000
```

Windows PowerShell:

```powershell
.\api\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir api --reload --env-file api\.env --port 8000
```

`api/requirements.txt` declara `uvicorn[standard]`, que incluye el soporte de `--env-file` mediante
`python-dotenv`. La API no carga `.env` por sí sola; la opción anterior se lo indica explícitamente.

Comprueba la API desde otra terminal:

```bash
curl http://localhost:8000/health
```

En PowerShell:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

La documentación interactiva está en `http://localhost:8000/docs`.

Inicia la web en otra terminal, también desde la raíz:

```bash
(cd web && npm run dev)
```

Abre la dirección que Next.js muestra en la terminal. La web puede iniciarse sin un proyecto
Supabase, pero autenticación y datos requieren la configuración y el acceso descritos arriba.

## Pruebas y build

Desde la raíz:

```bash
npm --prefix web run lint
npm --prefix web test
npm --prefix web run build
```

Las pruebas de navegador requieren Playwright y Chromium:

```bash
(cd web && npx playwright install --with-deps chromium)
(cd web && npx playwright test)
```

API, desde la raíz:

macOS / Linux:

```bash
api/.venv/bin/python -m pytest api
api/.venv/bin/ruff check api
```

Windows PowerShell:

```powershell
.\api\.venv\Scripts\python.exe -m pytest api
.\api\.venv\Scripts\ruff.exe check api
```

GitHub Actions usa Python 3.12 y excluye el corpus de pytest en CI; la configuración local de
pytest también lo excluye.

## Despliegue

El despliegue actual usa Vercel para `web/` y Render para `api/`, según
[docs/entornos.md](docs/entornos.md). Este repositorio no contiene comandos ni un procedimiento
verificado para publicar esos servicios; consulta a sus responsables para cualquier cambio de
despliegue. SP10-A02 no incluye desplegar.
