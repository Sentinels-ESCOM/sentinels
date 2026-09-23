# ADR-0001 — Stack del sistema y lenguaje analizado

- **Estado:** aceptada
- **Fecha:** 2026-09-23 · **Decide:** Luis Fernando Martínez González (líder del proyecto) ·
  **Consultado:** equipo (encuesta de especialización del 2026-09-23) · **Informado:** los 11 y la
  profesora (documento del Sprint 1)

## Contexto y problema

Hay que fijar dos cosas antes de escribir código: **qué lenguaje analiza el sistema** y **con qué se
construye**. Lo que pesa en la decisión:

- **Enunciado.** La maestra pidió acotar el analizador a un solo lenguaje: *«vamos a tratar de
  cerrarlo a un lenguaje de programación para no vender otras variables»*
  (`requerimientos/enunciado-de-la-maestra.md` §2). También dijo que el proyecto es *«100 % IA… pueden
  usar agentes»* (§1): el sistema necesita hablar con un modelo de lenguaje y orquestar agentes.
- **Qué hace el motor.** Parsear código (AST), correr herramientas de análisis estático, ejecutar
  pruebas del código analizado **en un entorno aislado** y medir tiempos. La ejecución de código
  ajeno es el riesgo de seguridad principal del producto (instrucciones del proyecto §5.1).
- **Personas.** Once integrantes. En la encuesta del 2026-09-23 hubo 6 votos para Frontend y 5 para
  Backend. Se propuso Next.js porque es la preferencia del líder; **que el resto del equipo conozca
  React es un supuesto**: se confirma en el grupo (PA-000.8) y, si resulta falso, se revisa esta
  decisión antes de que exista `web/`.
- **Plazo y costo.** Diez sprints de una semana; todo en capa gratuita salvo lo que el equipo apruebe.

## Opciones consideradas

**Lenguaje analizado.** Python o JavaScript. Se elige Python: la biblioteca estándar trae el parser
(`ast`), las herramientas maduras (ruff, bandit, semgrep, radon) dan salida JSON, y `pytest` permite
validar recomendaciones corriendo pruebas. JavaScript habría obligado a elegir entre JS y TS y a
cargar con la variedad de frameworks: justo las «otras variables» que la maestra pidió evitar.

**Stack de construcción:**

| | 1 · Todo Node (Next.js + API routes) | 2 · Todo Python (FastAPI + Jinja/HTMX) | 3 · Next.js + FastAPI (elegida) |
|---|---|---|---|
| Analizar Python y correr pytest | forzado: tendría que llamar a Python desde Node | natural | natural (en `api/`) |
| Interfaz | natural | limitada; no aprovecha los 6 votos de front | natural (en `web/`) |
| Conocimiento del equipo | front sí; análisis de Python no | back sí; front casi no | cada subequipo en su lenguaje |
| Complejidad | baja | baja | media: dos servicios y un contrato de API |
| Costo | Vercel gratis | un servicio | Vercel gratis + un servicio con contenedores (ADR-0002) |

## Decisión

Elegimos la **opción 3**: el sistema analiza **Python** y se construye con

- `web/`: **Next.js 15 + TypeScript + Tailwind v4 (+ shadcn/ui)**, desplegado en Vercel.
- `api/`: **Python 3.12 + FastAPI**. Ahí vive el análisis estático, la orquestación de agentes y el
  control del sandbox.
- **Supabase** (Postgres + Auth + Storage) para cuentas, proyectos y reportes, con RLS encendida desde
  la primera tabla.
- **Modelo de lenguaje detrás de una capa de abstracción.** El proveedor lo elige el equipo (ADR-0005);
  el diseño no depende de cuál sea (RNF-05).
- **Sandbox**: un contenedor Docker sin red y con límites de CPU, memoria y tiempo (ADR-0003). Mientras
  no exista, la ejecución de código analizado está **apagada** (`SANDBOX_ENABLED=false`), no simulada.
- Un solo repositorio privado (monorepo) en GitHub, en la cuenta del líder.

La razón que decidió: el motor tiene que *hablar Python* por dentro, y la interfaz aprovecha a quienes
votaron front. Separarlos cuesta un contrato de API, y ese contrato ya es una actividad del Sprint 1
(SP1-A11).

## Consecuencias

- **Bueno:** cada subequipo trabaja en su lenguaje (Núcleo en `api/`, Plataforma en `web/`); el código
  analizado queda físicamente fuera del proceso web; el contrato OpenAPI lo genera FastAPI.
- **Malo:** dos despliegues, dos juegos de dependencias y dos suites de pruebas. La API con Docker
  necesita un servicio aparte de Vercel, y su capa gratuita puede dormirse (lo resuelve ADR-0002).
- **Neutro:** si el equipo resulta no conocer React, cambia `web/` y el resto de la decisión sigue en pie.

## Comprobación

Esta decisión está implementada cuando: (1) existen `web/package.json` (SP1-A09) y `api/pyproject.toml`
(Sprint 2), y el `README.md` los levanta con sus propios comandos en una máquina limpia; (2) `api/` tiene
una prueba que falla si aparece `eval`, `exec` o `import` dinámico aplicado a código del usuario (con un
caso positivo sembrado, para que no pase en verde sin probar nada). **Al 2026-09-23 no se cumple
ninguna de las dos**: solo existe el andamiaje del repo.

## Evidencia

- Decisiones de la entrevista de S000 (2026-09-23), registradas en `claude/contexto-vigente.md` del
  proyecto.
- Encuesta «Especialización» del grupo de WhatsApp, 2026-09-23 08:15: Backend 5 · Frontend 6 · Bases de
  datos 4 · Documentos 6 · Despliegues web 4 (transcrita de captura).
- Enunciado de la maestra §1 y §2 (transcripción de clase).
- **No se midió:** ni el conocimiento de React del equipo ni las herramientas instaladas en las laptops.
  La decisión se tomó sin esas dos mediciones y así se registra.
