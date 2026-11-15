# SP8-A18, A19 y A20 · Estados al subir y analizar, botones y servidor despertando

- **Responsable:** Diego González Hernández (Plataforma)
- **Diseño:** `design/pantallas/sp08/`, imagen 3 «Los estados en cada pantalla» (`imagenes/estados-en-pantallas.png`)
- **Depende de:** SP8-A08 (Jorge), rama `feat/plataforma/estados`, con los componentes `EstadoProcesando`,
  `EstadoError`, `EstadoServidorDespertando` y `resolverEstadoError`
- **Orden de integración:** `feat/plataforma/estados` (Jorge) → `feat/plataforma/servidor-dormido-todo` (A20) →
  `feat/plataforma/estados-subir` (A18 y A19). La rama de A18 está construida encima de la de A20 porque las dos tocan
  la página del proyecto y el tablero; en ese orden se integran sin conflictos.
- **Entrega:** fuera de fecha. El corte era el sábado 14-nov a las 20:00 y el código se subió el domingo 15-nov.

| Sub | Estado | Evidencia |
|---|---|---|
| A18.1 | Hecha en código: etapas al subir (zip, URL de GitHub, pegado) y al analizar | Sección 1 |
| A18.2 | Hecha: error por `codigo` con «Reintentar»; pruebas con la API simulada lenta y con error | Secciones 1 y 4 |
| A18.3 | Pendiente: capturas en Vercel de cada etapa, en claro y en oscuro (después del despliegue) | Sección 5 |
| A19.1 | Hecha en código: «Analizar código», «Explicar con IA», «Proponer alternativas», «Generar resumen» | Sección 2 |
| A19.2 | «Antes» tomada (15-nov, antes del despliegue); «después» pendiente del despliegue | Sección 5 |
| A20.1 | Hecha en código: inicio, lista de proyectos, proyecto y detalle del hallazgo | Sección 3 |
| A20.2 | Hecha: una prueba de navegador por página con la API simulada lenta y sin respuesta | Sección 4 |
| A20.3 | Pendiente: captura en Vercel con el servidor dormido (después de 15 minutos sin uso) | Sección 5 |

## 1. Subir y analizar (SP8-A18)

**Subir** (`web/src/app/proyectos/[id]/page.tsx`, `web/src/lib/subida.ts`). Zip, URL pública de GitHub y código pegado
pasan por la misma función y muestran `EstadoProcesando` de A08:

- **Subiendo:** mientras el navegador envía el cuerpo de la petición.
- **Revisando el archivo:** desde que el navegador terminó de enviarlo hasta que la API responde.
- **Por qué no es un temporizador:** `fetch` no avisa cuándo terminó de enviar; `XMLHttpRequest` sí (`upload.onload`).
  Por eso la subida usa `XMLHttpRequest` con el mismo token y las mismas cabeceras que el resto de la API. No hay
  porcentaje: la API no lo da.
- Al terminar aparece el mensaje de éxito con un botón **«Analizar código»** que lleva al tablero.

**Analizar** (`web/src/app/proyectos/[id]/analisis/page.tsx`). Con «Analizar código», subir y revisar ya pasaron:

- **Analizando N archivos:** N son los archivos analizables reales, leídos de `GET /proyectos/{id}/archivos` antes de
  analizar. Si esa lectura falla, dice «Analizando los archivos», sin número.
- **Listo:** cuando el análisis terminó y el tablero se recargó.

**Errores (A18.2).**

- El texto sale del `codigo` de la API (lista cerrada de v0.8) con `EstadoError` de A08. El `mensaje` crudo de la API
  no se muestra cuando hay código (por ejemplo, `tiempo_agotado` dice «Tardó más de lo permitido y se detuvo…»).
- La etapa donde se cortó se queda a la vista, como pide el diseño.
- «Reintentar» repite la misma petición con los mismos datos; solo aparece en los códigos donde sirve (sin respuesta,
  `tiempo_agotado`, `error_interno`, `ia_no_responde`), según la tabla de Jorge.
- Las validaciones locales («Selecciona un archivo .zip…», «El código no puede estar vacío») siguen como estaban.

**Cambios pequeños fuera de las pantallas.**

- `web/src/lib/api.ts`: la URL de la API y el token de la sesión salen a `urlApi()` y `tokenDeSesion()` para que la
  subida por etapas los use; `apiFetch` hace lo mismo que antes.
- `EstadoProcesando` (A08) acepta `totalArchivos: null` para no inventar el número.

## 2. Los botones dicen lo que hacen (SP8-A19)

| Dónde | Antes | Después |
|---|---|---|
| Tablero, botón que analiza | «Analizar» / «Analizar de nuevo» | «Analizar código» |
| Lista de proyectos, enlace al tablero de un proyecto sin análisis | «Analizar» | «Analizar código» |
| Tras subir código | (no había) | «Analizar código» |
| Resumen | «Resumir con IA» | «Generar resumen» |
| Resumen ya generado, volver a pedirlo | «Analizar de nuevo» | «Generar resumen de nuevo» |
| Explicación | «Explicar con IA» | sin cambio |
| Alternativas | «Proponer alternativas» | sin cambio |

- Mientras esperan, los botones quedan **deshabilitados con el ícono girando** (`LoaderCircle`, sin giro con
  `prefers-reduced-motion`) y no desaparecen; también los de subir zip, GitHub y pegado.
- Las pruebas que buscaban «Resumir con IA» por su texto (`estados-ia.spec.ts` y `sin-desbordamiento.spec.ts`) se
  actualizaron a «Generar resumen».
- El enlace «Analizar» del inicio (`/inicio`, SP8-A31) no se cambió: así está en el diseño de Luis
  (`fuentes/navegacion-inicio-editor.html`).

