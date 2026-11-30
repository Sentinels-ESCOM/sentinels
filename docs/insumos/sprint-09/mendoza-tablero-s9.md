# SP9-A01 · Tablero completo del análisis (RF-25)

**Responsable:** Jorge Samuel Mendoza Domínguez · **Rama:** `feat/plataforma/tablero-completo`  
**SHA padre:** 2a02667 · **SHA de entrega:** b4d9ec4  
**PR:** #337 · **CI:** verde

Las 13 capturas son de **localhost**, tomadas en la rama `feat/plataforma/tablero-completo`, con un proyecto de prueba que contiene defectos intencionales. Las imágenes se conservan sin editar.

## A01.1 · Filtros combinables en la URL

**Parámetros que usa el tablero en la URL:**

| Nombre exacto | Qué filtro controla | Valores válidos | Separador si admite varios | Valor por defecto |
|---|---|---|---|---|
| `eje` | Filtra por eje del hallazgo. | `buenas-practicas`, `seguridad`, `optimizacion`; cualquier otro valor se ignora. | No admite varios valores. | Sin parámetro: todos los ejes (`null`). |
| `severidad` | Filtra por severidad; conserva hallazgos de cualquiera de las severidades seleccionadas. | `critica`, `alta`, `media`, `baja`; se descartan valores no válidos. | Coma (`,`), por ejemplo `critica,alta`. | Sin parámetro o sin valores válidos: todas las severidades (`[]`). |
| `archivo` | Filtra por archivo. | Un valor exacto de `hallazgo.archivo` presente en el análisis; un valor que no exista se ignora. | No admite varios valores. | Sin parámetro: todos los archivos (`null`). |
| `regla` | Filtra por regla. | Un valor exacto de `hallazgo.regla` presente en el análisis; un valor que no exista se ignora. | No admite varios valores. | Sin parámetro: todas las reglas (`null`). |
| `q` | Busca texto en el mensaje o el archivo del hallazgo. | Cualquier texto; la búsqueda se recorta y normaliza para comparar. | No admite varios valores. | Sin parámetro: texto vacío (`""`). |
| `orden` | Determina el orden de los hallazgos. | `severidad`, `archivo`, `linea`; cualquier otro valor vuelve al valor por defecto. | No admite varios valores. | `severidad`. |

- **Resultado:** Evidencia documentada.
- **Validación automatizada:** Validaciones documentadas. Comandos desde `web/`: `npm run lint`, `npm test` y `npm run build`.
- **Evidencia:**
  - [x] Filtros combinados en tema claro.

    ![Filtros combinados en tema claro](capturas-a01/01-filtros-combinados-claro-1366-localhost.png)

    Qué muestra: filtros de eje, severidad, archivo y regla combinados en la URL, con la dirección de localhost visible.

  - [x] Filtros combinados en tema oscuro.

    ![Filtros combinados en tema oscuro](capturas-a01/02-filtros-combinados-oscuro-1366-localhost.png)

    Qué muestra: los mismos filtros combinados en tema oscuro y la dirección de localhost visible.

  - [x] Recarga con filtros conservados; la captura 13 también documenta la carga de la URL filtrada en una pestaña nueva.

    ![URL con filtros cargada en una pestaña nueva](capturas-a01/13-url-con-filtros-carga-aplicada-claro-1366-localhost.png)

    Qué muestra: una URL de localhost con filtros que carga con esos filtros aplicados en una pestaña nueva.

## A01.2 · Búsqueda y orden

- **Resultado:** Evidencia documentada.
- **Validación automatizada:** PENDIENTE; no se ejecutó. Comandos desde `web/`: `npm run lint`, `npm test` y `npm run build`.
- **Evidencia:**
  - [x] Búsqueda aplicada y orden visible en tema claro.

    ![Búsqueda y orden en tema claro](capturas-a01/03-busqueda-y-orden-claro-1366-localhost.png)

    Qué muestra: la búsqueda y el orden seleccionados, con sus parámetros `q` y `orden` en la URL de localhost.

  - [x] Búsqueda aplicada y orden visible en tema oscuro.

    ![Búsqueda y orden en tema oscuro](capturas-a01/04-busqueda-y-orden-oscuro-1366-localhost.png)

    Qué muestra: la búsqueda y el orden en tema oscuro, con `q` y `orden` visibles en la URL de localhost.

## A01.3 · Conteos y cero resultados

