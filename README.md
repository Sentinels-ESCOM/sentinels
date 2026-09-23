# Sentinels — analizador de código Python asistido por IA

> Nombre del equipo **provisional** hasta el voto del equipo (Sprint 1).

Proyecto de la unidad de aprendizaje *Ingeniería de Software para Sistemas Inteligentes*
(ESCOM-IPN, grupo 6BM2, semestre 20271). Una aplicación web que recibe un proyecto en **Python**
(zip, URL de un repositorio público de GitHub o código pegado) con contexto opcional en lenguaje
natural, y entrega un diagnóstico en tres ejes cerrados: **buenas prácticas**, **seguridad básica** y
**optimización**. Cada propuesta de cambio se valida en un entorno aislado antes de llamarse
«validada».

## Estado (Sprint 1)

Solo existe el andamiaje del repositorio. **Todavía no hay código que correr**: `web/` y `api/`
contienen un `LEEME.md` que dice quién las crea y cuándo. Este README solo lista comandos que
funcionan hoy; cada parte agrega los suyos cuando existan.

## Estructura

| Ruta | Qué es | Estado |
|---|---|---|
| `web/` | App web — Next.js 15 + TypeScript + Tailwind v4 | la crea SP1-A09 (Plataforma) |
| `api/` | Servicio de análisis — Python 3.12 + FastAPI | Sprint 2 (Núcleo) |
| `docs/decisiones/` | Decisiones de arquitectura (ADR) | ADR-0001 aceptado |
| `docs/insumos/sprint-NN/` | Insumos de cada integrante para el documento del sprint | un commit por archivo |
| `docs/equipo.md` | Integrantes — cada quien agrega su línea con un commit propio | Sprint 1 |
| `docs/glosario.md` | Términos del dominio | vivo |
| `docs/reportes/` | Reportes de entrega de Claude Code (nadie más escribe aquí) | vacío |
| `CLAUDE.md` | Instrucciones para Claude Code | — |

## Cómo participar (todos)

```powershell
git clone https://github.com/luisfernandomtzg/sentinels.git
cd sentinels
git switch develop
```

Tu primer commit del Sprint 1: agrega tu línea en `docs/equipo.md` y súbela a `develop`
(instrucciones en ese mismo archivo). Los insumos del sprint van en `docs/insumos/sprint-01/`.

Ramas: `main` (lo que se libera) · `develop` (integración) · `feat/<subequipo>/<tema>` (trabajo de cada
subequipo). Commits con Conventional Commits: `docs(insumos): …`, `feat(web): …`, `fix(api): …`.

## Variables de entorno

Copia `.env.example` a `.env` y llena los valores. `.env` nunca se sube.
