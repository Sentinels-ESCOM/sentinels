# SP9-A21 · Accesibilidad: Lighthouse 90 o más y uso con teclado (RNF-09)

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `fix/plataforma/accesibilidad` · **Padre:** `a29d1a9` (develop, 20-nov)
- **Dónde se midió:** computadora de Diego (Windows 11), Edge 158 en ventana InPrivate, Lighthouse 13.5.0, modo
  «Navigation», dispositivo «Desktop», solo la categoría Accesibilidad. La web corrió en modo producción
  (`npm run build` y `npm start`) en `localhost:3000`, con la API desplegada en Render.

| Sub | Estado | Evidencia |
|---|---|---|
| A21.1 | Hecha: «antes» medido el 20-nov en las tres pantallas (el proyecto, en su página y en su tablero) | Sección 1 |
| A21.2 | Hecha: corregida la única falla (tablero sin `<main>`); 100 en las cuatro mediciones del «después» | Secciones 2 y 3 |
| A21.3 | Hecha: recorrido solo con teclado, los 8 pasos se alcanzan y el foco se ve | Sección 4 |

## 1. Antes (A21.1)

Medido el 20-nov con el código de `develop` en `a29d1a9` (la rama de A22 en la que se compiló solo cambia la portada,
que no está entre estas pantallas). Antes de cada medición se esperó a que la página cargara completa, sin el aviso de
servidor despertando ni errores de la API.

| Pantalla | Dirección | Hora (20-nov) | Puntaje | Lo que falló | Captura |
|---|---|---|---|---|---|
| Inicio | `localhost:3000/inicio` | 19:46 | 100 | nada | ![inicio](capturas-gonzalez/a21-antes-inicio.png) |
| Proyectos | `localhost:3000/proyectos` | 20:24 | 100 | nada | ![proyectos](capturas-gonzalez/a21-antes-proyectos.png) |
| Tablero de un proyecto | `localhost:3000/proyectos/cb03ee05-…/analisis` | 20:26 | **98** | `landmark-one-main`: la página no tiene región principal | ![tablero](capturas-gonzalez/a21-antes-tablero.png) |
| Página de un proyecto | `localhost:3000/proyectos/4c4bb360-…` | 20:35 | 100 | nada | ![proyecto](capturas-gonzalez/a21-antes-id-proyecto.png) |

Las tres pantallas ya estaban en 90 o más antes de corregir. El puntaje alto viene del trabajo de sprints anteriores
(SP6-A28: etiquetas de los campos de la página del proyecto, `aria-pressed` en las pestañas, nombres de los botones con
el nombre del proyecto).

Los reportes completos de Lighthouse (HTML) se guardaron fuera del repositorio porque incluyen el correo de la cuenta de
prueba en el encabezado de la página.

Un intento anterior en `/proyectos` dio 100 sobre la página de error «No se pudo conectar con la API» (la API de Render
respondió 503 en ese momento); ese resultado no se usó porque no midió la lista de proyectos.

## 2. Lo que se corrigió (A21.2)

- **Tablero (`web/src/app/proyectos/[id]/analisis/page.tsx`):** el contenedor de la página era un `<div>` y ahora es
  `<main>`, igual que las demás pantallas con sesión. Es lo único que Lighthouse marcó. No cambia cómo se ve.
- **Texto del estado vacío del tablero:** decía «presiona «Analizar»»; ahora dice «presiona «Analizar código»», el
  nombre que tiene el botón desde SP8-A19.
- **Prueba nueva (`web/tests/desbordamiento/una-region-principal.spec.ts`, Playwright):** `/inicio`, `/proyectos`, la
  página del proyecto, el tablero y el detalle del hallazgo tienen exactamente un `<main>`. **Control rojo:** con el
  tablero de `develop` (`<div>`), las 2 pruebas del tablero fallan; con el cambio, las 5 pasan.

Comandos corridos el 20-nov (desde `web/`, Node 20):

