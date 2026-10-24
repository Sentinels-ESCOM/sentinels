# ADR-0008 — Sistema de diseño de la web: shadcn/ui + lucide-react, tokens en tres capas generados y modo claro + oscuro

- **Estado:** propuesta
- **Fecha:** 2026-10-13 · **Decide:** Luis Fernando Martínez González · **Ratifica:** Jorge (representante de Plataforma) · **Consultado:** Hannia Maybelline Ortiz Santillán (autora de la paleta) · **Informado:** Plataforma (Jessica, Juan José, Diego), Núcleo
Ratificado: Jorge Samuel Mendoza Domínguez, 2026-10-23
- **Supersede** la línea «**modo claro único**» del ADR-0007 (y su «tipografía del sistema» y «shadcn/ui: no este sprint»). Los 12 tokens del ADR-0007 conservan su nombre y su valor en modo claro.

## Contexto y problema
El ADR-0007 fijó 12 tokens en `globals.css`, pospuso shadcn/ui al Sprint 4 y declaró modo claro único. Para el Sprint 4 (SP4-A23) cuatro
compañeros necesitan componentes y tokens comunes antes del jueves 15-oct, y el dueño de A23 pidió modo oscuro (13-oct). Faltaban: una fuente
de tokens de la que se pueda regenerar el CSS, componentes con foco y teclado resueltos, el catálogo de estados del dominio, la paleta de gráficas
y el modo oscuro con contraste medido. La v1 del sistema (Claude Design) traía dos defectos: `--font-sans` sin respaldo (Times New Roman mientras
cargaba la fuente) y `text-white` en el botón destructivo.

## Opciones consideradas
1. **Seguir a mano** (utilidades de Tailwind sobre los tokens del ADR-0007): cada rama reescribe foco, teclado y trampa de foco.
2. **shadcn/ui (Radix) + lucide-react, tokens en tres capas DTCG con generador propio, modo oscuro con next-themes** (la v2 de Claude Design).
3. Otra biblioteca (MUI, Chakra, Mantine, Base UI): compite con `@theme` o mezcla primitivas.
4. Modo oscuro solo con `prefers-color-scheme` en CSS: no recuerda la elección de la persona.
5. Clase `.dark` de shadcn: obliga a un nombre en inglés para el modo; se prefiere `data-tema` con `@custom-variant oscuro`.

## Decisión
Elegimos la **opción 2**, porque da componentes accesibles sin reinventarlos y deja una sola fuente de color, medida en los dos modos:

1. **shadcn/ui sobre Radix** (`web/components.json`: `new-york`, `neutral`, `cssVariables`), 15 componentes en `web/src/components/ui/` con las
   ediciones de `design/componentes.md` y **sin ningún `dark:`**; propios en `web/src/components/sentinels/`.
2. **lucide-react** como único set de íconos (trazo 1.75).
3. **IBM Plex Sans + IBM Plex Mono** con `next/font/google` (`design/sistema.md` §5), con respaldo en `--font-sans`/`--font-mono`.
4. **Modo claro + oscuro.** Mismos nombres semánticos; el oscuro vive bajo `[data-tema="oscuro"]` en `<html>`. Por defecto: **Sistema**.
5. **next-themes 0.4.x** con `attribute="data-tema"`, `value={{ light: "claro", dark: "oscuro" }}`, `defaultTheme="system"`, `enableSystem`,
   `storageKey="sentinels-tema"`, `disableTransitionOnChange`, más un **script puente** de una línea que traduce el atributo antes de pintar
   (next-themes 0.4.6 no aplica `value` en su script cuando el atributo no es `class`; ver Evidencia). Selector «Claro · Oscuro · Sistema» en el
   menú del usuario.
6. **Tres capas de tokens en DTCG** (`design/tokens/primitivas.json` → `semanticos.claro.json` / `semanticos.oscuro.json` → componente).
   `web/src/app/globals.css` **se genera y no se edita a mano**: `npm run tokens` y `npm run contraste` (sale con 1 si un par de uso reprueba).
