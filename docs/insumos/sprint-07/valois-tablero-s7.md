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

**Pendiente: las capturas se toman hasta el despliegue de la web en Vercel.**

Por qué no se puede antes del corte (regla 8):

- La captura necesita que la API devuelva hallazgos de optimización. Eso lo hace el motor de RF-18 (SP7-A01), que al
  7-nov todavía no está en `develop` ni existe como rama en el repositorio. Sin él, el tipo «Optimización» aparece en
  el tablero, pero en 0.
- El corpus de Mariana (SP7-A24) está en `feat/documentacion/optimizacion` y todavía no se integra a `develop`.
- La web con este cambio todavía no está desplegada en Vercel.

Cuando estén el motor (A01), el corpus (A24) y el despliegue, aquí van:

- Captura en Vercel, **modo claro**, del tablero de un proyecto del corpus de Mariana con el filtro «Optimización»
  activo, con la barra de direcciones.
- La misma captura en **modo oscuro**.

---

## 3. Estado de la entrega

- [x] El tipo «Optimización» aparece en la tira de tipos y en el filtro del tablero (A18.1).
- [x] Los conteos por tipo coinciden con la lista (RF-25), con su prueba (A18.1).
- [x] 146 pruebas en verde, lint y tipos sin errores.
- [ ] `npm run build` confirmado en la CI del PR.
- [ ] Capturas en Vercel en claro y en oscuro (A18.2): hasta el despliegue, depende de A01 y A24.
