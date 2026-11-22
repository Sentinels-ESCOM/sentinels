# SP9-A24 · Capturas en Vercel de los tiempos y de los arrastres

Juan José Valois Domínguez · Plataforma · carga S · rama `docs/plataforma/capturas-s8` (sale de
`develop` en `be54a76`) · 21-nov-2026

Faltaban las capturas en Vercel de dos entregas del Sprint 8 que ya están desplegadas:

- **SP8-A15.3** (`docs/insumos/sprint-08/valois-tiempos-s8.md`): la vista de tiempos de una
  alternativa de optimización (RF-20).
- **SP8-A17.3** (`docs/insumos/sprint-08/valois-arrastres-s8.md`): «ninguna recomendable»
  (AC-S7-03) y los conteos de «Optimización» (AC-S7-10).

| Sub | Se da por hecha cuando... | Estado | Evidencia |
|---|---|---|---|
| A24.1 | En Vercel, una alternativa de optimización con «no medido» y su razón (sin entorno aislado no hay tiempos), en claro y oscuro | **Parcial:** en oscuro sí; en claro no (ver §2) | §2 |
| A24.2 | En Vercel, los dos casos de SP8-A17: «ninguna recomendable» y los conteos de «Optimización» que coinciden con la lista | **Hecha** | §3 |

**No incluye:** medir tiempos. En Vercel no hay entorno aislado (Render no ejecuta Docker), así que
lo correcto es «No medido». Un tiempo en pantalla sería inventado.

---

## 1 · Antes de empezar

- **Dónde:** la web desplegada, `https://sentinels-web-phi.vercel.app`, con tu cuenta. Nada en
  localhost: si alguna captura sale de tu computadora, no cuenta para esta actividad.
- **Reglas de la captura (regla 11 de la guía):** se ve la barra de direcciones y no está editada,
  sin recortes ni texto agregado.
- **Claro y oscuro:** el cambio de tema de la barra de Sentinels. La misma pantalla, una captura en
  cada tema.
- **Cuota de IA:** se necesita **una sola** consulta («Proponer alternativas»). Esa misma consulta
  sirve para A24.1 y para el caso «ninguna recomendable» de A24.2. El conteo de «Optimización» no
  usa la IA. Revisa el contador de la barra antes de empezar.
