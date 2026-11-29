# SP10-A02 — Instalación desde cero con el README

- **Rama:** `docs/plataforma/readme-final`
- **Fecha y hora de la prueba:** PENDIENTE
- **Computadora y sistema operativo:** PENDIENTE

## A02.2 — Primera instalación limpia

Se registran únicamente las observaciones compartidas de la primera corrida. No se proporcionaron
duraciones ni salidas completas; por eso los tiempos quedan como PENDIENTE.

| Paso | Comando o acción observada | Tiempo | ¿Funcionó? / resultado observado | Corrección que hizo falta |
|---|---|---|---|---|
| 1. Clonar el repositorio | `git clone https://github.com/luisfernandomtzg/sentinels.git`; el README indicaba después `git switch develop`. | PENDIENTE | No: el cambio a `develop` sacó a la persona de la rama del README. | Quitar `git switch develop`; conservar la rama clonada. |
| 2. Instalar dependencias web y seguir con API | `cd web && npm ci`; después se intentó `cd api`. | PENDIENTE | `cd api` falló porque la terminal seguía dentro de `web/`. No se proporcionó la salida de `npm ci`. | Ejecutar la instalación web en subshell: `(cd web && npm ci)`. Indicar que los pasos parten de la raíz. |
| 3. Preparar Python para API | El README pedía `python3.12`, pero no lo declaraba antes como requisito. | PENDIENTE | No se proporcionó la salida de verificación de Python. | Añadir Python 3.12 a Requisitos y sus comandos de verificación. |
| 4. Preparar variables de entorno | Se intentó configurar la web/API siguiendo la lista de variables del README anterior. | PENDIENTE | No quedaba claro dónde copiar `.env.example`, cuáles variables eran mínimas ni cómo proceder sin acceso a Supabase. | Añadir comandos para crear `api/.env` y `web/.env.local`, limitar la tabla a variables necesarias y explicar la dependencia de Supabase. |
| 5. Iniciar la API y comprobar salud | Se creó `.env`, se inició Uvicorn y se consultó `/health`. | PENDIENTE | `/health` respondió; Uvicorn no había cargado las variables del archivo. | Iniciar Uvicorn con `--env-file` y verificar el soporte de `python-dotenv`. |
| 6. Iniciar y usar la web | Se inició el servidor web local. | PENDIENTE | El servidor arrancó, pero la aplicación no se pudo usar sin configuración y acceso a Supabase. | Explicar qué puede comprobarse sin Supabase y qué funciones requieren un proyecto autorizado. |

### Captura de la primera instalación

**Captura de la primera corrida:** PENDIENTE — insertar la evidencia real, si se tomó.

## A02.3 — Correcciones y segunda instalación limpia

- **Tiempo de la segunda corrida:** PENDIENTE.
- **Resultado de cada paso de la segunda corrida:** PENDIENTE.
- **Correcciones adicionales que hizo falta aplicar:** PENDIENTE.
- **PR y estado de CI:** PENDIENTE.
- **Captura de la segunda corrida:** PENDIENTE — insertar la evidencia real.

## Qué hice, con mis palabras



