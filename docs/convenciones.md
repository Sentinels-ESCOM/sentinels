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

La integración a `develop` la realizan Luis Fernando Martínez González o Jorge (Yorch).

No se hace push directo a `develop` desde una rama de trabajo sin revisión previa.

Los conflictos se resuelven en la rama del autor y en su computadora, nunca en el editor web de GitHub.

**Medido en el Sprint 2 (4 de octubre):** entraron a `develop` sin solicitud de integración una rama completa de
código y varios insumos. No se deshace (ya está auditado), pero desde el Sprint 3 aplica así:

1. **Código** (`api/`, `web/`, `supabase/`, `.github/`): siempre por rama `feat/<subequipo>/<tema>` y solicitud de
   integración a `develop`; integran Luis Fernando o Jorge (Yorch) después de la revisión.
2. **Insumos de documentación** (`docs/insumos/sprint-NN/`, `docs/decisiones/`, `docs/equipo.md`): se admite el commit
   directo a `develop`, **un commit por archivo**, con el id de la actividad en el mensaje (`docs(SP3-A05): …`).
3. Antes de `git push` a `develop`: `git pull --rebase`. Si el push falla, no se fuerza; se avisa en el grupo.
4. **Carpetas reservadas:** `docs/reportes/` es exclusiva de los reportes de Claude Code (está en `.gitignore` a propósito;
   no se cambia esa regla). Las herramientas del equipo (generadores, scripts de apoyo) van en `herramientas/` en la raíz
   del repositorio, con su `LEEME.md`, y **nunca llevan dentro porcentajes, evidencias ni nombres de la profesora**: los
   datos de avance salen de la auditoría del domingo, no del código.
5. Ningún script ni insumo se deja en la raíz del repositorio: cada archivo vive en la carpeta de su actividad.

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
- Integrador: Luis Fernando Martínez González o Jorge (Yorch)
```

### Reglas de PR

- El PR debe ser claro y pequeño en alcance.
- El cambio debe tener validación ejecutada y documentada.
- La revisión debe ser realizada antes de integrar a `develop`.
- El PR se integra solo con la CI en verde.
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
- Integración a `develop`: Luis Fernando Martínez González o Jorge (Yorch)
- Revisión de PRs: asignada por coordinador y subequipo responsable

Este documento tiene prioridad operativa y debe mantenerse actualizado conforme cambien las responsabilidades del equipo.

## 7. Tablero del proyecto (GitHub Projects)

- **Sprint 1:** https://github.com/users/luisfernandomtzg/projects/1

## 8. Tema visual de la web (ADR-0007 → ADR-0008, 13-oct)

**La referencia completa es `design/sistema.md`** (tokens, medidas, contrastes, estados) con `design/componentes.md` (clases por componente) y
`design/migracion-pantallas-existentes.md`. Muestrario vivo: `/diseno`. Esta sección es el resumen que se revisa en cada PR a `web/`.

- **Claro + oscuro** (ADR-0008 sustituye el «modo claro único» del ADR-0007). **Cero `dark:`: el modo va por tokens.** Las mismas clases sirven en
  los dos modos porque `[data-tema="oscuro"]` redefine los semánticos. La única variante de modo permitida es `oscuro:border-b` de la barra.
- **Colores solo por tokens semánticos** (`bg-fondo`, `bg-superficie`, `text-texto`, `text-marca`, `border-borde-control`, `text-critica`…). Nada de
  escalas de Tailwind (`zinc-*`, `slate-*`, `gray-*`…), `text-white`, `bg-white` ni hex en línea. Las primitivas (`petroleo-800`, `noche-900`…) no
  generan utilidades a propósito.
- **Cambiar un color tiene un solo camino:** editar `design/tokens/*.json` → `npm run tokens` (regenera `web/src/app/globals.css`) →
  `npm run contraste` (sale con 1 si un par reprueba). **`globals.css` no se edita a mano**: se comprueba regenerando y con `git diff --exit-code`.
- **Foco: `outline-foco`** (`focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco`), no `ring-acento`
  (`acento` da 2.15:1 sobre blanco). Sobre la barra, `outline-(--barra-foco)`.
- **`texto-suave` y las severidades (`critica`, `alta`, `media`, `baja`) nunca como texto sobre `fondo`** (en claro dan 4.35 / 4.23 / 4.31): solo
  sobre `superficie` o `superficie-suave`. Para notas sobre el lienzo, `texto-secundario`.
- **Botones por variante, no por clases:** `<Button variant="primario">` (texto oscuro sobre turquesa, nunca blanco), `secundario`, `fantasma`,
  `destructivo`. Estados y errores con `Alert estado="exito|aviso|error|info"`; el acento es para acción, nunca para un estado.
- **Componentes:** `web/src/components/ui/*` (shadcn/ui ya editado) y `web/src/components/sentinels/*`. Íconos solo de `lucide-react`.
  Tipografía IBM Plex Sans / Mono (la pone `layout.tsx`).

| Para | Usa | En vez de |
|---|---|---|
| Fondo de la página | `bg-fondo` | `bg-zinc-950`, `bg-slate-950`, `bg-gray-*` |
| Tarjetas, formularios | `bg-superficie` + `border-borde` (o `<Card>`) | `bg-zinc-900`, `shadow-xl` |
| Barra superior | `<Barra>` (`bg-(--barra-fondo)`) | `bg-marca`, `bg-zinc-800` |
| Títulos y enlaces | `text-marca` (los `<a>` ya lo traen) | `text-white`, `text-cyan-*` |
| Botón primario | `<Button variant="primario">` | `bg-acento text-marca`, `bg-cyan-400`, `hover:brightness-95` |
| Texto | `text-texto` · `text-texto-secundario` · `text-texto-terciario` | `text-zinc-100`, `text-slate-400` |
| Bordes de controles | `border-borde-control` (3.50:1) | `border-borde` (1.24:1) en un input |
| Severidad | `<BadgeSeveridad nivel="…">` | `text-red-500`, `text-amber-*` |
| Error del sistema | `<Alert estado="error">` | `border-critica` / `text-critica` |

Antes de abrir un PR a `web/`, desde `web/`: `npm run lint`, `npm run build`, `npm run contraste` y
`grep -rnE "(zinc|slate|gray|cyan|indigo|violet|emerald|amber|red|orange|blue|green)-[0-9]{2,3}|dark:|text-white|bg-white" src` → 0 líneas en lo que
tocaste (la única excepción es la clave `dark: "oscuro"` del mapa de next-themes en `proveedor-tema.tsx`). Textos en español de México.
