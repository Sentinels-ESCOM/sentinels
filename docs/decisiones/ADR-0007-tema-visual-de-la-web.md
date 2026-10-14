# ADR-0007 — Tema visual de la web: tokens oficiales en Tailwind v4, modo claro único, sin biblioteca de componentes este sprint

- **Estado:** propuesta (aplica desde el 10-oct para no acumular deuda; se ratifica con Jorge, representante de Plataforma, antes de integrar el PR que la implementa)
- **Fecha:** 2026-10-10 · **Decide:** Luis Fernando Martínez González (líder) · **Consultado:** Mauricio Santiago De Luis (diagnóstico del 9-oct), Hannia Maybelline Ortiz Santillán (autora de los mockups) · **Informado:** Plataforma (Jorge, Jessica, Juan José, Diego)

## Contexto y problema
El 9-oct Mau midió las tres ramas con interfaz del Sprint 3 y encontró que cada una inventa su estética: `feat/plataforma/cuentas-web` (Jorge)
está en modo oscuro con la escala `zinc` y acentos `cyan`; `feat/plataforma/contexto-revision` (Mau) en modo oscuro con `slate` y acentos
`indigo`/`violet`/`emerald`/`amber`; `feat/plataforma/pantallas-carga` (Diego) aún no está en el remoto. En `develop` (`746a2ee`)
`web/src/app/globals.css` contiene una sola línea (`@import "tailwindcss";`) y `package.json` no trae `shadcn/ui`, `radix`, `headlessui`
ni una biblioteca de íconos, aunque `CLAUDE.md` y el ADR-0001 mencionan shadcn/ui. La paleta oficial **no está escrita en ningún archivo**:
vive en los píxeles de los mockups de Maybe (SP2-A02) y el LEEME del Sprint 3 la exige en A16.4 («respeta los mockups de Maybe: colores,
tipografía, textos en español»). Faltan 3 días para la demo del martes 13-oct y las tres ramas siguen sin integrar.

## Opciones consideradas
1. **No hacer nada este sprint** y unificar en el Sprint 4. Cero riesgo de conflicto hoy; la deuda crece con cada pantalla nueva y la
   demo del martes muestra tres estéticas distintas.
2. **Tokens oficiales en `globals.css` (`@theme` de Tailwind v4), modo claro único, sin biblioteca de componentes** este sprint.
   Un archivo de ~40 líneas, nombres semánticos, cada rama cambia sus clases antes de abrir su PR; shadcn/ui se decide aparte.
3. **Inicializar shadcn/ui ahora** (botón, campo, tarjeta, pestañas, diálogo) además de los tokens. Resuelve «cada quien reinventa el
   formulario», pero `shadcn init` reescribe `globals.css` con sus propias variables, agrega dependencias y obliga a rehacer tres ramas
   a tres días de la demo.
4. **Tokens duales claro/oscuro** desde hoy. Duplica el trabajo de validación de contraste (RNF-09) sin que ningún mockup oscuro exista.

## Decisión
Elegimos la **opción 2**, porque es lo único que cabe antes del martes sin tocar el trabajo de los compañeros más que por un reemplazo
mecánico de clases, y porque fija la fuente de verdad donde debe estar: en un archivo del repo, con los valores **medidos** de los mockups.

- **Paleta oficial** (medida en los PNG de `docs/insumos/sprint-02/ortiz-mockups/`, 10-oct): fondo `#EAF1F3` · superficie `#FFFFFF` ·
  marca (barra, títulos) `#123C4A` · acento (botones primarios, enlaces) `#19C7A5` · texto `#111827` · texto secundario `#667085` ·
  borde `#E5E7EB` · superficie suave `#F9FAFB` · acento suave `#F0FDFA`. Severidades del tablero: crítica roja, alta naranja, media ámbar
  (los valores exactos los fija el PR que implementa esta decisión, con contraste AA medido).
- **Nombres semánticos**, no de color: `--color-fondo`, `--color-superficie`, `--color-marca`, `--color-acento`, `--color-texto`,
  `--color-texto-suave`, `--color-borde`, … expuestos como utilidades de Tailwind v4 (`bg-fondo`, `text-marca`, `bg-acento`, `border-borde`).
  Así, si algún día entra un modo oscuro, cambian los valores y no las pantallas.