7. **Foco = `foco`** (claro `#0B7A66`, oscuro `#4BD6BA`) en vez de `ring-acento`.
8. **Colores crudos prohibidos**: las primitivas viven fuera de `@theme` y no generan utilidades; ninguna pantalla usa hex, escalas de Tailwind ni `dark:`.

## Consecuencias
- Bueno: modo oscuro sin tocar pantallas (mismas clases); contraste medido en 166 pares en los dos modos con un verificador que falla; la paleta
  tiene una sola fuente; foco y teclado los resuelve Radix.
- Malo: `globals.css` deja de editarse a mano (hay que aprender a editar los JSON); tres clases cambian de componente (`bg-marca` en la barra,
  `text-marca` en el primario, `bg-error text-white` en el destructivo); entran 8 dependencias de ejecución (radix-ui, next-themes, lucide-react, sonner, tw-animate-css, class-variance-authority, clsx, tailwind-merge); un
  script puente que depende de cómo next-themes escribe el atributo.
- Neutro: ningún valor de modo claro cambia; `feat/plataforma/pantallas-carga` y `feat/S010-P2-tema-visual` chocan en `globals.css` y cada autor
  resuelve en su rama (la segunda se abandona: la sustituye esta).

## Comprobación
Corrida en `feat/plataforma/sistema-diseno` el 13-oct-2026 (detalle y salidas en el reporte S013-P2):
1. `npm run build` y `npm run lint`: **0 errores**.
2. `npm run tokens` + `git diff --exit-code web/src/app/globals.css`: **0 cambios** (lo commiteado es la salida del generador).
3. `npm run contraste`: **Aprobados 166 · Reprobados 0 · Saltados 20**, exit 0; contra una copia con `--color-texto` oscuro mutado: exit 1.
4. `grep -rnE "(zinc|slate|gray|cyan|indigo|violet|emerald|amber|red|orange|blue|green)-[0-9]{2,3}|dark:|text-white|bg-white" web/src`: **1 línea**,
   la clave `dark: "oscuro"` del mapa de next-themes (API, no una clase). Control positivo en `develop` antes de integrar: 0 líneas.
5. `grep -rn "oscuro:" web/src --include=*.tsx`: **1 línea** (el borde inferior de la barra en `barra.tsx`).
6. Primer pintado sin hidratar (chunks JS bloqueados): con «Oscuro» guardado y con «Sistema» en SO oscuro, `data-tema="oscuro"` y fondo
   `#0D1518`; **control rojo** quitando el script puente: `data-tema="dark"` y fondo claro.
7. Navegador (Chromium, producción): **0 advertencias** de consola (hidratación incluida) en `/`, `/diseno` y `/entrar`; el selector cambia
   `data-tema` y guarda `sentinels-tema`.
8. «Sistema» con la página abierta (preferencia del SO emulada en Chromium): claro → oscuro → claro sin recargar.
Pendiente de medir por una persona: el cambio real del modo del sistema operativo y el recorrido completo solo con teclado.

## Evidencia
- Auditorías `docs/auditoria-S013-diseno-2026-10-13.md` (v1) y `docs/auditoria-S013-diseno-v2-2026-10-13.md` (v2, Aprobado con anotaciones;
  H1 generador, H2 severidades sobre `fondo`, H4 instrumento, H5 datos de ejemplo, H6 next-themes).
- Reporte `docs/reportes/S013-P2-sistema-diseno.md` con las salidas de la prueba de cierre y las tres capturas (claro, oscuro, `/entrar`).
- next-themes 0.4.6 (`latest` en npm el 13-oct): su script en línea hace `classList.add(f[b] || b)` para `class` pero `setAttribute(a, b)` sin
  `value` para cualquier otro atributo; medido en `node_modules/next-themes/dist/index.mjs` y en el HTML servido.
