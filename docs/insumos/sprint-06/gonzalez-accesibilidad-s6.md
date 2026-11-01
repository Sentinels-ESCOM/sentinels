# SP6-A28 · Accesibilidad básica (RNF-09)

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `feat/plataforma/accesibilidad` · **Padre:** `390f84f` (develop, 31-oct)
- **Meta (RNF-09):** 90 o más en la categoría Accesibilidad de Lighthouse en las pantallas principales
- **No incluye:** corregir pantallas de otros

| Sub | Estado | Evidencia |
|---|---|---|
| A28.1 | Hecha: proyectos 94, carga 89 y tablero 98 (develop, 31-oct) | Sección 2 |
| A28.2 | Hecha en código para las pantallas propias (lista de proyectos y carga); las de otros, asignadas | Secciones 3 y 4 |

## 1. Pantallas y responsables

| Pantalla | Ruta en Vercel | Responsable |
|---|---|---|
| Proyectos (lista) | `/proyectos` | Diego (SP4-A12, SP5-A27) |
| Carga (detalle del proyecto) | `/proyectos/<id>` | Diego (SP4-A12, SP5-A11) |
| Tablero | `/proyectos/<id>/analisis` | Juan José (SP6-A15) |

## 2. Cómo se mide (A28.1)

1. Abrir la pantalla en Vercel, con sesión de una cuenta de prueba, en una ventana de incógnito de Chrome. Así las
   extensiones no alteran el resultado.
2. Abrir las herramientas de desarrollador (F12) y entrar a la pestaña Lighthouse.
3. Elegir **Mode: Navigation**, **Device: Desktop** y solo la categoría **Accessibility**. Luego **Analyze page load**.
4. Tomar una captura del resultado con el número y la barra de direcciones visible. Anotar cada auditoría en rojo o
   naranja en la tabla.

| Pantalla | Puntuación antes (develop) | Puntuación después (esta rama) | Captura |
|---|---|---|---|
| `/proyectos` | **94** (31-oct, 18:52, Edge InPrivate, modo oscuro) | pendiente | `capturas-a28/a28-proyectos.png` |
| `/proyectos/<id>` | **89** (31-oct, 19:05) — **no cumple** RNF-09 | pendiente | `capturas-a28/a28-carga.png` |
| `/proyectos/<id>/analisis` | **98** (31-oct, 19:07) | no aplica (de Juan José) | `capturas-a28/a28-tablero.png` |

La columna «después» se llena cuando esta rama esté desplegada.

Las tres mediciones se hicieron en Edge InPrivate, en modo oscuro, con Lighthouse 13.5.0 «Emulated Desktop».

Lo que marcó Lighthouse en `/proyectos` (develop):

| Auditoría | Tipo | Causa | Corrección en esta rama |
|---|---|---|---|
| `color-contrast`: «Background and foreground colors do not have a sufficient contrast ratio» | Falla (cuenta en el número) | Los botones y enlaces turquesa ponían `text-marca` sobre `bg-acento`. En oscuro, `text-marca` es `petroleo-200` sobre `turquesa-400`: **1.32:1**, cuando el mínimo es 4.5:1. En claro daba 5.51:1, por eso no se notaba. | Se usa el token pensado para eso, `text-texto-sobre-acento`: 5.51:1 en claro y más alto en oscuro, donde vale `petroleo-950`. Son 4 lugares en la lista y 5 en la carga. |
| `landmark-one-main`: «Document does not have a main landmark» | Buena práctica | La página no tenía `<main>` | El contenedor de la página pasa de `div` a `main` (`proyectos/page.tsx:146` y `:424`; `[id]/page.tsx:231`, `:255`, `:260` y `:611`) |
| `identical-links-same-purpose`: «Identical links have the same purpose» | Revisión manual | Cada tarjeta repite «Cargar código / Configurar», «Ver reporte» y «Analizar» hacia otro proyecto | `aria-label` con el nombre del proyecto y el mismo texto visible al inicio (WCAG 2.5.3), por ejemplo «Ver reporte de «prueba»» (`proyectos/page.tsx:295`, `:304` y `:312`) |

Lo que marcó Lighthouse en `/proyectos/<id>`, la carga (develop):

