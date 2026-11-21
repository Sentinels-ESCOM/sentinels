# SP9-A22 · «Qué revisa» de la portada con reglas de negocio y requerimientos

- **Responsable:** Diego González Hernández (Plataforma)
- **Pedido:** profesora, 17-nov: las reglas de negocio no aparecían en «Qué revisa» (solo buenas prácticas, seguridad y
  optimización).
- **Rama:** `feat/plataforma/portada-reglas` · **Padre:** `a29d1a9` (develop, 20-nov)

| Sub | Estado | Evidencia |
|---|---|---|
| A22.1 | Hecha: cuarto eje «Reglas de negocio y requerimientos» en `web/src/components/sentinels/portada.tsx` | Sección 1 |
| A22.2 | Hecha: prueba (vitest) y 4 capturas en `localhost` (20-nov) | Secciones 2 y 3 |

## 1. El cambio (A22.1)

En la lista `EJES` de `portada.tsx` entra un cuarto eje:

| Eje | Texto |
|---|---|
| Reglas de negocio y requerimientos | Lee las reglas de negocio y los requerimientos funcionales que escribes en lenguaje natural, los ordena en una lista que tú revisas y, con IA, señala las líneas de tu código relacionadas con una regla. |

- **Por qué este texto es cierto:** procesar el contexto (RF-32) saca reglas, requerimientos y casos de uso del texto de
  la persona y ella acepta o quita cada uno antes de guardarlos; «Probar una regla» (SP6-A18) le pide a la IA los
  archivos y líneas relacionados con una regla. El texto no dice que el sistema garantice que el código cumple las reglas,
  porque no lo hace: las señala como sugerencia `[IA]`.
- **Ajuste de diseño mínimo:** el nombre del eje es más largo que los otros tres. La columna del eje tenía
  `whitespace-nowrap`; ahora solo en pantallas de 640 px o más (`sm:whitespace-nowrap`), para que en teléfono el nombre
  se parta en renglones en lugar de ensanchar la tabla. Colores y tipografía no cambian.

## 2. Pruebas y comandos (A22.2)

Corridos el 20-nov en la computadora de Diego (Windows 11, Node 20).

| Comando (desde `web/`) | Resultado |
|---|---|
| `vitest run src/components/sentinels/portada.test.tsx` | 2 de 2 pasan |
| `vitest run` (todo) | 433 de 433 pasan |
| `npm run lint` | 0 errores |
| `npm run build` | compila |
| `playwright test` (desbordamiento y estados) | 135 de 135 pasan |

`portada.test.tsx` comprueba que «Qué revisa» tiene exactamente los cuatro ejes en orden, que el cuarto lleva su texto
completo y que la sección no dice «garantiza», «asegura que» ni «verifica que tu código cumple».

## 3. Capturas (A22.2)

De la computadora de Diego (`localhost:3000`, con `npm run build` y `npm start`), porque el cambio todavía no está
desplegado. Cada una muestra la barra de direcciones y va sin editar.

| Captura | Qué muestra | Estado |
|---|---|---|
| `capturas-gonzalez/a22-computadora-claro.png` | «Qué revisa» con los cuatro ejes, 1366 px, claro | Tomada |
| `capturas-gonzalez/a22-computadora-oscuro.png` | Lo mismo en oscuro | Tomada |
| `capturas-gonzalez/a22-telefono-claro.png` | «Qué revisa» en 390 px, claro | Tomada |
| `capturas-gonzalez/a22-telefono-oscuro.png` | Lo mismo en oscuro | Tomada |

Tomadas el 20-nov entre las 20:46 y las 20:51 en Edge InPrivate, sin sesión (con sesión la portada redirige a
`/inicio`). El oscuro se emuló con «Emulate CSS prefers-color-scheme: dark» de las herramientas del navegador y el
teléfono con la barra de dispositivo a 390 px. En teléfono, «Reglas de negocio y requerimientos» se parte en tres
renglones y la tabla no se desborda.

| Computadora, claro | Teléfono, oscuro |
|---|---|
| ![computadora claro](capturas-gonzalez/a22-computadora-claro.png) | ![teléfono oscuro](capturas-gonzalez/a22-telefono-oscuro.png) |
| ![computadora oscuro](capturas-gonzalez/a22-computadora-oscuro.png) | ![teléfono claro](capturas-gonzalez/a22-telefono-claro.png) |

## Qué hice, con mis palabras

La profesora preguntó por qué en «Qué revisa» de la portada no aparecían las reglas de negocio. Agregué un cuarto renglón, «Reglas de negocio y requerimientos», que explica que Sentinels lee lo que escribes del negocio, lo ordena en una lista que tú revisas y con IA señala las líneas relacionadas. Cuidé que no prometiera algo que el sistema no hace, como garantizar que el código cumple las reglas. Lo revisé en computadora y en teléfono, en claro y en oscuro.
