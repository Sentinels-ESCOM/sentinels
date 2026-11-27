# SP10-A20 · Accesibilidad de las pantallas nuevas (RNF-09)

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `fix/plataforma/accesibilidad-s10` · **Padre:** `6b7f026` (develop, 26-nov)
- **Dónde se midió:** computadora de Diego (Windows 11), Edge 158 en ventana InPrivate, Lighthouse 13.5.0, modo
  «Navigation», dispositivo «Desktop», solo la categoría Accesibilidad. La web corrió en modo producción
  (`npm run build` y `npm start`) en `localhost:3000`, con la API desplegada en Render.
- **Proyecto usado:** «Cafeteria» (el proyecto de prueba de SP9-A14), `31f3e6f8-…`, con un análisis hecho (29
  hallazgos) y el contexto procesado.

| Sub | Estado | Evidencia |
|---|---|---|
| A20.1 | Hecha: «antes» medido el 26-nov en `/admin`, el reporte para imprimir, el editor y el contexto | Sección 1 |
| A20.2 | Hecha: corregidas las tres fallas que encontró Lighthouse; 100 en las cuatro pantallas del «después» | Secciones 2 y 3 |
| A20.3 | Hecha: las cuatro pantallas a 390 px, en claro y oscuro, sin desbordarse | Sección 4 |

## 1. Antes (A20.1)

Medido el 26-nov con el código de `develop` en `6b7f026`, sin cambios.

| Pantalla | Dirección | Hora (26-nov) | Puntaje | Lo que falló | Captura |
|---|---|---|---|---|---|
| Administración | `localhost:3000/admin` | 21:38 | **98** | `landmark-one-main`: la página no tiene región principal | ![admin](capturas-gonzalez/a20-antes-admin.png) |
| Reporte para imprimir | `localhost:3000/proyectos/31f3e6f8-…/reporte` | 21:41 | **98** | `landmark-one-main`: la página no tiene región principal | ![reporte](capturas-gonzalez/a20-antes-reporte.png) |
| Editor | `localhost:3000/proyectos/31f3e6f8-…/codigo` | 21:48 | **91** | `aria-required-children`: la lista de pestañas (`role="tablist"`) tenía dentro los botones «Cerrar», y un `tablist` solo admite pestañas. `target-size`: el botón «Cerrar» de la pestaña medía 22 × 22 px (el mínimo es 24 × 24) | ![editor](capturas-gonzalez/a20-antes-editor.png) |
| Contexto | `localhost:3000/proyectos/31f3e6f8-…/contexto` | 22:20 | **98** | `landmark-one-main`: la página no tiene región principal | ![contexto](capturas-gonzalez/a20-antes-contexto.png) |

Los reportes completos de Lighthouse (HTML) se guardaron fuera del repositorio porque incluyen el correo de la cuenta de
prueba en el encabezado de la página.

## 2. Lo que se corrigió (A20.2)

Commit `514b480`. No se tocaron colores, tokens ni el acomodo de las pantallas.

- **Administración, reporte y contexto** (`web/src/app/admin/page.tsx`, `web/src/app/proyectos/[id]/reporte/page.tsx`,
  `web/src/app/proyectos/[id]/contexto/page.tsx`): el contenedor de la página era un `<div>` y ahora es `<main>`, igual
  que las demás pantallas con sesión (la misma corrección que el tablero en SP9-A21). No cambia cómo se ven.
- **Editor** (`web/src/app/proyectos/[id]/codigo/page.tsx`):
  - Las pestañas de archivos abiertos ya no son un `tablist`, sino un grupo de botones (`role="group"`, «Archivos
    abiertos»). La pestaña del archivo que se está viendo lleva `aria-current`. Así el botón «Cerrar» de cada pestaña
    puede seguir junto a ella.
  - El botón «Cerrar» de la pestaña pasa de 22 × 22 px a 24 × 24 px (`size-6`), con el ícono del mismo tamaño.
- **Prueba (`web/tests/desbordamiento/una-region-principal.spec.ts`, Playwright):** se agregaron las cuatro pantallas a
  la prueba que comprueba que cada página tiene exactamente un `<main>`.

