# SP8-A15 · Vista de los tiempos antes y después (RF-20)

- **Responsable:** Juan José Valois Domínguez (Plataforma) · carga C
- **Rama:** `feat/plataforma/tiempos`, creada desde `develop` en `446ebf5`
- **Fecha:** sábado 14-nov-2026
- **Diseño:** `design/pantallas/sp08/` §4 (`imagenes/tiempos.png`, `fuentes/estados-y-tiempos.html`), SP8-A10.2 de Luis
  Fernando
- **Contrato:** v0.8 de Jessica (SP8-A13, rama `feat/plataforma/contrato-v08`, todavía sin integrar a `develop`).
  `tiempos: {estado, original_ms, optimizada_ms, mejora_pct, corridas, motivo}` en cada alternativa; `null` si el
  hallazgo no es de optimización.

| Sub | Estado | Evidencia |
|---|---|---|
| A15.1 | ✓ en código y con la API simulada · ✗ falta la captura en Vercel, que depende de SP8-A07 | §1, §4 |
| A15.2 | ✓ «No medido» con su razón y ninguna cifra; una prueba de cada caso con la API simulada | §2 |
| A15.3 | ✗ pendiente: capturas en Vercel en claro y en oscuro (ver §4) | §4 |

---

## 1 · Qué se ve (A15.1)

Como en el diseño, solo en las alternativas que traen `tiempos` (las de optimización):

- **En la comparación**, una columna más, «Tiempo», entre «Pruebas ejecutadas» y «Líneas», con los anchos del diseño
  (20/17/24/16/8/15 %). Puede decir «75 % menos» (en `exito`), «18 % más lenta» (en `aviso`) o «No medido» (neutro). En
  teléfono, la tarjeta de cada alternativa agrega el mismo texto. Sin `tiempos` (otros ejes), la tabla queda igual que
  en el Sprint 7.
- **En «¿Por qué funciona?»**, debajo de las pruebas ejecutadas, la tarjeta «**Tiempos** · los midió Sentinels en el
  entorno aislado, no el modelo». Los casos:
  1. **Mejora:** franja `exito-suave` «75 % menos tiempo · 3.1 ms contra 12.4 ms». Debajo van las barras «Original»
     (`texto-terciario`) y «Esta alternativa» (`exito`), con anchos relativos a la más larga, y el pie «Mediana de **15
     corridas** con la misma entrada. Medido en el entorno aislado.».
  2. **Más lenta:** se muestra igual, con franja y barra en `aviso`: «No es más rápida: 18 % más lenta».
  3. **No medido sin entrada fija** y 4. **No medido sin entorno aislado:** «No medido» y el `motivo` que manda la API.
     No hay cifras ni barras: ni «0 ms» ni «—».

Archivos:

- `web/src/lib/tiempos.ts` (nuevo): tipo del contrato v0.8, `parsearTiempos`, los textos de la tarjeta y de la columna,
  el formato de ms (`es-MX`, un decimal) y el ancho de las barras.
- `web/src/components/sentinels/tiempos-alternativa.tsx` (nuevo): la tarjeta.
- `por-que-funciona.tsx`: la tarjeta debajo de la evidencia. `propuesta-correccion.tsx`: la columna «Tiempo».
- `web/src/lib/alternativas.ts`: tres líneas para leer `tiempos`. Si no viene o no cumple el contrato, la clave no se
  agrega: una respuesta v0.7 queda igual que antes y la alternativa no se pierde.

Solo se usan los tokens del sistema (`exito`, `exito-suave`, `aviso`, `aviso-suave`, `texto-terciario`, `borde`,
`superficie-suave`): cero colores escritos a mano y cero `dark:`. El modo oscuro sale de los tokens.

## 2 · «No medido» y reglas del contrato (A15.2)

- Con `estado: "no medido"` se muestra el `motivo` y **ningún número** (la prueba busca que no haya dígitos, ni «ms», ni
  «—», ni «Mediana», ni barras).
- Si llegan unos tiempos fuera del contrato, **no se muestran**. Pasa cuando: hay mejora sin `corridas` (o con
  `corridas` < 1); «no medido» trae alguna cifra (incluido 0) o no trae `motivo`; el estado es desconocido; o hay un
  tiempo negativo.
- `mejora_pct` lleva signo: positivo es más rápida y negativo es más lenta. Se redondea a entero (por debajo de 1 %, a
  un decimal).

### Pruebas (vitest, con la API simulada del contrato v0.8; esperados escritos a mano con los números del diseño)

- `web/src/lib/tiempos.test.ts` (14 casos): lectura de «medido» y «no medido», `null` o ausente, rechazo de mejora sin
  corridas, de «no medido» con cifras y de «no medido» sin motivo, de un estado desconocido y de un negativo; que una
  alternativa con tiempos inválidos se conserva sin ellos; los textos «75 % menos tiempo · 3.1 ms contra 12.4 ms» y «No
  es más rápida: 18 % más lenta»; los formatos (12.4 ms, 1,534.2 ms, 18 %, 0.4 %) y las barras (100/25 y 85/100, como en
  la imagen del diseño).
- `web/src/components/sentinels/tiempos-alternativa.test.tsx` (7 casos): los **cuatro casos del diseño** dibujados en
  «¿Por qué funciona?», sin tarjeta cuando no hay `tiempos`, la columna «Tiempo» con «75 % menos» y «No medido», y la
  tabla sin la columna en otros ejes.