## 3. El servidor despertando en todas las páginas (SP8-A20)

`esperarServidor` (`web/src/lib/servidor-dormido.ts`, SP7-A21) ya se usaba en el inicio y en la lista de proyectos.

| Página | Antes | Ahora |
|---|---|---|
| Inicio (`/inicio`) | Aviso como párrafo suelto | `EstadoServidorDespertando` de A08 |
| Lista de proyectos | Aviso de SP7-A21 | `EstadoServidorDespertando` de A08 |
| Proyecto (`/proyectos/{id}`) | «Comprobando el proyecto…» sin límite | Aviso a los 5 s; a los 90 s el error con «Reintentar» |
| Detalle del hallazgo (tablero) | Esqueleto sin límite; el error no tenía «Reintentar» | Aviso a los 5 s; a los 90 s el error con «Reintentar» |

En el tablero, el aviso solo sale en la primera carga: al recargar después de «Analizar código», la lista que ya se veía
no se esconde. El texto es el del diseño: «El servidor estaba en reposo y está despertando. Puede tardar hasta un
minuto; no cierres la página.» La decisión abierta 2 del diseño (cuánto dice que puede tardar) se queda en «hasta un
minuto» hasta tener la medición de A20.3.

## 4. Pruebas y comandos

Corridos el 15-nov en la computadora de Diego (Windows 11, Node 20 con `npx -p node@20`, Chromium de Playwright).

| Comando (desde `web/`) | Resultado en `feat/plataforma/estados-subir` |
|---|---|
| `npm run lint` | 0 errores |
| `tsc --noEmit` | 0 errores |
| `npm run build` | compila |
| `vitest run` | 360 de 360 pasan |
| `playwright test` (desbordamiento, estados de A08 y A16, A20 y A18) | 135 de 135 pasan |
| `grep` de colores crudos y `dark:` en lo agregado | 0 y 0 |

Pruebas nuevas:

- **`web/src/lib/subida.test.ts` (vitest, 4):** con una petición simulada, «Subiendo» y luego «Revisando el archivo»;
  el zip va como `FormData`; un error con `codigo` se conserva para elegir el texto; la API apagada se corta en
  «Subiendo» con el mensaje de sin conexión.
- **`web/tests/desbordamiento/estados-subir-analizar.spec.ts` (Playwright, 4):** subir con la API lenta (etapa en
  curso, botón visible y deshabilitado) y con `tiempo_agotado` («Reintentar» manda el mismo cuerpo; el texto crudo no
  sale); analizar con la API lenta («Analizando 2 archivos» con 2 de 3 archivos analizables y luego «Listo») y con 503
  sin código («Algo falló de nuestro lado…» con «Reintentar»).
- **`web/tests/desbordamiento/servidor-dormido-paginas.spec.ts` (Playwright, 8):** en inicio, lista, proyecto y detalle
  del hallazgo, con reloj simulado: el aviso no sale a los 4 s, sale a los 5 s y se quita al responder; sin respuesta,
  a los 90 s el error con «Reintentar», que vuelve a pedir y carga la página.
- **Control rojo (A20):** sin el cambio en la página del proyecto, sus 2 pruebas fallan; con el cambio, pasan.

Lo que las pruebas no cubren:

- En Playwright, `page.route` retiene la petición antes de que el navegador termine de enviarla, así que ahí no ocurre
  el paso de «Subiendo» a «Revisando el archivo»; la prueba acepta cualquiera de las dos. Ese paso lo cubre
  `subida.test.ts`.
- La CI de GitHub no se ha visto todavía para estas ramas; los resultados de arriba son locales.

## 5. Capturas

Cada captura muestra la barra de direcciones y va sin editar.

| Captura | Qué muestra | Sub | Estado |
|---|---|---|---|
| `capturas-gonzalez/a19-antes-lista.png` | Lista de proyectos antes del despliegue: «Analizar» en un proyecto sin análisis | A19.2 | Tomada |
| `capturas-gonzalez/a19-antes-tablero.png` | Tablero antes del despliegue: «Analizar de nuevo» y «Resumir con IA» | A19.2 | Tomada |
| `capturas-gonzalez/a19-despues-claro.png` | Los mismos botones después del despliegue | A19.2 | Pendiente |
| `capturas-gonzalez/a18-subiendo-claro.png` / `-oscuro.png` | Subir: etapa «Subiendo» o «Revisando el archivo» | A18.3 | Pendiente |
| `capturas-gonzalez/a18-analizando-claro.png` / `-oscuro.png` | Analizar: «Analizando N archivos» | A18.3 | Pendiente |
| `capturas-gonzalez/a18-listo-claro.png` / `-oscuro.png` | Analizar: «Listo» | A18.3 | Pendiente |
| `capturas-gonzalez/a18-error-claro.png` / `-oscuro.png` | Un error con «Reintentar» y la etapa donde se cortó | A18.3 | Pendiente |
| `capturas-gonzalez/a20-dormido.png` | Proyecto con el aviso del servidor despertando, con la hora, tras 15 minutos sin uso | A20.3 | Pendiente |

### 5.1 Antes del despliegue (A19.2, 15-nov, Vercel)

Tomadas el 15-nov antes de que se desplegaran las ramas de A18 a A20, con la cuenta de prueba del equipo (su correo es
el de esa cuenta, no uno personal).

| Pantalla | Qué se ve | Captura |
|---|---|---|
| Lista de proyectos | «Aceptación S3», sin análisis, con el botón **«Analizar»** | ![antes, lista](capturas-gonzalez/a19-antes-lista.png) |
| Tablero | «S8-23 · Contexto no relacionado»: **«Analizar de nuevo»** arriba a la derecha y **«Resumir con IA»** | ![antes, tablero](capturas-gonzalez/a19-antes-tablero.png) |
