# Sentinels

Sentinels es una aplicación para analizar proyectos Python. La API y la web presentan hallazgos de
buenas prácticas, seguridad básica y optimización; la capa de IA ayuda a explicar hallazgos y
proponer alternativas.

El repositorio contiene dos servicios:

| Ruta | Servicio | Tecnología |
|---|---|---|
| `web/` | Aplicación web | Next.js 15, React, TypeScript y Tailwind CSS 4 |
| `api/` | API de análisis | Python 3.12 y FastAPI |

## Despliegue actual

- **Web:** [Sentinels en Vercel](https://sentinels-web-phi.vercel.app), proyecto `sentinels-web`,
  con `web/` como directorio raíz.
- **API:** [Sentinels en Render](https://sentinels-gaa7.onrender.com), servicio `sentinels`,
  con `api/` como directorio raíz. El punto de salud es
  [`/health`](https://sentinels-gaa7.onrender.com/health).

La información de los entornos está en [docs/entornos.md](docs/entornos.md). La configuración
versionada de GitHub Actions ejecuta pruebas y build; no se encontró un manifiesto de despliegue de
Vercel o Render ni un workflow de publicación. El disparador y los ajustes exactos de publicación
en esos paneles quedan **por confirmar** con quienes administran los servicios.

## Requisitos

- Git.
- Node.js 22 y npm. Node 22 es la versión usada por CI; `web/package.json` declara Next.js
  15.5.27 y `web/package-lock.json` permite instalar dependencias reproducibles.
- Python 3.12 y pip.
- Acceso a internet para clonar e instalar dependencias.

## Obtener el proyecto

```bash
git clone https://github.com/luisfernandomtzg/sentinels.git
cd sentinels
git switch develop
```

## Instalar dependencias

### Web

Desde la raíz del repositorio:

```bash
cd web
npm ci
```

### API

Desde la raíz del repositorio:

macOS / Linux:

```bash
cd api
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell:

```powershell
cd api
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Variables de entorno

`.env.example` contiene los nombres usados como referencia. Se listan aquí solo los nombres; no
copies llaves ni valores a este README, capturas o commits.

**Supabase y web**

- `SUPABASE_URL`
- `SUPABASE_ANON_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`
- `NEXT_PUBLIC_API_URL`

**Proveedor de IA y límites**

- `LLM_PROVEEDOR`
- `LLM_MODELO`
- `LLM_API_KEY`
- `LLM_MAX_TOKENS_POR_ANALISIS`
- `LLM_PROVIDER_TIMEOUT_SECONDS`
- `LLM_CUOTA_DIARIA_POR_USUARIO`
- `CUOTA_TOPE_FALLIDAS`
- `AGENTE_MAX_PASOS`
- `REGLA_MAX_TOKENS_ENTRADA`

**Límites de archivos**

- `SENTINELS_MAX_ZIP_SIZE_BYTES`
- `SENTINELS_MAX_FILES`
- `SENTINELS_MAX_UNCOMPRESSED_BYTES`
- `SENTINELS_MAX_RATIO`

**Integración con GitHub**

- `GITHUB_APP_ID`
- `GITHUB_APP_SLUG`
- `GITHUB_APP_CLIENT_ID`
- `GITHUB_APP_CLIENT_SECRET`
- `GITHUB_APP_PRIVATE_KEY`
- `GITHUB_ESTADO_SECRETO`

**Entorno aislado**

- `SANDBOX_ENABLED`

Next.js carga la configuración de la web desde `web/.env.local`; incluye allí los nombres
`NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` y `NEXT_PUBLIC_API_URL`, con los valores
locales obtenidos del proyecto Supabase y de la API local. Las variables `NEXT_PUBLIC_*` son
visibles en el navegador; nunca pongas ahí secretos.

La API lee las variables del entorno del proceso. No se encontró un cargador automático de `.env`
en `api/`; aunque [docs/entornos.md](docs/entornos.md) describe `.env`, el mecanismo exacto para
cargar ese archivo en una ejecución local queda **por confirmar**. No asumas que crear el archivo
por sí solo configura el proceso.

### Servicios externos que pueden requerirse

- Las funciones de autenticación y datos necesitan acceso a un proyecto Supabase. Para los flujos
  que usan la API, sus variables de conexión deben estar configuradas tanto en el proceso de la API
  como en la web. El proyecto existente y la gestión de acceso se describen en
  [docs/entornos.md](docs/entornos.md).
- La importación desde GitHub requiere una GitHub App configurada por el equipo y las variables
  `GITHUB_APP_*` y `GITHUB_ESTADO_SECRETO` en el servidor. Sin esa configuración, esas funciones no
  estarán disponibles.
- El uso de un proveedor externo de IA requiere una cuenta y su llave en `LLM_API_KEY`. La API
  incluye un proveedor simulado para desarrollo y pruebas sin esa llave.

## Ejecutar localmente

### 1. Iniciar la API

En una terminal, desde `api/` y con el entorno virtual activado:

```bash
uvicorn app.main:app --reload --port 8000
```

Comprueba el servicio desde otra terminal:

```bash
curl http://localhost:8000/health
```

La documentación interactiva está en
[`http://localhost:8000/docs`](http://localhost:8000/docs). `/health` no necesita Supabase; las
rutas que acceden a datos sí requieren la configuración de Supabase.

### 2. Iniciar la web

Antes de arrancar la web, configura `web/.env.local` con los nombres indicados en la sección de
variables y los valores locales necesarios. `NEXT_PUBLIC_API_URL` debe apuntar a la API que acabas
de iniciar; no se incluye aquí el valor de ninguna variable.

En otra terminal, desde `web/`:

```bash
npm run dev
```

Abre la dirección local que indique Next.js en la terminal. Para usar autenticación y funciones
conectadas a datos se necesita además acceso al proyecto Supabase. Para comprobar la importación
desde GitHub se necesita la configuración de la GitHub App.

## Pruebas y build

Web, desde `web/`:

```bash
npm run lint
npm test
npm run build
```

Las pruebas de navegador usan Playwright. El flujo de CI instala Chromium y luego corre:

```bash
npx playwright install --with-deps chromium
npx playwright test
```

API, desde `api/` con el entorno virtual activado:

```bash
pytest
ruff check .
```

GitHub Actions usa Python 3.12, instala `api/requirements.txt` y ejecuta pytest excluyendo el
corpus; la configuración de pytest también excluye el corpus localmente.

## Despliegue

El despliegue existente usa Vercel para `web/` y Render para `api/`, según
[docs/entornos.md](docs/entornos.md). Este README documenta las direcciones actuales, no un
procedimiento para publicar. No hay comandos ni manifiestos de despliegue versionados en el
repositorio; cómo crear, actualizar o configurar esos servicios queda **por confirmar** con sus
responsables. SP10-A02 no incluye desplegar.