- **Semántica:** todos los conteos de la tira se calculan sobre la lista ya filtrada, incluida la búsqueda; deben sumar el número de resultados mostrados.
- **Resultado:** Evidencia documentada.
- **Validación automatizada:** PENDIENTE; no se ejecutó. Comandos desde `web/`: `npm run lint`, `npm test` y `npm run build`.
- **Evidencia:**
  - [x] Conteos coincidentes con «Mostrando N de total».

    ![Conteos coincidentes](capturas-a01/05-conteos-coinciden-claro-1366-localhost.png)

    Qué muestra: los conteos de la tira coinciden con la cantidad de resultados mostrados en localhost.

  - [x] Cero resultados con aviso y opción «Quitar filtros».

    ![Cero resultados](capturas-a01/06-cero-resultados-claro-1366-localhost.png)

    Qué muestra: el estado vacío, el aviso de cero resultados y la opción «Quitar filtros» en localhost.

  - [x] «Quitar filtros» conserva el orden.

    ![Quitar filtros conserva el orden](capturas-a01/07-quitar-filtros-conserva-orden-claro-1366-localhost.png)

    Qué muestra: los filtros se quitan y el orden seleccionado permanece.

## A01.4 · Teclado y desbordamiento

- **Resultado:** Evidencia documentada.
- **Validación automatizada:** resultados registrados en «Validación de la entrega».
- **Prueba de orden:** el spec de Playwright selecciona opciones mediante `selectOption`; no comprueba el cambio de orden solo con teclado. Confirmación de la prueba manual con teclado: PENDIENTE.
- **Evidencia:**
  - [ ] Confirmación manual del cambio de orden solo con teclado: PENDIENTE.

    ![Foco de teclado visible](capturas-a01/08-foco-teclado-claro-1366-localhost.png)

    Qué muestra: el foco visible al usar el teclado en localhost; esta captura no confirma el cambio de orden solo con teclado.

  - [x] Datos largos a 390 px, tema claro.

    ![Datos largos a 390 px en tema claro](capturas-a01/09-datos-largos-claro-390-localhost.png)

    Qué muestra: la vista estrecha de 390 px con datos largos en tema claro.

  - [x] Datos largos a 390 px, tema oscuro.

    ![Datos largos a 390 px en tema oscuro](capturas-a01/10-datos-largos-oscuro-390-localhost.png)

    Qué muestra: la vista estrecha de 390 px con datos largos en tema oscuro.

  - [x] Datos largos a 1366 px, tema claro.

    ![Datos largos a 1366 px en tema claro](capturas-a01/11-datos-largos-claro-1366-localhost.png)

    Qué muestra: la vista de 1366 px con datos largos en tema claro.

  - [x] Datos largos a 1366 px, tema oscuro.

    ![Datos largos a 1366 px en tema oscuro](capturas-a01/12-datos-largos-oscuro-1366-localhost.png)

    Qué muestra: la vista de 1366 px con datos largos en tema oscuro.

  - [x] URL con filtros cargada en una pestaña nueva.

    ![URL con filtros cargada en una pestaña nueva](capturas-a01/13-url-con-filtros-carga-aplicada-claro-1366-localhost.png)

    Qué muestra: la URL filtrada de localhost abierta en una pestaña nueva y los filtros aplicados.

## Validación de la entrega

Entorno reportado: macOS · CST · 2026-11-19 · Next.js 15.5.27 con Turbopack · Vitest v3.2.7.

- `npm run lint` (desde `web/`) · 19:10:33 CST · `eslint .` terminó sin errores ni avisos.
- `npm test` (desde `web/`) · 19:10:40 CST · Test Files 39 passed (39); Tests 404 passed (404); duración 1.38 s. Incluye `tablero.test.ts` con 26 pruebas.
- `npm run build` (desde `web/`) · 19:10:49 CST · Compiled successfully in 2.0s; Generating static pages 15/15; `/proyectos/[id]/analisis` pesa 22.8 kB.
- `npm run contraste` (desde `web/`) · 19:10:58 CST · Aprobados: 166 · Reprobados: 0 · Saltados (no cuentan como aprobados): 20.
- `npx playwright test tests/desbordamiento` (desde `web/`) · 19:11:19 CST · 141 passed (1.4 m), incluidos 6 de `tablero.spec.ts` (filtros sin desbordamiento a 390 y 1366 px en claro y oscuro, teclado con URL y escritura rápida). Se ejecutó sobre un build hecho con `NEXT_PUBLIC_SUPABASE_URL=http://localhost:54321`, `NEXT_PUBLIC_SUPABASE_ANON_KEY=anon-key-mock-para-prueba-sin-desbordamiento` y `NEXT_PUBLIC_API_URL=http://localhost:8000`, porque `playwright.config.ts` solo ejecuta `npm run start` y `NEXT_PUBLIC_*` se fija en el build. Después se reconstruyó el build normal.
- **SHA padre:** 2a02667 (obtenido con `git merge-base origin/develop HEAD`).
- **SHA de entrega:** b4d9ec4.
- **PR:** #337.
- **CI:** verde.