- **Modo claro único** en los sprints 3–5. El modo oscuro queda como **candidato** para el Sprint 6 o después, solo si Maybe produce los mockups
  oscuros y se mide el contraste; mientras tanto **ninguna pantalla usa `dark:`**.
- **Tipografía:** la del sistema (`font-sans` de Tailwind), como en los mockups; sin fuentes externas este sprint.
- **shadcn/ui: no este sprint.** Se evalúa en el Sprint 4 con un ADR propio, propuesto por Jorge (es su carril). Hasta entonces, las
  pantallas usan las utilidades de Tailwind sobre los tokens; **nadie instala una biblioteca de componentes ni de íconos sin ADR**.
- **Regla operativa:** desde que el PR de tokens esté en `develop`, ningún PR a `web/` se integra con clases de color crudas
  (`zinc-*`, `slate-*`, `cyan-*`, `indigo-*`, `#…` en línea) ni con `dark:`. La tabla de equivalencias vive en `docs/convenciones.md` §8.

## Consecuencias
- Bueno: una sola fuente de la paleta, en el repo, con los valores de los mockups; las tres ramas convergen con un reemplazo mecánico; la
  demo del martes se ve como una sola aplicación; el modo oscuro queda posible sin rehacer nada.
- Malo: Jorge, Mau y Diego tienen que tocar sus ramas antes del PR (estimado: 20–40 minutos por rama); los formularios siguen hechos «a
  mano» hasta el Sprint 4.
- Neutro: `CLAUDE.md` y el ADR-0001 siguen diciendo «+ shadcn/ui» como intención; este ADR la pospone, no la cancela.

## Comprobación
1. `web/src/app/globals.css` define los tokens dentro de `@theme` y `npm run build` termina sin errores.
2. `grep -rnE "(zinc|slate|cyan|indigo|violet)-[0-9]{2,3}|dark:" web/src` devuelve **0 líneas** en `develop` después de integrar los tres PR
   del Sprint 3 (control positivo: antes de la integración devuelve > 0 en cada rama; se anota el número).
3. Una captura de `/entrar`, `/proyectos` y `/proyectos/[id]` junto a los mockups 1 y 2 de Maybe: mismo fondo, misma barra, mismo acento.

## Evidencia
- Diagnóstico de Mau (9-oct, WhatsApp): escalas `zinc`/`slate`, acentos distintos por rama, `globals.css` sin tokens, sin shadcn ni íconos
  en `package.json` `[REPORTADO]`; `globals.css` de una línea y `package.json` sin bibliotecas de UI **medidos** en `develop` `746a2ee` el 10-oct.
- Paleta medida el 10-oct contando píxeles de los tres PNG de `ortiz-mockups/` (Pillow): `#FFFFFF`, `#EAF1F3`, `#123C4A`, `#19C7A5`,
  `#111827`, `#E5E7EB`, `#F9FAFB`, `#F0FDFA` son los colores dominantes; no hay ningún tono oscuro de fondo.
- El cambio de clases por rama **no se midió** (las ramas de Jorge y Mau no están en el disco del coordinador el 10-oct): la estimación de
  20–40 minutos es del coordinador, no una medición.

## Errata (10-oct 10:2x — cae una evidencia, no la decisión)
La línea de Contexto «La paleta oficial **no está escrita en ningún archivo**: vive en los píxeles» es **falsa**. Hannia la escribió con sus hex en
`docs/insumos/sprint-02/ortiz-mockups/README.md` el **jue 8-oct** (SP3-A14.2); el coordinador midió una copia del repo anterior a ese commit. Mau
lo había reportado bien el 9-oct. La medición por píxeles **coincide** con lo que dice el README (`#EAF1F3`, `#123C4A`, `#19C7A5`, `#667085`) y
el README añade `#263238` (texto del buscador). La fuente de la paleta es el README de Hannia; los píxeles son su comprobación.

## Errata · 2026-10-13
El modo claro único quedó sustituido por claro + oscuro en ADR-0008.
Los 12 tokens de este ADR conservan su valor en modo claro.