| Auditoría | Tipo | Causa | Corrección en esta rama |
|---|---|---|---|
| `label`: «Form elements do not have associated labels» | Falla | El campo de archivo .zip y el cuadro de contexto no tenían etiqueta | Sección 3, dos primeras filas |
| `color-contrast` | Falla | Los botones turquesa con `text-marca` (1.32:1 en oscuro), igual que en la lista, y el botón «Elegir archivo» del campo .zip: blanco sobre `bg-marca`, que en oscuro es `petroleo-200`, da **1.63:1** | `text-texto-sobre-acento` en los botones; «Elegir archivo» pasa a `file:bg-acento file:text-texto-sobre-acento` (5.51:1 en claro y 7.81:1 en oscuro) |
| `landmark-one-main` | Buena práctica | Sin `<main>` | `<main>`, igual que en la lista |

Lo que marcó Lighthouse en el tablero (develop): solo `landmark-one-main`, que se asigna en la sección 4.

## 3. Fallas corregidas en las pantallas propias (A28.2)

Se encontraron revisando el código contra las auditorías de Lighthouse (axe-core), antes de medir.

| Pantalla | Auditoría de Lighthouse | Falla | Corrección |
|---|---|---|---|
| Carga | `label` | El campo de archivo .zip no tenía etiqueta | `<Label htmlFor="archivo-zip">` y `aria-describedby` con la ayuda de 5 MB (`[id]/page.tsx:395-403`) |
| Carga | `label` | El cuadro de «Contexto de Negocio» no tenía etiqueta | `aria-labelledby` al título y `aria-describedby` a la ayuda (`[id]/page.tsx:577`) |
| Carga | `aria-prohibited-attr` | `aria-label` en un `div` sin rol (esqueleto de carga) | `role="status"` (`[id]/page.tsx:293`) |
| Carga | `scrollable-region-focusable` | La tabla de archivos se desplaza (`max-h-64`), pero no se alcanzaba con el teclado | `role="region"`, `aria-label` y `tabIndex={0}` (`[id]/page.tsx:508`) |
| Carga | Teclado, sin auditoría automática | «Subir .md / .txt» usaba `hidden`, así que no se podía alcanzar con Tab | `sr-only` y anillo de foco con el token `outline-foco` (`[id]/page.tsx:564-569`) |
| Carga | Estado de las pestañas, sin auditoría automática | La pestaña activa solo se notaba por el color | `role="group"` y `aria-pressed` en cada pestaña (`[id]/page.tsx:329-362`) |
| Proyectos | `aria-prohibited-attr` | `aria-label` en un `div` sin rol (esqueleto de carga) | `role="status"` (`proyectos/page.tsx:185`) |
| Proyectos | `button-name` | El botón de cerrar del diálogo solo tenía «✕» | `aria-label="Cerrar"`, con el símbolo marcado `aria-hidden` (`proyectos/page.tsx:350`) |
| Proyectos | `heading-order` | El diálogo saltaba de `h1` a `h3` | `h2`, sin cambio visual (`proyectos/page.tsx:346`) |
| Proyectos | Diálogo, sin auditoría automática | El diálogo no se anunciaba como diálogo | `role="dialog"`, `aria-modal` y `aria-labelledby` (`proyectos/page.tsx:338-340`) |

Contraste: `npm run contraste` revisa los pares de tokens en claro y en oscuro. Los colores de estas pantallas salen
todos de tokens, sin colores crudos ni `dark:`.

## 4. Fallas en pantallas de otros

| Pantalla | Falla | A quién le toca |
|---|---|---|
| Tablero | Sin `<main>` (`landmark-one-main`, lo marcó Lighthouse con 98); se arregla cambiando el contenedor a `main`, como en la lista y la carga | Juan José (SP6-A15) |
| Tablero (`analisis/page.tsx:195`) | `aria-label` en un `div` sin rol en el esqueleto de carga (`aria-prohibited-attr`); se arregla con `role="status"` | Juan José (SP6-A15) |
| Portada (`web/src/app/page.tsx:20`) | El mismo contraste de 1.32:1 en oscuro (`text-marca` sobre `bg-acento`); se arregla con `text-texto-sobre-acento` | Quien mantiene la portada (último cambio: Mauricio, SP3-A09); se avisa a Luis Fernando |

Lo que salga al medir en Vercel se agrega a esta tabla.

## 5. Comprobaciones

| Comando | Resultado |
|---|---|
| `npm run lint` | 0 errores, 0 warnings |
| `npm run build` | Compila |
| `vitest run` (Node 20 por `npx -p node@20`) | 16 archivos, 117 pruebas en verde |
| `grep` de colores crudos y de `dark:` | 0 y 0 líneas |
| Prueba de desbordamiento (SP6-A11) | Todavía no está en `develop`; se corre en cuanto entre |
| Lighthouse en Vercel | **Pendiente**: se mide con sesión, ver sección 2 |