- **Control rojo:** sin la tarjeta en `por-que-funciona.tsx` fallan los 4 casos (`4 failed | 3 passed`). Con ella,
  `7 passed`.
- **Prueba de desbordamiento:** las «alternativas largas» de `tests/desbordamiento/sin-desbordamiento.spec.ts` ahora
  traen `tiempos` con cifras grandes (123,456.7 ms) y un motivo largo. La prueba comprueba que la tarjeta se ve y que nada
  se desborda a 390 y 1366 px.

## 3 · Comandos y números

| Qué | Antes (`develop` 446ebf5) | Después (esta rama) |
|---|---|---|
| `npx vitest run` (web) | 30 archivos · 328 pasan | 32 archivos · 349 pasan |
| `npm run lint` | — | sin errores |
| `npx tsc --noEmit` | — | sin errores |
| `npx playwright test` (desbordamiento) | 42 pasan | 42 pasan, ahora con tiempos en «alternativas largas» |
| `pytest -q` (api, sin cambios) | 1062 pasan · 3 omitidas | igual |

- **Build:** igual que en A17, `npm run build` (Turbopack) no termina en esta computadora porque no descarga IBM Plex de
  Google Fonts. `npx next build` (mismo código y mismas variables de la CI) compila y genera las 15 páginas. La CI del PR
  corre el build oficial.
- Se revisó en local, con la API simulada, en claro y en oscuro, a 1366 y a 390 px, contra la imagen del diseño. Esas
  capturas no cuentan como evidencia de A15.3, que pide Vercel.

### Capturas de terminal (sábado 14-nov, esta rama)

Son salidas de la terminal y no reemplazan las capturas en Vercel de §4. El nombre de cada archivo es el de la captura,
no el de la subactividad.

- `A15.1.jpg`: las pruebas de la vista de tiempos. `tiempos.test.ts` (14) y `tiempos-alternativa.test.tsx` (7):
  2 archivos y 21 pruebas, todas pasan.

  ![Pruebas de la vista de tiempos: 21 pasan](A15.1.jpg)

- `A15.2.jpg`: el control rojo. Con `por-que-funciona.tsx` como está en `develop`, sin la tarjeta, fallan los 4 casos
  del diseño (`4 failed | 3 passed`). Después se regresó el archivo con `git checkout`.

  ![Control rojo: 4 fallan sin la tarjeta](A15.2.jpg)

- `A15.3.jpg`: la suite completa de la web, 32 archivos y 349 pruebas, todas pasan. En la captura también se ven
  `npm run lint` y `npx tsc --noEmit`; terminaron sin errores.

  ![Suite de la web: 349 pasan](A15.3.jpg)

- `A15.4.jpg`: la prueba de desbordamiento, 42 de 42 pasan. Las «alternativas largas» ya traen tiempos, a 390 y 1366
  px. El build se compiló con `npx next build` y con las variables `NEXT_PUBLIC_*` de la CI, que se ven en la captura.
  Con las de `.env.local` la prueba no sirve, porque apunta a la API real en lugar de la simulada.

  ![Desbordamiento: 42 pasan](A15.4.jpg)

## 4 · Lo que falta y por qué (A15.1 captura y A15.3)

- **La captura en Vercel depende de SP8-A07 (Sergio).** Hasta hoy, sábado 14-nov, no hay rama `feat/nucleo/tiempos` en
  GitHub y la API desplegada no manda `tiempos`. Sin eso, en Vercel la tarjeta y la columna no aparecen, y es lo correcto:
  la web nunca inventa un tiempo. Cuando A07 esté integrado y desplegado, se toman las capturas con la barra de
  direcciones: una alternativa de optimización con «No medido · El entorno aislado no está disponible» en Vercel (sin
  entorno aislado en el servidor) y, si los tiempos solo se miden en la computadora de Sergio, una captura de ahí con el
  caso medido.
- **El contrato v0.8 aún no está en `develop`.** La web copia la forma de `tiempos` de la rama de Jessica. Si la versión
  integrada cambia algún campo, se ajusta `lib/tiempos.ts`.
- **Componentes de estado de SP8-A08 (Jorge).** No hay rama `feat/plataforma/estados` en GitHub. La tarjeta no los
  necesita: «No medido» es un dato de la respuesta, no un error. El estado «Entorno aislado no disponible» como error de
  la API (`entorno_no_disponible`) es parte de A08.

## 5 · Preguntas abiertas para el equipo de diseño

1. **La entrada de la medición.** El diseño dice «con la misma entrada: una lista de 10 000 números», pero el contrato
   v0.8 no trae ningún campo que describa la entrada. Mientras tanto se muestra «con la misma entrada.» sin describirla.
2. **`mejora_pct` exactamente 0.** No está en el diseño. Provisionalmente se trata como «No es más rápida: tarda lo
   mismo» (en `aviso`), y en la columna dice «Igual».
3. **Una alternativa de optimización sin `tiempos`** (API sin A07). Hoy no se muestra nada. ¿Debe decir «No medido»
   aunque la API no lo mande?
4. **`motivo` cuando sí se midió.** El contrato lo permite (`string | null`). Si llega, se agrega al final del pie.

## 6 · Lo que no incluye

- Medir los tiempos (SP8-A07, Sergio). La web no ejecuta ni mide nada.
