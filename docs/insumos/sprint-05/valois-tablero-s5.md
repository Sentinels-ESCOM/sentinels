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

Commit del código: `027e308` (`feat(web): conteo y filtro por tipo de problema, RF con nombre y mensaje en la lista`).

| Sub | Qué se hizo | Dónde |
|---|---|---|
| A05.2 | Conteo por tipo de problema (buenas prácticas · seguridad) y por RF con su nombre («RF-14 Inyección SQL») en la tarjeta «Por tipo de problema»; filtro «Todos · Buenas prácticas · Seguridad» con su número, combinable con el de severidad. Los conteos se calculan sobre la misma lista que se muestra (`contarPorTipo`), así que coinciden con los renglones (RF-25) | `web/src/lib/tipos-problema.ts` · `page.tsx` |
| A05.3 | La lista agrega las columnas «Tipo» (insignia y nombre del RF) y «Mensaje» | `page.tsx` |
| A05.4 | El mensaje se muestra tal como lo da la API: un secreto RF-15 llega ya enmascarado y la web no lo reconstruye. Solo tokens y componentes del sistema de diseño (`Badge`, `Card`, `Table`); cero `dark:` | `page.tsx` |

El tipo se toma de `eje` si la API lo manda y, si no, del `rf` (RF-07 a RF-12 buenas prácticas, RF-13 a RF-16
seguridad), porque `GET …/analisis/ultimo` todavía no devuelve `eje` (ver A05.1). Los nombres cortos de los RF salen
de los requerimientos del Sprint 1 y son los que debe usar el catálogo de SP5-A33.2.

### Prueba local (23-oct, `localhost:3000`, proyecto de prueba con `automatas.py`)

Antes de que se integre el motor de seguridad: 25 hallazgos = 25 de buenas prácticas + 0 de seguridad; por RF,
RF-08 (2) + RF-09 (16) + RF-10 (7) = 25; por severidad, 7 media + 18 baja = 25. Esta prueba no sustituye las capturas
en Vercel.

### Comprobaciones

Corridas el 24-oct sobre la rama ya al día con `develop` (merge `dfa5834`: incluye el motor de seguridad de SP5-A01,
el encabezado de SP5-A37 y la pantalla de proyecto ajeno de SP5-A17, sin conflictos). La rama se integró en el PR #223.

`npx vitest run` (desde `web/`): 9 archivos, **54 de 54 pruebas pasan**, 6 de ellas nuevas en
`src/lib/tipos-problema.test.ts` (tipo deducido del RF, `eje` en sus dos grafías, nombre del RF y conteo por tipo y
por RF con esperados escritos a mano).

`npm run lint` (desde `web/`): `eslint .` sin errores ni advertencias.

Los dos `grep` del sistema de diseño (desde la raíz): **0 líneas** cada uno.

```text
grep -rnE "(zinc|slate|cyan|indigo|violet|emerald|amber)-[0-9]{2,3}" web/src            -> 0
grep -rnE "(^|[[:space:]\"'\`])dark:[a-z]" web/src --include=*.tsx --include=*.ts      -> 0
```

`npm run build` (desde `web/`):

```text
   ▲ Next.js 15.5.27 (Turbopack)
 ✓ Compiled successfully in 18.3s
 ✓ Linting and checking validity of types
 ✓ Collecting page data
 ✓ Generating static pages (13/13)
 ✓ Collecting build traces
 ✓ Finalizing page optimization

Route (app)                         Size  First Load JS
├ ƒ /proyectos/[id]/analisis     6.87 kB         259 kB
```

### Prueba en lo desplegado (25-oct, `sentinels-web-phi.vercel.app`)

Proyecto de prueba con dos archivos: `MT/Automatas.py` (código real de una materia, solo buenas prácticas) y
`MT/prueba_seguridad_s5.py` (defectos de seguridad sembrados a propósito, con secretos inventados; se analiza como
texto y nunca se ejecuta). Un solo análisis con el motor 0.1.0, 21 reglas evaluadas.

**Los conteos coinciden con la lista (RF-25):**

| Agrupación | Conteo | Suma |
|---|---|---|
| Por tipo | Buenas prácticas 59 · Seguridad 17 | 59 + 17 = **76** |
| Por severidad | Crítica 8 · Alta 9 · Media 22 · Baja 37 | 8 + 9 + 22 + 37 = **76** |
| Buenas prácticas por RF | RF-07 Nombres PEP 8: 1 · RF-08 Docstrings faltantes: 12 · RF-09 Formato: 24 · RF-10 Complejidad excesiva: 7 · RF-11 Código muerto y duplicado: 15 | 1 + 12 + 24 + 7 + 15 = **59** |
| Seguridad por RF | RF-13 Inyección de código: 4 · RF-14 Inyección SQL: 4 · RF-15 Secretos en el código: 5 · RF-16 Deserialización y funciones inseguras: 4 | 4 + 4 + 5 + 4 = **17** |
| Renglones de la lista | «Todos» 76 · filtro «Buenas prácticas» 59 · filtro «Seguridad» 17 | igual a cada conteo |