Comandos corridos el 26-nov (desde `web/`):

| Comando | Resultado |
|---|---|
| `npm run lint` | 0 errores |
| `npm run build` | compila |
| `vitest run` y `playwright test` | **No se pudieron correr en esta computadora:** el Node instalado es 18.20.8 y las dos herramientas piden Node 20 o más. Se comprueban en la CI de GitHub del PR. |

## 3. Después (A20.2)

Medido el 26-nov con la rama `fix/plataforma/accesibilidad-s10` (`514b480`) compilada en modo producción en
`localhost:3000`, con la misma computadora, navegador y configuración de Lighthouse que el «antes» y el mismo proyecto.
En ninguna de las cuatro hay fallas.

| Pantalla | Dirección | Hora (26-nov) | Antes | Después | Captura |
|---|---|---|---|---|---|
| Administración | `localhost:3000/admin` | 22:30 | 98 | **100** | ![admin](capturas-gonzalez/a20-despues-admin.png) |
| Reporte para imprimir | `localhost:3000/proyectos/31f3e6f8-…/reporte` | 22:33 | 98 | **100** | ![reporte](capturas-gonzalez/a20-despues-reporte.png) |
| Editor | `localhost:3000/proyectos/31f3e6f8-…/codigo` | 22:34 | 91 | **100** | ![editor](capturas-gonzalez/a20-despues-editor.png) |
| Contexto | `localhost:3000/proyectos/31f3e6f8-…/contexto` | 23:12 | 98 | **100** | ![contexto](capturas-gonzalez/a20-despues-contexto.png) |

El contexto se midió primero a las 22:35 (también 100), pero Lighthouse corrió antes de que la página terminara de
cargar (decía «Sin aceptación» y «cargando…»), así que no era la misma pantalla que el «antes». Se repitió a las 23:12
con la página completa («Aceptación vigente»), y esa es la captura que cuenta.

## 4. A 390 px en claro y oscuro (A20.3)

Revisado el 26-nov entre las 22:55 y las 22:58 en la misma web local, con el modo dispositivo de Edge a 390 px de
ancho. En las cuatro pantallas, en los dos temas, el contenido cabe en el ancho y no aparece barra de desplazamiento
horizontal. El código del editor se recorre dentro de su propio cuadro, que es como está diseñado.

| Pantalla | Claro | Oscuro |
|---|---|---|
| Administración | ![admin claro](capturas-gonzalez/a20-390-admin-claro.png) | ![admin oscuro](capturas-gonzalez/a20-390-admin-oscuro.png) |
| Reporte para imprimir | ![reporte claro](capturas-gonzalez/a20-390-reporte-claro.png) | ![reporte oscuro](capturas-gonzalez/a20-390-reporte-oscuro.png) |
| Editor | ![editor claro](capturas-gonzalez/a20-390-editor-claro.png) | ![editor oscuro](capturas-gonzalez/a20-390-editor-oscuro.png) |
| Contexto | ![contexto claro](capturas-gonzalez/a20-390-contexto-claro.png) | ![contexto oscuro](capturas-gonzalez/a20-390-contexto-oscuro.png) |

No se desborda, pero se ve apretado a 390 px (se anota para quien quiera mejorarlo; no se cambió porque A20 no cambia
el diseño):

- En Administración, el título de la tarjeta «Cuota de consultas de IA» se parte en tres renglones junto a su
  descripción.
- En Contexto, la etiqueta «Uso de datos:» se parte en una palabra por renglón.

## Qué hice, con mis palabras

Medí con Lighthouse las cuatro pantallas nuevas: administración, reporte, editor y contexto. Tres tenían 98 porque les faltaba la etiqueta `<main>`, y el editor tenía 91 porque las pestañas de archivos estaban mal marcadas y el botón de cerrar era muy chico. Se corrigió y las cuatro quedaron en 100. Después revisé las cuatro a 390 px en tema claro y oscuro y ninguna se desborda.
