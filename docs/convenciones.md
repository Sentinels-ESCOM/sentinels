# Convenciones del proyecto Sentinels

## Objetivo

Este documento centraliza la forma en que el equipo trabaja, comunica cambios y integra avances al repositorio. Su propósito es mantener un flujo consistente en todas las ramas y facilitar la revisión de entregas del Sprint 1 y posteriores.

## 1. Ramas y flujo de trabajo

### Ramas principales

- `main`: rama de liberación. Solo recibe entregas ya revisadas y validadas.
- `develop`: rama de integración. Aquí se juntan los cambios de los subequipos antes de pasar a `main`.

### Ramas de trabajo

- `feat/<subequipo>/<tema>`: uso habitual para trabajo de equipo.
- `feat/S<NNN>-P<k>-<tema>`: uso para tareas de Claude Code o trabajo de coordinación bajo el flujo de prompts.

### Regla de integración

La integración a `develop` la realiza el líder del proyecto, Luis Fernando Martínez González, o la persona designada por el coordinador del momento.

No se hace push directo a `develop` desde una rama de trabajo sin revisión previa.

## 2. Formato de commits

Se usa Conventional Commits en español y en inglés según la convención del código y la documentación, con el siguiente patrón:

```text
<tipo>(<alcance>): <descripción breve>
```

### Tipos recomendados

- `feat`: nueva funcionalidad o entrega visible.
- `fix`: corrección de errores.
- `docs`: cambios en documentación.
- `chore`: mantenimiento, configuración o tareas de soporte.
- `refactor`: reorganización interna sin cambio funcional.

### Ejemplos

```text
feat(web): inicializa la app Next.js
fix(api): corrige validación de entrada
docs(equipo): agrega a Jorge Samuel Mendoza Dominguez
chore(repo): ajusta configuración de proyecto
```

La descripción debe ser breve, directa y escrita en pasado o en infinitivo, sin texto ambiguo.

## 3. Pull requests y revisión

Todo cambio que vaya a `develop` debe abrirse como PR con la siguiente estructura:

```md
## Resumen
Breve descripción del cambio y su objetivo.

## Cambios realizados
- Punto 1
- Punto 2
- Punto 3

## Validación
- Comandos ejecutados
- Resultado esperado
- Resultado real

## Riesgos
- Riesgos conocidos
- Dependencias o restricciones

## Revisor(es)
- Nombre del revisor o equipo asignado

## Integración
- Rama destino: `develop`
- Integrador: Luis Fernando Martínez González
```

### Reglas de PR

- El PR debe ser claro y pequeño en alcance.
- El cambio debe tener validación ejecutada y documentada.
- La revisión debe ser realizada antes de integrar a `develop`.
- Si hay riesgo técnico o dependencia externa, debe señalarse explícitamente.

## 4. Estandar de trabajo por subequipo

- Plataforma: trabajo en `web/` y base de la interfaz.
- Núcleo: trabajo en `api/` y análisis de código.
- Análisis y documentación: documentación, requisitos y evidencias del sprint.

Cada subequipo trabaja en su propia rama y luego integra a `develop` con revisión formal.

## 5. Convenios para evidencias del Sprint 1

Las tareas del sprint deben dejar evidencia clara en el repositorio:

- cambios de equipo en `docs/equipo.md`
- entregables en `docs/insumos/sprint-01/` para cada actividad
- documentación metodológica en `docs/`
- validación ejecutada y documentada para tareas de código

## 6. Responsables del flujo

- Coordinación general: Luis Fernando Martínez González
- Integración a `develop`: Luis Fernando Martínez González
- Revisión de PRs: asignada por coordinador y subequipo responsable

Este documento tiene prioridad operativa y debe mantenerse actualizado conforme cambien las responsabilidades del equipo.

## 7. Tablero del proyecto (GitHub Projects)

- **Sprint 1:** https://github.com/users/luisfernandomtzg/projects/1
