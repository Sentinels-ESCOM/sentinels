# Insumo SP7-A17 — Sección «¿Por qué funciona?»

**Responsable:** Juan José Valois (Plataforma)
**Fecha:** Sábado 7 de noviembre de 2026
**Carga:** C
**Rama:** `feat/plataforma/por-que-funciona` (sale de `feat/plataforma/alternativas` en `c4e8882`, la rama de A16 de
Jorge, PR #291, porque la sección vive dentro de su vista)
**Diseño:** `design/pantallas/sp07/` (pantallas 1 a 4, columna derecha)

**Archivos entregados:**

- `web/src/components/sentinels/por-que-funciona.tsx` (la tarjeta de evidencia)
- `web/src/lib/por-que-funciona.ts` (textos, cifras y lista de pruebas; sin componentes)
- `web/src/components/sentinels/por-que-funciona.test.tsx` (pruebas de la sección dentro y fuera del panel)
- `web/src/lib/por-que-funciona.test.ts` (pruebas de la lógica)
- `web/src/components/sentinels/propuesta-correccion.tsx` (de A16: se monta la sección y el orden en teléfono)
- `web/src/lib/__fixtures__/alternativas.ts` (de A16: datos de «conserva», «rompe» y «sin entorno aislado», y los
  datos largos de la prueba de desbordamiento con archivo de pruebas y nombres largos)
- `docs/insumos/sprint-07/valois-por-que-funciona-s7.md` (este informe)
- `docs/insumos/sprint-07/A-17.jpg` (captura de `npm test` y `npm run lint`)
- `docs/insumos/sprint-07/a-17-1.jpg` (captura de `npm run build`)
- `docs/insumos/sprint-07/a-17-2.jpg` (captura de la prueba de desbordamiento)

---

## 1. A17.1 — La evidencia separada de la explicación del modelo

- En cada alternativa, la columna derecha es «¿Por qué funciona?»: una tarjeta **«Evidencia · lo comprobó Sentinels, no
  el modelo»** con dos partes, «1 · Revisión sin ejecutar» y «2 · Pruebas ejecutadas en el entorno aislado».
- Todo lo que muestra sale de `veredicto` y `validacion`. **Ningún texto del modelo entra en la tarjeta.** La explicación
  del modelo sigue en la columna izquierda, en su recuadro discontinuo con `[IA]` y «sin validar» (A16).
- En teléfono el orden es: el cambio, la evidencia y al final la explicación del modelo (diseño § Teléfono). En laptop la
  evidencia ocupa la columna derecha en las dos filas.
- Parte 1: los tres criterios de `veredicto.criterios`, con ícono de cumple / no cumple y su detalle. Si la API no manda
  criterios, se muestra el resumen del veredicto.

## 2. A17.2 — El resultado de la validación

- **Franja del resultado:** `exito-suave` «Conserva el comportamiento», `error-suave` «Rompe N pruebas» («Rompe 1 prueba»
  en singular) o neutra «No se pudo validar» con su razón.
- **Cifras:** «X de N pasan con el código original» y «X de N pasan con la corrección». Esta última va en `text-error`
  si es menor que N.
- **Lista de pruebas:** las rotas en `text-error` con ✕. Las que pasan llevan ✓ solo cuando se puede saber (ver §5).
- **Origen:** «Pruebas generadas por la IA: el proyecto no traía pruebas. Solo cuentan las que pasan con el código
  original.» o «Pruebas del proyecto. Solo cuentan las que pasan con el código original.».
- **Archivo de pruebas:** «Ver el archivo de pruebas (N pruebas)» en un `<details>` cerrado al inicio, que despliega el
  contenido en un `BloqueCodigo` con números de línea. El archivo **solo se lee como texto** para sacar los nombres
  `test_…`: nunca se importa ni se ejecuta (regla 4). Si la API manda solo el nombre del archivo, se muestra el nombre sin
  bloque.

## 3. A17.3 — Sin entorno aislado

- Con `motivo: "entorno aislado apagado"` (lo que manda hoy la API cuando `SANDBOX_ENABLED` no es `true`), la franja dice
  **«No se pudo validar — El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo.»**
  (texto del diseño, pantalla 3).
- Con «no se pudo validar» **no se muestra ningún número**, ni el archivo ni la lista, aunque la API mande cifras. Hay una
  prueba que comprueba que la parte 2 no tiene ni un dígito.
- Otro motivo (tiempo agotado, el diff no aplica, sin pruebas) se muestra tal cual, con mayúscula y punto.

## 4. Pruebas y comandos

Esperados escritos a mano a partir de los datos de `conservaYRompe` y `sinEntornoAislado` (3 pruebas; la alternativa 2
rompe dos).

| Prueba | Qué comprueba |
|---|---|
| Evidencia con sus dos partes | Título, «Evidencia · lo comprobó Sentinels, no el modelo», partes 1 y 2 |
| Criterios | Los tres criterios con su detalle |
| Sin texto del modelo | Ni `[IA]`, ni «sin validar», ni los tres textos de la explicación dentro de la tarjeta |
| Orden en el panel | El cambio antes que la evidencia y la evidencia antes que el recuadro `[IA]`; nada de la evidencia dentro de él |
| Conserva | Franja, «3 de 3» y «3 de 3», las tres pruebas en verde |
| Rompe | «Rompe 2 pruebas», «1 de 3 pasan con la corrección», las dos rotas marcadas y la que pasa marcada |
| Origen | La línea de las pruebas generadas por la IA |
| Archivo | `<details>` cerrado, «(3 pruebas)», el bloque con el contenido; con solo el nombre, sin bloque |
| Sin entorno aislado | El texto exacto de la franja y cero dígitos en la parte 2 |
| Cifras con «no se pudo validar» | No se muestran aunque la API las mande |
| Lógica (`por-que-funciona.test.ts`) | Títulos en singular y plural, motivos, nombre contra contenido, nombres `test_…` (incluidos métodos y `async`), la lista con y sin descartadas |

| Comando (desde `web/`) | Antes (rama de Jorge) | Después |
|---|---|---|
| `npm test` (vitest) | 207 pruebas, 20 archivos | **230 pruebas, 22 archivos, todas en verde** |
| `npm run lint` | sin errores | sin errores |
| `npx tsc --noEmit` | sin errores | sin errores |
| Colores crudos y `dark:` en `por-que-funciona.tsx` | — | ninguno (solo tokens) |
| `npm run build` | — | **Compila sin errores**: 16 rutas (captura abajo) |
| Prueba de desbordamiento (`npx playwright test`, 390/768/1366/1600 px) | — | **42 pruebas en verde**, incluidas «Alternativas largas» a 390 y 1366 px (captura abajo). Los datos largos ahora incluyen un archivo de pruebas con líneas largas y una alternativa que rompe pruebas de nombre largo. |

Salida de `npm test` y `npm run lint` en la computadora del autor:

![vitest: 22 archivos y 230 pruebas en verde; eslint sin errores](A-17.jpg)

Salida de `npm run build`:

![next build: compila las 16 rutas sin errores](a-17-1.jpg)

Salida de `npx playwright test` (prueba de desbordamiento):

![playwright: 42 pruebas sin desbordamiento en verde](a-17-2.jpg)

## 5. Diferencias con el diseño (preguntadas a Luis por escrito, regla 10)

El contrato v0.7 no trae cuántas pruebas se descartaron ni los nombres de las que pasaron. **Luis decidió (7-nov), y así
quedó implementado:**

1. **Dos cifras:** «pasan con el código original: n de total» y «pasan con la corrección: n de total». La tercera
   («descartadas: fallaba ya con el original») **no se muestra en este sprint**. En la validación de Mau (SP7-A12) `total`
   es igual a `pasan_original`, así que no hay de dónde sacarla.
2. **La lista de pruebas** sale de leer los nombres `def test_…` del archivo de pruebas, solo como texto, sin ejecutar
   nada. Se marcan con ✕ las que vienen en `rotas`. Las demás se marcan con ✓ **solo si** el número de nombres leídos es
   igual a `total` (así se sabe que no hubo descartadas). Si no coincide, se muestran solo las ✕ y ninguna lleva ✓. La
   marca «–» de descartada no se muestra.
3. **Con «No se pudo validar»** no va ninguna cifra ni lista, solo el motivo (como el diseño).
4. `pruebas.archivo` es «nombre o contenido» en el esquema. Si trae saltos de línea se toma como contenido y se puede
   desplegar; si es solo el nombre, se muestra el nombre y las ✕ que nombra la API.

**«Descartadas» y la lista completa de pruebas (✓ / ✕ / –) quedan para el Sprint 8, con el contrato v0.8 (Mau).**

Para Mau (no es de A17): en «rompe», `rotas` toma todas las pruebas que fallan con la corrección. Si alguna ya fallaba
con el original, también aparece como rota.

## 6. A17.4 — Capturas

**No se pudo capturar la sección en Vercel (regla 8).** El 8-nov, en `sentinels-web-phi.vercel.app`, con los dos
hallazgos RF-18 del proyecto del corpus de Mariana, «Proponer alternativas» respondió **503 «El servicio de IA no
respondió — El servicio externo respondió algo que no pudimos usar; lo demás sigue funcionando.»** en todos los intentos
(varios, con «Reintentar»). Sin una respuesta con alternativas no aparece «¿Por qué funciona?».

![Proponer alternativas en Vercel, modo oscuro: 503 en lugar de las alternativas](a-17-4-alternativas-503.jpg)

Lo que se ve sí es correcto: el error de la API dentro del diálogo, con «Reintentar», y el tablero sigue usable detrás
(A16.3).

**De dónde sale el 503 (para Luis, A11; no es de A17):** ese texto es `MENSAJE_RESPUESTA_INVALIDA` de
`api/app/rutas/alternativas.py`. Se manda cuando la respuesta armada no cumple `alternativas.schema.json`. En
`api/app/ia/service_alternativas.py` se descarta cada propuesta cuyo diff no se puede aplicar sobre el archivo
(«sin criterios»). Si se descartan todas, la lista queda vacía, y el esquema exige al menos una (`minItems: 1`). Lo más
probable es que el modelo esté mandando diffs que no aplican sobre estos archivos. El registro del servidor
(«Alternativas: N propuestas, … descartadas») lo confirmaría.

Falta, para cuando se corrija el 503:

- Captura en Vercel, en **claro** y en **oscuro**, de «¿Por qué funciona?» con «No se pudo validar — El entorno aislado
  no está disponible en el servidor…» y ninguna cifra, junto a `design/pantallas/sp07/imagenes/estados-alternativas.png`.
- Captura en la computadora de Sergio con el entorno aislado encendido: una alternativa que conserva y una que rompe.

Lo que sí está comprobado sin Vercel: las 230 pruebas (§4), entre ellas las de «no se pudo validar» sin ningún número,
el build y la prueba de desbordamiento con alternativas largas.

---

## 7. Estado de la entrega

- [x] Evidencia separada de la explicación del modelo, en laptop y en teléfono (A17.1).
- [x] Resultado, cifras de original y corrección, rotas con su nombre y archivo de pruebas desplegable (A17.2).
- [x] Sin entorno aislado: «No se pudo validar» con su razón y ningún número (A17.3).
- [x] 230 pruebas en verde, lint y tipos sin errores, sin colores crudos ni `dark:`.
- [x] `npm run build` sin errores (captura `a-17-1.jpg`).
- [x] Prueba de desbordamiento: 42 en verde (captura `a-17-2.jpg`).
- [x] Decisión de Luis sobre «descartadas» y la lista de pruebas aplicada (§5); lo completo queda para el Sprint 8 (v0.8).
- [ ] Capturas en claro y en oscuro de la sección (A17.4): **bloqueadas** por el 503 de alternativas en Vercel (§6);
  queda la captura del error como evidencia.
