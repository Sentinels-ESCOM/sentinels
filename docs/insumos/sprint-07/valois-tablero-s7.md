# Insumo SP7-A18 — Hallazgos de optimización en el tablero

**Responsable:** Juan José Valois (Plataforma)
**Fecha:** Sábado 7 de noviembre de 2026
**Carga:** M
**Rama:** `feat/plataforma/tablero-optimizacion` (sale de `develop` en `18e622e`)
**Archivos entregados:**
- `web/src/lib/tipos-problema.ts` (tercer tipo de problema «Optimización»)
- `web/src/lib/tipos-hallazgo.ts` (el campo `eje` admite las grafías de optimización del contrato v0.7)
- `web/src/lib/tipos-problema.test.ts` (pruebas del tipo nuevo)
- `web/src/lib/tablero.test.ts` (pruebas del filtro y de los conteos con optimización)
- `docs/insumos/sprint-07/valois-tablero-s7.md` (este informe)
- `docs/insumos/sprint-07/A-18.1.jpg` (captura de las pruebas de A18.1)
- `docs/insumos/sprint-07/A-18.1.2.jpg` (captura de la suite de vitest)

---

## 1. A18.1 — El tipo «Optimización» en la tira y en el filtro

### 1.1 Qué se hizo

- `TipoProblema` tiene un tercer valor, `optimizacion`, con la etiqueta «Optimización». La lista `TIPOS_PROBLEMA`
  pasa de dos a tres tipos.
- Un hallazgo es de optimización si la API manda `eje` con cualquiera de las tres grafías que admite el contrato v0.7
  (`optimización`, `optimizacion`, `Optimización`) o, si no manda `eje`, si su `rf` es **RF-18**. Antes un hallazgo de
  RF-18 caía en «Buenas prácticas». El `eje` de la API sigue mandando sobre el RF.
- `NOMBRE_RF` incluye «RF-18 Patrones ineficientes».
- La tira de tipos, el filtro del tablero (laptop y teléfono), la tarjeta «Por tipo de problema» del análisis y la etiqueta
  de cada renglón recorren `TIPOS_PROBLEMA` y `ETIQUETA_TIPO`, así que muestran el tipo nuevo sin tocar componentes. En
  teléfono la fila de tipos ya tiene desplazamiento horizontal propio, por lo que el tercer chip no desborda.
- Los conteos por tipo se siguen calculando sobre la misma lista que se muestra, así que coinciden con los renglones (RF-25).

### 1.2 Pruebas

Esperados escritos a mano a partir de listas fijas.

| Prueba | Qué comprueba |
|---|---|
| `tipoDe` — «RF-18 es optimización…» | RF-18 sin `eje` es optimización; las tres grafías de `eje` también; `eje: seguridad` manda sobre RF-18 |
| `nombreRf` | `RF-18` → «RF-18 Patrones ineficientes» |
| `contarPorTipo` | 8 hallazgos: 3 buenas prácticas, 3 seguridad, 2 optimización (RF-09 con `eje` y RF-18); suman 8 |
| `contarPorTipo([])` | Los tres tipos aparecen aunque estén en 0 |
| `filtrarHallazgos` con optimización | 6 hallazgos: optimización → a, c, e; baja + optimización → a, e; seguridad → b, f; buenas prácticas → d |
| Conteos = renglones (RF-25) | Cada conteo por tipo es igual a los renglones de su filtro y los tres suman la lista |

### 1.3 Comandos y resultados

| Comando (desde `web/`) | Antes | Después |
|---|---|---|
| `npm test` (vitest) | 143 pruebas, 18 archivos | **146 pruebas, 18 archivos, todas en verde** |
| `npm run lint` | sin errores | sin errores |
| `npx tsc --noEmit` | sin errores | sin errores |
| `npm run build` | — | **No se pudo completar en la computadora del autor**: falla al descargar IBM Plex Sans y IBM Plex Mono de Google Fonts (problema de red de Node en esa máquina; el cambio no toca fuentes). Se confirma con la CI del PR. |

Solo las pruebas de A18.1 (`npx vitest run src/lib/tipos-problema.test.ts src/lib/tablero.test.ts`):

![vitest: 2 archivos y 26 pruebas en verde](A-18.1.jpg)

Salida de `npm test -- --run` en la computadora del autor:

![vitest: 18 archivos y 146 pruebas en verde](A-18.1.2.jpg)

### 1.4 Prueba manual

Se analizó en local un archivo Python con patrones ineficientes, una función mal nombrada y un `eval`. El chip
«Optimización» aparece en la tira y en el filtro, y los filtros de «Buenas prácticas» y «Seguridad» siguen separando sus
hallazgos con los conteos correctos. El chip de optimización queda en 0 porque la API todavía no detecta RF-18 (ver §2).

---

## 2. A18.2 — Captura en Vercel con hallazgos de optimización

Tomadas el 8-nov en `sentinels-web-phi.vercel.app`, con el proyecto hecho del corpus de Mariana
(`api/tests/corpus/optimizacion/corpus-rf18-vercel.zip`, SP7-A24), analizado con el motor `0.1.0` que incluye RF-18
(SP7-A01).

**Qué se ve:** 12 hallazgos: 10 de Buenas prácticas, 0 de Seguridad y **2 de Optimización**
(`rf18_append_bucle.py:7`, regla `append-a-comprension`, y `rf18_concatenacion_bucle.py:7`, regla
`concatenacion-en-bucle`), los dos RF-18 «Patrones ineficientes». Con el filtro «Optimización» activo, la lista muestra
exactamente esos 2 («Mostrando 2 de 12»). La tarjeta «Por tipo de problema» dice lo mismo (RF-25).

**Por qué son 2 y no 4:** `rf18_range_len.py` y `rf18_in_lista_bucle.py` no salen porque el motor solo los marca en
casos más estrechos que los del corpus. `range(len(x))` cuenta solo si el índice se usa como `x[i]` (A01.1), e `in` solo
cuenta sobre una lista creada en el mismo archivo (A01.2). La prueba `api/tests/test_optimizacion_corpus.py` ya marca
esos dos casos como `xfail`, «regla pendiente con Mariana y Luis Fernando». No es un error del tablero: muestra lo que
devuelve la API. `limpio.py` no tiene hallazgos de optimización, como se esperaba.

Tablero con «Todos», modo claro:

![Tablero en Vercel, modo claro: 12 hallazgos, 2 de Optimización](a-18-2-todos-claro.jpg)

Filtro «Optimización» activo, modo claro:

![Filtro Optimización en Vercel, modo claro: 2 de 12](a-18-2-filtro-claro.jpg)

Tablero con «Todos», modo oscuro (con la tarjeta «Por tipo de problema»):

![Tablero en Vercel, modo oscuro: 12 hallazgos, 2 de Optimización](a-18-2-todos-oscuro.jpg)

Filtro «Optimización» activo, modo oscuro:

![Filtro Optimización en Vercel, modo oscuro: 2 de 12](a-18-2-filtro-oscuro.jpg)

---

## 3. Estado de la entrega

- [x] El tipo «Optimización» aparece en la tira de tipos y en el filtro del tablero (A18.1).
- [x] Los conteos por tipo coinciden con la lista (RF-25), con su prueba (A18.1).
- [x] 146 pruebas en verde, lint y tipos sin errores.
- [ ] `npm run build` confirmado en la CI del PR.
- [x] Capturas en Vercel en claro y en oscuro con el corpus de Mariana (A18.2): 2 de los 4 patrones, por la regla
  pendiente de A01.1 y A01.2.