| Comando | Resultado |
|---|---|
| `npm run lint` | 0 errores |
| `npm run build` | compila |
| `vitest run` | 431 de 431 pasan |
| `playwright test una-region-principal` | 5 de 5 pasan |
| `playwright test` (todo) | 105 pasan; las pruebas de `sin-desbordamiento.spec.ts` que abren `localhost:3000` escrito a mano no se pudieron correr en esta computadora porque ese puerto lo ocupaba la web de la medición. Se comprueban en la CI de GitHub. |

## 3. Después (A21.2)

Medido el 21-nov con la rama `fix/plataforma/accesibilidad` (`e866215`) compilada en modo producción en `localhost:3000`
(la corrección todavía no está desplegada en Vercel), con la misma computadora, navegador y configuración de Lighthouse
que el «antes» y los mismos proyectos. En ninguna de las cuatro hay fallas.

| Pantalla | Dirección | Hora (21-nov) | Antes | Después | Captura |
|---|---|---|---|---|---|
| Inicio | `localhost:3000/inicio` | 15:41 | 100 | **100** | ![inicio](capturas-gonzalez/a21-despues-inicio.png) |
| Página de un proyecto | `localhost:3000/proyectos/4c4bb360-…` | 15:49 | 100 | **100** | ![proyecto](capturas-gonzalez/a21-despues-id-proyecto.png) |
| Tablero de un proyecto | `localhost:3000/proyectos/cb03ee05-…/analisis` | 15:50 | 98 | **100** | ![tablero](capturas-gonzalez/a21-despues-tablero.png) |
| Proyectos | `localhost:3000/proyectos` | 15:53 | 100 | **100** | ![proyectos](capturas-gonzalez/a21-despues-proyectos.png) |

En la medición de la página del proyecto la dirección quedó escrita con un guion de más (`…-9151--bd38d304230b`); la
página abrió el mismo proyecto que en el «antes» (mismo id, 42 archivos), así que la medición es de la misma pantalla.

## 4. Recorrido con teclado (A21.3)

Hecho el 21-nov entre las 15:55 y las 16:01, en la misma web local (`localhost:3000`, rama `fix/plataforma/accesibilidad`)
y en Edge InPrivate, solo con Tab, Shift+Tab, Enter y Espacio. Se subió el zip de la Cafetería (SP9-A14) a un proyecto,
se analizó y se abrió un hallazgo.

| # | Paso | ¿Se alcanza con el teclado? | ¿Se ve el foco? | Nota |
|---|---|---|---|---|
| 1 | En `/proyectos`, llegar a «Cargar código / Configurar» de un proyecto y abrirlo | Sí | Sí | |
| 2 | Elegir la pestaña «Archivo ZIP» | Sí | Sí | |
| 3 | Llegar a «Elegir archivo .zip» y abrir el selector de archivos | Sí | Sí | |
| 4 | Llegar a «Subir archivo ZIP» y subirlo | Sí | Sí | Se ven todas las etapas de la subida (SP8-A18) |
| 5 | Llegar a «Analizar código» del mensaje de éxito | Sí | Sí | ![paso 5](capturas-gonzalez/a21-teclado-5.png) |
| 6 | En el tablero, llegar a «Analizar código» y analizar | Sí | Sí | Llega a «Listo» |
| 7 | Llegar a un hallazgo de la tabla y abrirlo | Sí | Sí | Se abre el detalle |
| 8 | En el detalle, llegar a «Explicar con IA» (sin activarlo, para no gastar consulta) | Sí | Sí | ![paso 8](capturas-gonzalez/a21-teclado-8.png) |

**Resultado: 8 de 8 pasos se alcanzan con el teclado y en los 8 se ve el foco.** En las capturas el foco se ve como el
anillo alrededor de «Analizar código» (paso 5) y de «Explicar con IA» (paso 8).

## Qué hice, con mis palabras

Medí con Lighthouse cuatro pantallas de Sentinels: el inicio, la lista de proyectos, la página de un proyecto y el tablero. Tres ya tenían 100 y el tablero tenía 98, porque le faltaba la etiqueta `<main>` que le dice al lector de pantalla dónde está el contenido principal. Se corrigió eso y volví a medir: las cuatro dieron 100. Después recorrí con puro teclado el flujo de subir, analizar y abrir un hallazgo, y en los 8 pasos llegué con Tab y se veía dónde estaba el foco.
