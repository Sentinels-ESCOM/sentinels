# Entrega Sprint 07 — alternativas de corrección

- **Autor:** Jorge Samuel Mendoza Domínguez (Yorch)
- **Actividades:** SP7-A16 y SP7-A19
- **Rama:** `feat/plataforma/alternativas`
- **Fecha:** 7-nov-2026
- **PR:** [#291](https://github.com/luisfernandomtzg/sentinels/pull/291)

## Resumen por subactividad

| Subactividad | Resultado | Archivos principales |
|---|---|---|
| SP7-A16.1 | Implementada | `web/src/components/sentinels/propuesta-correccion.tsx`, `web/src/lib/alternativas.ts`, `web/src/components/sentinels/bloque-codigo.tsx` |
| SP7-A16.2 | Implementada | `web/src/components/sentinels/propuesta-correccion.tsx`, `web/src/lib/alternativas.ts` |
| SP7-A16.3 | Implementada | `web/src/components/sentinels/propuesta-correccion.tsx`, `web/src/lib/alternativas.ts` |
| SP7-A16.4 | Capturas de Vercel disponibles; descripciones en borrador por confirmar | `docs/insumos/sprint-07/mendoza-alternativas-s7.md` |
| SP7-A19.1 | Implementada | `web/src/components/sentinels/propuesta-correccion.test.tsx`, `web/src/lib/__fixtures__/alternativas.ts`, `web/src/lib/alternativas.test.ts` |
| SP7-A19.2 | Implementada y corrida: 42 pruebas pasaron | `web/tests/desbordamiento/sin-desbordamiento.spec.ts` |

## Verificación

Salidas locales del autor desde `web/`:

- `npm run lint` (`eslint .`): sin errores ni advertencias.
- `npm run build` (`next build --turbopack`): compiló correctamente, con validación de tipos y 14 páginas generadas.
- `npm test` (`vitest run`): **20 archivos y 210 pruebas pasaron**. Incluye `src/lib/alternativas.test.ts` (55 pruebas) y `src/components/sentinels/propuesta-correccion.test.tsx` (12 pruebas).
- `npx playwright test sin-desbordamiento`: **42 passed** (40 pruebas originales y 2 nuevas de A19.2).

## SP7-A19.1 — pruebas de la vista y del cliente

`web/src/components/sentinels/propuesta-correccion.test.tsx` verifica:

- una alternativa: razón, modelo, versión, etiqueta `[IA]`, estado sin validar, recomendación y ausencia de tabla;
- dos alternativas: contenido de comparación, explicaciones y marca de recomendación enviada por la API;
- tres alternativas: pestañas, diff y explicación de cada alternativa;
- el aviso solo cuando todas las alternativas tienen validación `rompe`;
- la franja «No se pudo validar» con su motivo por alternativa, sin el aviso;
- con una alternativa no recomendada por la revisión, ausencia de aviso y de estrella, y «Por qué hay una sola» en la caja `[IA]`;
- en una mezcla de una alternativa `rompe` y otra `no se pudo validar`, franja con motivo y ausencia del aviso;
- estados HTTP 403, 429 y 503, y error de API/red sin datos inventados.

`web/src/lib/alternativas.test.ts` verifica:

- parseo de fixtures válidas de una, dos y tres alternativas, y ninguna recomendable;
- rechazo de lista vacía, cuatro o más alternativas, IDs repetidos, varias recomendadas, campos obligatorios faltantes y respuestas/tipos inválidos;
- preservación del orden y de los valores `recomendada` enviados por la API, incluso cuando ninguna está recomendada;
- que el cliente envíe el POST a la ruta de alternativas con el hallazgo y cabeceras de autorización y JSON, y parsee la respuesta válida;
- mapeo de HTTP 403/429/503, error de red y preservación del mensaje `detail` en 403.

## SP7-A19.2 — desbordamiento

Comando corrido: `npx playwright test sin-desbordamiento`. Resultado: **42 passed** (40 originales de SP6-A11 y 2 nuevas de A19.2).

Las dos pruebas usan la cookie de sesión simulada. Solo en ellas, `page.route` intercepta el GET del análisis y entrega un análisis válido aislado; también intercepta el POST de alternativas y responde con la fixture `tresAlternativasLargas`. Así no se modifica el mock compartido que usan las 40 rutas originales.

Con el diálogo abierto, a **390 px** se comprueba que las tarjetas de alternativas sean visibles y sean tres, y que la tabla esté oculta. A **1366 px** se comprueba que la tabla esté visible y su contenedor tenga `overflow-x: auto`.

En ambos anchos, para cada una de las tres alternativas activa, se comprueba que haya un diff visible con `overflow-x: auto`; además se miden `scrollWidth` y `clientWidth` de `document.documentElement` y `body`, tanto con el diálogo abierto como tras cada cambio de alternativa. La prueba falla si alguno de esos anchos excede su ancho cliente.

## Notas honestas

- En `web/playwright.config.ts`, `webServer.command` cambió de `npm run start` a `npm run build && npm run start`. Next incrusta `NEXT_PUBLIC_*` en el bundle del navegador durante el build; sin esas variables la web lanzaba `Configura NEXT_PUBLIC_SUPABASE_URL...` al cargar `/analisis`. Costo: CI construye dos veces porque el workflow ya ejecuta `npm run build` antes de Playwright.
- El mock compartido de SP6-A11, `web/tests/desbordamiento/mock-servers.ts`, devuelve `estado: "sin_validar"` para sus hallazgos, mientras que la web espera `"detectado por regla"`. A19.2 usa un análisis válido aislado con `page.route`, sin alterar lo que miden las 40 pruebas originales.
- El parser web acepta `tokens` como cualquier número, incluidos decimales y negativos. El contrato `docs/insumos/sprint-07/toribio-api-v0-7.yaml` especifica entero con mínimo 0 u objeto; `api/app/ia/alternativas.schema.json` especifica entero u objeto, sin mínimo. Queda pendiente alinear/verificar esta discrepancia; no se corrigió.
- Aclaración de Luis implementada: «Por qué hay una sola» aparece siempre con una alternativa; el aviso de que ninguna conserva aparece solo si todas tienen validación `rompe`; cuando no se pudo validar, se muestra una franja gris con el motivo por alternativa y no el aviso; si la revisión no recomienda una alternativa, no hay aviso y solo falta la estrella. A11 ya está en `develop` y va en el despliegue de Vercel; allí no hay entorno aislado, por lo que la vista muestra «No se pudo validar» y ninguna alternativa recomendada.
- La validación de A12 no está integrada.
- La web no decide cuál alternativa es recomendable: solo muestra el valor que manda la API.
- `web/src/lib/correccion.ts` quedó sin uso tras sustituir la vista anterior.

## SP7-A16.4 — evidencias de Vercel

Las cuatro capturas solicitadas existen. La barra de direcciones se ve en cada una; se conservaron sin editar. Las descripciones siguientes son **borradores por confirmar**.

### 390 px — modo claro

![Captura de Vercel, modo claro, 390 px](evidencias-mendoza/alternativas-vercel-claro-390.png)

Diseño de estado: ![Estado «No se pudo validar»](../../../design/pantallas/sp07/imagenes/estados-alternativas.png). Diseño para el ancho: ![Alternativas en teléfono](../../../design/pantallas/sp07/imagenes/alternativas-telefono.png).

**Qué muestra:** borrador por confirmar — diálogo de una alternativa con «Por qué hay una sola», el diff y parte de la evidencia visibles.

### 390 px — modo oscuro

![Captura de Vercel, modo oscuro, 390 px](evidencias-mendoza/alternativas-vercel-oscuro-390.png)

Diseño de estado: ![Estado «No se pudo validar»](../../../design/pantallas/sp07/imagenes/estados-alternativas.png). Diseño para el ancho: ![Alternativas en teléfono](../../../design/pantallas/sp07/imagenes/alternativas-telefono.png).

**Qué muestra:** borrador por confirmar — dos tarjetas de alternativas, la primera seleccionada, y el inicio de su diff.

### 1366 px — modo claro

![Captura de Vercel, modo claro, 1366 px](evidencias-mendoza/alternativas-vercel-claro-1366.png)

Diseño de estado: ![Estado «No se pudo validar»](../../../design/pantallas/sp07/imagenes/estados-alternativas.png). Diseño para el ancho: ![Alternativas en laptop](../../../design/pantallas/sp07/imagenes/alternativas-laptop.png).

**Qué muestra:** borrador por confirmar — diálogo de una alternativa con la sección de validación «No se pudo validar».

### 1366 px — modo oscuro

![Captura de Vercel, modo oscuro, 1366 px](evidencias-mendoza/alternativas-vercel-oscuro-1366.png)

Diseño de estado: ![Estado «No se pudo validar»](../../../design/pantallas/sp07/imagenes/estados-alternativas.png). Diseño para el ancho: ![Alternativas en laptop](../../../design/pantallas/sp07/imagenes/alternativas-laptop.png).

**Qué muestra:** borrador por confirmar — tabla de comparación con dos alternativas y una alternativa activa, junto con su sección de validación «No se pudo validar».