RF-12 no aparece porque ninguno de los dos archivos tiene `except:` sin tipo ni `except Exception: pass`.

Toda la seguridad sale crítica o alta (RN-02): las 8 críticas son RF-13 y RF-14 y las 9 altas son RF-15 y RF-16
(8 + 9 = 17). Con el filtro «Seguridad» y las severidades «Crítica» y «Alta» activas la lista sigue en 17 (captura 6).

RF-15 tiene 5 hallazgos y no 3 porque el token de GitHub y la llave de AWS los detectan dos reglas cada uno: por su
formato (`token-github`, `llave-aws`) y por su entropía (`cadena-al-azar`); el quinto es `password-literal`. Es
comportamiento del motor (SP5-A02), no del tablero. Los cinco mensajes muestran el secreto enmascarado
(`ghp_****…sT`, `AKIA****…YZ`, `Supe****…6!`): el valor completo no aparece en ninguna captura.

**Por regla** (tarjeta «Por regla», 24 reglas con al menos un hallazgo):

| Regla | Hallazgos | Regla | Hallazgos |
|---|---|---|---|
| ruff E501 | 23 | regla propia codigo-muerto | 15 |
| ruff D102 | 6 | regla propia sql-armado-execute | 4 |
| regla propia funcion-larga | 3 | regla propia complejidad-ciclomatica | 3 |
| ruff D100 | 2 | ruff D101 | 2 |
| ruff D103 | 2 | regla propia cadena-al-azar | 2 |
| ruff F401 | 1 | regla propia llave-aws | 1 |
| regla propia token-github | 1 | regla propia password-literal | 1 |
| regla propia eval-dato-externo | 1 | regla propia exec-dato-externo | 1 |
| regla propia random-para-token | 1 | regla propia constante-minuscula | 1 |
| regla propia pickle-dato-externo | 1 | regla propia anidamiento-excesivo | 1 |
| regla propia yaml-load-sin-loader | 1 | regla propia hash-debil-contrasena | 1 |
| regla propia os-system-dato-externo | 1 | regla propia subprocess-shell-dato-externo | 1 |

Suma por regla: 23 + 15 + 6 + 4 + 3 + 3 + 2 + 2 + 2 + 2 + 14 × 1 = **76**.

### Capturas en Vercel

| # | Captura | Qué muestra | Sub |
|---|---|---|---|
| 1 | ![Tablero completo](valois-tablero-s5-1.jpg) | Filtro «Todos»: 76 hallazgos, conteo por tipo (59 · 17) y la tarjeta «Por tipo de problema» con cada RF y su nombre; columnas Tipo y Mensaje; dirección de Vercel visible | A05.2 |
| 2 | ![Filtro Seguridad](valois-tablero-s5-2.jpg) | Filtro «Seguridad»: «Hallazgos (17)», igual al conteo de seguridad; solo renglones RF-13 a RF-16 | A05.2 |
| 3 | ![Filtro Buenas prácticas](valois-tablero-s5-3.jpg) | Filtro «Buenas prácticas»: «Hallazgos (59)», igual al conteo; la tarjeta «Por tipo de problema» con el número de cada RF (59 y 17) | A05.2 |
| 4 | ![Columnas Tipo y Mensaje](valois-tablero-s5-4.jpg) | Acercamiento a la lista: cada renglón con su tipo, el nombre del RF y el mensaje del hallazgo | A05.3 |
| 5 | ![Secreto enmascarado](valois-tablero-s5-5.jpg) | Hallazgos RF-15 con el secreto enmascarado en la lista y en el detalle (`ghp_****…sT`) | A05.4 |
| 6 | ![Crítica y alta](valois-tablero-s5-6.jpg) | Filtro «Seguridad» con «Crítica» y «Alta» activas: 17 renglones, RF-13 y RF-14 en crítica, RF-15 y RF-16 en alta | A05.4 |
| 7 | ![Modo oscuro](valois-tablero-s5-7.jpg) | La misma pantalla en modo oscuro, solo con tokens (cero `dark:`) | A05.4 |

**Observación de las capturas:** con la ventana a ancho completo, la tabla empuja la columna derecha y los números
de las tarjetas «Por tipo de problema» y «Por regla» quedan fuera de la vista (capturas 1, 2 y 7); con la ventana
un poco más angosta se ven completos (captura 3). Queda como ajuste de diseño para el siguiente sprint; no cambia
ningún conteo.

## No incluido

El detalle del hallazgo y la corrección (SP5-A08, Jorge) y exportar el reporte (Sprint 9).
