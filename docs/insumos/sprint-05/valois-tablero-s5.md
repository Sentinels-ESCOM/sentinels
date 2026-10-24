# SP5-A05 · Tablero por tipo de problema (arrastre de SP4-A04.1–.3)

Autor: Juan José Valois Domínguez · Rama: `feat/plataforma/tablero-por-tipo` · Pantalla: `/proyectos/[id]/analisis`
· Padre: `develop` en `c36959a`

## A05.1 · Cómo funciona el tablero desplegado (arrastre)

Las líneas citadas son las de `web/src/app/proyectos/[id]/analisis/page.tsx` en el commit `c36959a` (lo desplegado
antes de este sprint), para que la cita no se mueva con los cambios de A05.2 a A05.4. Del lado de la API se citan
`api/app/rutas/analisis.py` y `web/src/lib/api.ts` en el mismo commit.

### Qué recibe de la API

- `POST /proyectos/{id}/analisis` (`analisis.py:81-103`): lee los archivos analizables del proyecto, llama a
  `analizar(...)` del motor, valida cada hallazgo contra el esquema (`validar_hallazgo`, l. 95-96), calcula el resumen
  con `resumir` (l. 55-66: conteo por severidad, conteo por regla y la lista fija de reglas evaluadas) y lo guarda.
  Si no hay archivos de Python responde 422; si el motor falla, 503.
- `GET /proyectos/{id}/analisis/ultimo` (`analisis.py:106-116`): devuelve el último resumen más la lista de hallazgos;
  si no hay análisis responde 404 con «Este proyecto todavía no se ha analizado.» (l. 24 y 114).
- Toda llamada pasa por `apiJson` (`web/src/lib/api.ts`): agrega el token de Supabase de la sesión (l. 30-45) y, si la
  respuesta no es 2xx, lanza `ErrorApi` con el mensaje en español del servidor (l. 49-69). Nunca devuelve datos de
  ejemplo.

### La pantalla, parte por parte

| Parte | Líneas | Qué hace |
|---|---|---|
| Forma de los datos | 30-39 | `Analisis`: id, total, `por_severidad`, `por_regla`, `reglas_evaluadas`, versión del motor, fecha y `hallazgos` |
| Severidad a insignia | 41-46 | Traduce «crítica / alta / media / baja» de la API a la clave de `BadgeSeveridad` |
| Estados de la pantalla | 48-52 | Cuatro estados excluyentes: `cargando`, `sin-analisis`, `error` (con su mensaje) y `listo` (con el análisis) |
| Estado local | 58-62 | El estado anterior, si se está analizando, el error del botón, el filtro de severidad y el hallazgo abierto |
| Leer el último análisis | 64-78 | `cargar` pide `GET …/analisis/ultimo`. Si responde, pasa a `listo`; si es 404 con «analizado» en el mensaje, a `sin-analisis`; cualquier otro error (incluida la API apagada) pasa a `error` con el texto que dio `apiJson` |
| Carga al abrir | 80-82 | `useEffect` llama a `cargar` al montar la página y cuando cambia el id del proyecto |
| Botón «Analizar» | 84-96 y 129-137 | `analizar` marca `analizando`, limpia el error y el hallazgo abierto, hace `POST …/analisis` y al terminar vuelve a `cargar`. El botón se deshabilita, cambia a «Analizando…» y lleva `aria-busy` mientras trabaja (A04.1) |
| Filtro por severidad | 98-103 | `visibles` es la lista completa o solo los hallazgos cuya severidad está en el filtro |
| Conteos por severidad | 105-110 y 169-173 | Toma `por_severidad` de la API y lo pasa a `TiraConteo`, que pinta un botón por severidad con su número; al pulsarlo cambia el filtro (`onCambio={setFiltro}`). El resumen dice total, reglas evaluadas y versión del motor |
| Mensajes sin datos | 141-165 | Error al analizar, «Cargando el último análisis…», el error de lectura (API apagada) y la tarjeta vacía «Este proyecto todavía no se ha analizado.» (A04.3) |
| Lista de hallazgos | 176-225 | Tabla con archivo:línea, severidad (insignia), regla e instrumento con versión. El título dice cuántos renglones se ven; con un filtro sin resultados dice «Sin hallazgos con este filtro.» Cada renglón abre el detalle (A04.2) |
| Conteo por regla | 238-259 | Si no hay hallazgo abierto, muestra `por_regla` ordenado de mayor a menor (A04.2) |
| Detalle y explicación | 227-236 | Al abrir un hallazgo, en lugar del conteo por regla aparecen `DetalleHallazgo` y `ExplicacionHallazgo` (SP4-A11 de Jorge y SP4-A07 de Mauricio) |
| Reglas evaluadas | 264-274 | Un `details` plegable con la lista de `reglas_evaluadas`: lo que no aparece ahí no se evaluó (RN-06, A04.3) |

### Lo que le faltaba para el Sprint 5

- Solo agrupa por **severidad** y por **regla** (por ejemplo `ruff N802`); no dice de qué **tipo de problema** es cada
  hallazgo ni el nombre del RF. Es lo que observó la profesora el 20-oct.
- La lista no muestra el **mensaje** del hallazgo, aunque la API ya lo manda (campo `mensaje`).
- El subtítulo dice «Buenas prácticas RF-07 a RF-12» (l. 126): con el motor de seguridad deja de ser cierto.
- `GET …/analisis/ultimo` no devuelve el campo `eje`: el modelo `HallazgoGuardado` (`analisis.py:38-48`) no lo
  declara y la respuesta lo descarta. Por eso la web deduce el tipo a partir del `rf` (RF-07 a RF-12 buenas prácticas,
  RF-13 a RF-16 seguridad) y usa `eje` solo si algún día llega.

## A05.2 a A05.4

(Se completa con el código, las salidas de `npm run lint`, `npm run build`, los dos `grep` y las capturas en Vercel.)

## No incluido

El detalle del hallazgo y la corrección (SP5-A08, Jorge) y exportar el reporte (Sprint 9).