- **Los zips ya están armados** en `C:\Users\juan_\OneDrive\Desktop\sentinels-sp9-capturas\`
  (fuera del repo):

| Zip | Qué trae | De dónde sale | Para qué |
|---|---|---|---|
| `f02_concatenacion_bucle.zip` | `original.py` y `test_original.py` | `api/tests/corpus/validacion/f02_concatenacion_bucle/` (Mariana, SP7-A23) | A24.1 y AC-S7-03 |
| `corpus-rf18-vercel.zip` | los 5 archivos del corpus | `api/tests/corpus/optimizacion/corpus-rf18-vercel.zip` (Mariana, SP7-A24.2) | AC-S7-10 |

  Como pide AC-S7-01, al zip de validación no van ni los `.diff` ni `esperado.json`.

**Esperados escritos antes de probar (regla 10).** Salen de los archivos del corpus, escritos a
mano por Mariana, y del análisis estático local del 21-nov, que solo lee el código y no lo ejecuta:

| Proyecto | Esperado |
|---|---|
| `f02_concatenacion_bucle` | Un hallazgo de **Optimización**, `regla propia concatenacion-en-bucle` (RF-18), en `original.py`, **línea 9** (`resultado += etiqueta + ","`). También sale un hallazgo de código muerto (RF-11) en la línea 4, que no se usa aquí. `esperado.json`: 2 alternativas razonables («generador en join» y «filter(None, etiquetas) en join»). |
| Alternativas de `rf18_concatenacion_bucle.py:7` en Vercel (o de f02, si se usa el respaldo) | Cada una tiene **«No medido»** en la columna «Tiempo». En «¿Por qué funciona?», la tarjeta «Tiempos» dice «No medido» y la razón que manda la API: **«entorno aislado apagado»** (`api/app/tiempos.py`, con `SANDBOX_ENABLED=false`). No hay ninguna cifra, «0 ms», «—» ni barras. La validación dice «no se pudo validar». **Ninguna** alternativa lleva «★ Recomendada», y está el aviso **«Ninguna alternativa se puede recomendar»**. |
| `corpus-rf18-vercel` | **4 de Optimización**, una por archivo de patrón: `rf18_concatenacion_bucle.py:7`, `rf18_range_len.py:6`, `rf18_in_lista_bucle.py:7` y `rf18_append_bucle.py:7` (`esperados.json`). **`limpio.py`: 0** de Optimización. En total, 14 hallazgos en el análisis estático local del Sprint 8 (`valois-arrastres-s8.md` §2). |

---

## 2 · A24.1 · «No medido» con su razón, en claro y oscuro

Pasos:

1. Usa el proyecto del corpus de optimización de §3, caso 2 (la guía pide AC-S7-03 con ese corpus).
   El de `f02_concatenacion_bucle.zip` queda solo como respaldo: su hallazgo de optimización está en
   la línea 9.
2. En el tablero, filtra por «Optimización» y abre `rf18_concatenacion_bucle.py:7` (concatenación
   de cadenas en un bucle). Cualquiera de los 4 hallazgos de optimización sirve, pero ese admite
   varias alternativas razonables («join» sobre una lista o sobre un generador).
3. Pulsa «Proponer alternativas» y espera.
4. **Captura 1:** la comparación de alternativas, donde se ve la columna «Tiempo» con «No medido».
5. Abre «¿Por qué funciona?» en una alternativa. **Captura 2:** la tarjeta «Tiempos» con «No medido»
   y su razón.
6. Cambia a oscuro y repite las capturas 1 y 2, sin pedir otra consulta.

Si no aparecen ni la columna «Tiempo» ni la tarjeta, la API desplegada no está mandando `tiempos`
(SP8-A07, Sergio). Eso no se arregla en la web, porque la web nunca inventa un tiempo. Captúralo
así y escríbelo en «Resultado».

**Resultado.** Vercel (`sentinels-web-phi.vercel.app`), 21-nov-2026 a las 19:04, en el proyecto del
corpus de optimización (análisis de las 18:47). El hallazgo fue `rf18_concatenacion_bucle.py:7`.
La alternativa la escribió `gemini-3.5-flash-lite`.

- La IA propuso **1 alternativa** (`" ".join(palabras)`), con la explicación «Por qué hay una sola»
  marcada [IA]. Con una sola alternativa la web no muestra la tabla de comparación, así que la
  columna «Tiempo» no aparece. La captura 1 no se pudo tomar, y es lo esperado con una alternativa.
- La tarjeta «**Tiempos** · los midió Sentinels en el entorno aislado, no el modelo» dice «**No
  medido** · entorno aislado apagado». No tiene cifras, ni «0 ms», ni «—», ni barras. **Coincide con
  el esperado.**
- Las pruebas ejecutadas dicen «No se pudo validar. El entorno aislado no está disponible en el
  servidor».
- **Modo claro: no se tomó.** Para ver de nuevo la alternativa en claro había que pedir otra
  consulta a la IA, y se decidió no gastarla. Solo queda la captura en oscuro.

![A24.1: «No medido · entorno aislado apagado», oscuro](capturas-valois-s8/a24-1-no-medido-oscuro.jpg)

---

## 3 · A24.2 · Los dos casos de SP8-A17

### Caso 1 · AC-S7-03 «Ninguna alternativa recomendable»

Usa las mismas alternativas de §2, sin otra consulta. En Vercel no hay entorno aislado, así que
ninguna puede decir «conserva». Por eso ninguna se recomienda (ADR-0011).

1. Revisa la validación de cada alternativa: «no se pudo validar».
2. Busca «★ Recomendada»: no debe estar en ninguna.
3. **Captura:** el aviso «Ninguna alternativa se puede recomendar» con las alternativas debajo.
4. Si el texto [IA] de alguna dice «la mejor opción», esa alternativa **sigue sin** la marca (RF-24).
   Anótalo.

### Caso 2 · AC-S7-10 conteos de «Optimización»

1. Crea el proyecto `Capturas S8 · Optimización`, sube `corpus-rf18-vercel.zip` y pulsa «Analizar
   código». No usa la IA.
2. **Captura:** el tablero sin filtro, con la tira de tipos («Optimización» con 4).
3. Filtra por «Optimización». **Captura:** la tira con **4**, «Mostrando 4 de N» y la lista con 4
   renglones, uno por archivo de patrón, en las líneas 7, 6, 7 y 7.
4. Comprueba que `limpio.py` no tiene ningún renglón de Optimización (con el filtro de archivo, si
   lo hay, o en la misma lista).

**Resultado.** Vercel, 21-nov-2026, en el mismo proyecto del corpus de optimización.

**Caso 1 · AC-S7-03 (19:01, oscuro): pasa.**

- Aparece el aviso «**Ninguna alternativa se puede recomendar**: La recomendada debe cumplir las
  tres revisiones y conservar el comportamiento con pruebas ejecutadas; esta no se pudo validar.
  Revisa los cambios con cuidado o corrige el hallazgo a mano.»
- La alternativa (`alt-1`) **no** lleva «★ Recomendada».
- Pasa las tres revisiones sin ejecutar (sintaxis, regla resuelta y sin hallazgos nuevos), pero la
  validación dice «No se pudo validar». Por eso no se recomienda (ADR-0011).
- El texto [IA] no la llama «la mejor».
- Diferencia con el esperado: salió 1 alternativa, no varias. El caso se cumple igual, porque la
  regla es la misma con una alternativa o con varias.

![A24.2 caso 1: «Ninguna alternativa se puede recomendar», oscuro](capturas-valois-s8/a24-2-ninguna-recomendable-oscuro.jpg)

**Caso 2 · AC-S7-10 (19:05 en oscuro, 19:06 en claro): pasa.**

- **Tira:** «14 Todos · 10 Buenas prácticas · 0 Seguridad · **4 Optimización**». Con el filtro
  «Optimización» dice «Mostrando **4** de 14».
- **Lista filtrada:** «1–4 de 4», con un renglón por archivo de patrón: `rf18_append_bucle.py:7`,
  `rf18_concatenacion_bucle.py:7`, `rf18_in_lista_bucle.py:7` y `rf18_range_len.py:6`. **Coinciden
  con la tira y con `esperados.json`.**
- **Panel «Por tipo de problema»:** Optimización 4 (RF-18 Patrones ineficientes 4).
- **`limpio.py`:** sin filtro solo tiene `limpio.py:4` y `limpio.py:10`, los dos de **Buenas
  prácticas** (código muerto). **0 de Optimización.**
- El total de 14 coincide con el análisis estático local del Sprint 8.

![A24.2 caso 2: tablero completo, 14 hallazgos, oscuro](capturas-valois-s8/a24-2-tablero-oscuro.jpg)

![A24.2 caso 2: filtro «Optimización», 4 de 14, claro](capturas-valois-s8/a24-2-optimizacion-claro.jpg)

---

## 4 · Lo que no incluye

- Medir tiempos (RF-20 medido, SP8-A07), ni en Vercel ni en local.
- Cambiar la regla de la recomendada (ADR-0011) o algo de la web o de la API: esta actividad solo
  agrega capturas.
- Cambiar `api/tests/corpus/`: los zips se armaron en el escritorio con copias de sus archivos.

## Qué hice, con mis palabras

<!-- 3 a 5 líneas escritas por Juan José, sin IA -->
Se hicieron las capturas en vercel sobre las alternativas propuestas por el modelo de IA en los hallazgos de optimización, el hallazgo en concreto admite varias alternativas, entonces sirve en el caso de "Ninguna recomendable", y al ser un conteo de optimizacion, al no estar el entorno aislado sale como "No medido".