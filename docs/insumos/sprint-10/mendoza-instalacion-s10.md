# SP10-A02 — Instalación desde cero con el README

- **Rama:** `docs/plataforma/readme-final`
- **Fecha y hora de la prueba:** PENDIENTE
- **Computadora y sistema operativo:** PENDIENTE

## A02.2 — Primera instalación limpia

Las corridas las realizó una persona externa al equipo que programa, siguiendo el README.
Ambas se hicieron clonando `docs/plataforma/readme-final`, porque el README aún no estaba integrado en `develop`.

| Paso | Comando / Acción | Tiempo | ¿Funcionó? | Qué falló / qué dijo |
|---|---|---|---|---|
| 1. Obtener proyecto (rama clonada: `docs/plataforma/readme-final`) | `git clone -b docs/plataforma/readme-final <repo>`; `cd sentinels`; `git switch develop` | 1 min | No (contradicción) | El README pide `git switch develop` y eso saca a la persona de la rama donde está el README actualizado. |
| 2. Instalar Web | `cd web`; `npm ci` | 2 min | Sí | Instaló bien, pero deja dentro de `web/` sin indicar regresar a la raíz. |
| 3. Instalar API | `cd api`; `python3.12 -m venv .venv`; `source .venv/bin/activate`; `pip install -r requirements.txt` | 2 min | Falló | Venía dentro de `web/` y `cd api` falló (`No such file or directory`); tuvo que volver manualmente a la raíz. Además exige `python3.12`. |
| 4. Variables de entorno | Configurar `.env` y `web/.env.local` | +5 min (atorado) | Falló (bloqueo) | No indica dónde está `.env.example` ni da comando para copiarlo; lista más de 25 variables sin valores por defecto para local ni indica qué va en `LLM_PROVEEDOR`; pide llaves de Supabase sin acceso ni instrucciones para generar un proyecto local. |
| 5. Iniciar API | `uvicorn app.main:app --reload --port 8000` | 1 min | A medias | Arranca, pero Uvicorn no leyó las variables: el README advertía que `api/` no carga `.env` automáticamente y dejaba el método por confirmar. |
| 6. Verificar API | `curl http://localhost:8000/health` | 10 seg | Sí | Respondió porque `/health` no necesita Supabase. |
| 7. Iniciar Web | `cd web`; `npm run dev` | 1 min | No funcional | Levantó en `localhost:3000`, pero no se pudo probar el flujo completo sin llaves válidas de Supabase en `web/.env.local`. |

### Capturas de la primera corrida

Sin captura. Solo se tomó una captura, de la segunda corrida.

## A02.3 — Correcciones y segunda instalación limpia

### Correcciones aplicadas al README entre la primera y la segunda corrida

- Se quitó `git switch develop`.
- Los comandos que cambian de directorio usan subshell o rutas desde la raíz, para evitar quedarse dentro de `web/`.
- Se añadieron Node y Python 3.12 a los requisitos.
- Se añadió la copia de `.env.example` a `api/.env` y el filtro de variables `NEXT_PUBLIC_` para `web/.env.local`.
- Se añadió `--env-file` al comando de Uvicorn.

### Segunda corrida

| Paso | Comando / Acción | Tiempo est. (aprox.) | ¿Funcionó? | Qué falló / qué dijo |
|---|---|---|---|---|
| 1. Verificar requisitos | `node --version`; `npm --version`; `python3.12 --version`; `python3.12 -m pip --version` | 30 seg aprox. | Sí | El texto decía «desde la raíz del repositorio» aunque el clonado viene después. Con Python 3.11 o 3.13 sin `python3.12`, el comando falla. |
| 2. Obtener proyecto | `git clone https://github.com/luisfernandomtzg/sentinels.git`; `cd sentinels` | 1 min aprox. | Sí (con salvedad) | Ya no está `git switch develop`. Si se clona `main` por defecto no se ve esta versión del README salvo que se use `-b docs/plataforma/readme-final`. |
| 3. Instalar Web | `(cd web && npm ci)` | 2 min aprox. | Sí | Los paréntesis resuelven el fallo anterior: instala y vuelve a la raíz. |
| 4. Instalar API | `python3.12 -m venv api/.venv`; `api/.venv/bin/python -m pip install -r api/requirements.txt` | 2 min aprox. | Sí | Crea el entorno en `api/.venv` e instala por ruta directa, sin problemas de activación. |
| 5. Variables de entorno | `cp .env.example api/.env`; `awk -F= '/^NEXT_PUBLIC_/ && !seen[$1]++' .env.example > web/.env.local` | 3 min aprox. | Parcial (bloqueo externo) | Los comandos funcionan y `web/.env.local` queda solo con las variables `NEXT_PUBLIC_`. La tabla no escribía el valor local de `NEXT_PUBLIC_API_URL`; el flujo de autenticación y datos sigue bloqueado sin credenciales de Supabase ni instrucciones para una instancia local. |
| 6. Iniciar API | `api/.venv/bin/python -m uvicorn app.main:app --app-dir api --reload --env-file api/.env --port 8000` | 30 seg aprox. | Sí | Con `--app-dir api` y `--env-file api/.env` arranca desde la raíz y carga las variables. |
| 7. Verificar API | `curl http://localhost:8000/health` | 10 seg aprox. | Sí | `200 OK` sin credenciales de Supabase ni de IA (proveedor simulado por defecto). |
| 8. Iniciar Web | `(cd web && npm run dev)` | 1 min aprox. | Sí (modo limitado) | Levanta en `localhost:3000` y las vistas públicas cargan sin errores; el login y las rutas protegidas no funcionan sin valores válidos de Supabase. |

### Límite de la corrida sin Supabase

Sin credenciales válidas de Supabase no hay login ni acceso a rutas protegidas. En la corrida se
pudieron comprobar `/health` y las páginas públicas; autenticación y datos siguen requiriendo un
proyecto Supabase autorizado.

### Capturas de la segunda corrida

**Segunda corrida:**

![Captura de la segunda corrida: página pública de Sentinels en localhost](./capturas-mendoza-a02/instalacion-2-health-y-web.png)

**Qué muestra:** La página pública de Sentinels cargada en `localhost`; el endpoint `/health` no aparece en la captura.

### Cambios aplicados después de la segunda corrida — no re-verificados

- **A.** Se movió la comprobación de herramientas antes de clonar.
- **B.** Se añadieron instrucciones de instalación de Python 3.12 para macOS y Windows.
- **C.** Se aclaró cómo clonar la rama de esta versión del README; la documentación no declara una rama por defecto.
- **D.** Se añadió `http://localhost:8000` como valor local de `NEXT_PUBLIC_API_URL`.

- **PR:** #391, integrado a develop.
- **CI:** verde

## Qué hice, con mis palabras

Solicité a un amigo que me ayudara a realizar una prueba de instalación, le dije que clonara mi proyecto y siguiera al pie de la letra lo que decía el README, no intervine en ningún momento, más que para medir tiempos y anotar qué hallazgos o áreas de mejora había. Después de la primera instalación hubo varios hallazgos que se corrigieron para que en una segunda instalación se pudiera clonar y correr el proyecto en local; quedó como límite que sin credenciales de Supabase no hay login ni rutas protegidas

