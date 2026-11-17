# SP8-A17 · Arrastres de la vista: «ninguna recomendable» y conteos de «Optimización» (AC-S7-03 y AC-S7-10)

- **Responsable:** Juan José Valois Domínguez (Plataforma) · carga M
- **Rama:** `fix/plataforma/arrastres-s7`, creada desde `develop` en `446ebf5`
- **Fecha:** sábado 14-nov-2026
- **Escenarios:** `docs/insumos/sprint-07/santiago-illoldi-aceptacion-s7.md` (AC-S7-03 y AC-S7-10) y su ejecución en
  `santiago-illoldi-ejecucion-s7.md`
- **Corpus:** `api/tests/corpus/optimizacion/` (Mariana, SP7-A24.2), con `esperados.json` escrito a mano

| Sub | Estado | Evidencia |
|---|---|---|
| A17.1 | ✓ causa encontrada (web) y corregida con su prueba · el texto de un caso espera la confirmación de diseño | §1 |
| A17.2 | ✓ conteos comprobados con el corpus de Mariana, con su prueba | §2 |
| A17.3 | ✗ pendiente: las capturas en Vercel se toman después del despliegue del sábado 14-nov 22:00 | §3 |

---

## 1 · A17.1 · AC-S7-03 «Ninguna alternativa recomendable»

### Qué falló el 9-nov

AC-S7-03 pide que, cuando ninguna alternativa conserva el comportamiento, **ninguna** lleve «★ Recomendada» y
**aparezca el mensaje que dice por qué**. En las capturas de Francisco (`AC-S7-03-a` a `-e`, Vercel, 9-nov 11:30–11:52):

- ninguna alternativa llevaba «★ Recomendada»: esa parte se cumplía;
- todas decían «No se pudo validar» (en Vercel no hay entorno aislado);
- no aparecía ningún mensaje que explicara por qué no había recomendada. Con una sola alternativa (`AC-S7-03-a`) tampoco
  se veía la línea de la regla, porque la tabla de comparación no se muestra con una sola.

### Dónde estaba la causa: en la web, no en la API

- **API (correcta).** `api/app/ia/service_alternativas.py`, `elegir_recomendada()`, aplica ADR-0011: solo es candidata la
  alternativa con `veredicto.cumple == true` **y** `validacion.estado == "conserva"`. Con «no se pudo validar» en todas,
  regresa `None` y todas salen con `recomendada: false`. Así lo muestran las capturas. No hay nada que avisar a Luis
  Fernando sobre la API.
- **Web (la causa).** En `web/src/components/sentinels/propuesta-correccion.tsx`, el aviso «Ninguna alternativa conserva
  el comportamiento» solo salía con **dos o más alternativas y todas «rompe»**. La decisión N3 (S029-P4.1, 8-nov) quitó el
  aviso con «no se pudo validar» para no decir que «rompen» algo que no se probó. Lo hizo bien, pero no dejó otro mensaje.
  Por eso, en el único caso que se puede ver en Vercel, la pantalla no decía por qué faltaba la recomendada.

### Corrección

- `web/src/lib/sin-recomendada.ts` (nuevo): `razonSinRecomendada(alternativas)` decide el mensaje solo con lo que mandó
  la API, sin elegir otra recomendada (ADR-0011 no cambia):
  - si alguna es recomendada, no hay mensaje; tampoco si la API se contradice (una cumple y conserva pero no viene
    recomendada), para no inventar una razón;
  - **todas rompen** (una o varias): el título y el texto del diseño (`design/pantallas/sp07`, estado «Ninguna se puede
    recomendar»): «Ninguna alternativa conserva el comportamiento · Las N alternativas rompen al menos una prueba. Revisa
    los cambios con cuidado o corrige el hallazgo a mano.»;
  - **no se pudieron validar, o una mezcla**: «Ninguna alternativa se puede recomendar», con la regla y el motivo por
    alternativa. **Nunca dice «rompen»** si no rompieron (respeta N3).
- `propuesta-correccion.tsx`: el aviso usa esa función en el mismo lugar y con el mismo componente (`Alert estado="aviso"`,
  tokens del sistema; cero colores escritos a mano y cero `dark:`).

**Texto provisional (pendiente de diseño).** El diseño del Sprint 7 solo trae el texto para «todas rompen». Para «no se
pudo validar» se usa provisionalmente: título «Ninguna alternativa se puede recomendar» (el nombre del estado en el
diseño) y cuerpo «La recomendada debe cumplir las tres revisiones y conservar el comportamiento con pruebas ejecutadas;
ninguna de las 2 se pudo validar. Revisa los cambios con cuidado o corrige el hallazgo a mano.» Ese texto está en un solo
lugar (`TEXTOS_PROVISIONALES` y los textos de `razonSinRecomendada`) y se cambia ahí cuando el equipo de diseño lo
confirme.

### Pruebas

- `web/src/lib/sin-recomendada.test.ts` (nuevo, 9 casos con los textos esperados escritos a mano): recomendada presente,
  lista vacía, contradicción de la API, dos que rompen, una que rompe, **AC-S7-03 en Vercel (todas sin validar)**, una sin
  validar, mezcla de motivos y plurales.
- `web/src/components/sentinels/propuesta-correccion.test.tsx`: 2 casos nuevos de AC-S7-03 sobre el panel (dos sin
  validar y una sola sin validar): aparece el mensaje, no hay «★ Recomendada» y no dice «rompen». Las 14 pruebas que ya
  había, incluidas las de N3, siguen en verde.
- **Control rojo:** con `propuesta-correccion.tsx` de vuelta a como está en `develop`, fallan exactamente los 2 casos
  nuevos de AC-S7-03 (`2 failed | 14 passed`). Con la corrección, `16 passed`.

## 2 · A17.2 · AC-S7-10 «El archivo limpio y los conteos del tipo Optimización»

### Qué falló el 9-nov

La ejecución del Sprint 7 marcó AC-S7-10 como «Falla», pero lo que se anotó fue «La API dejó de funcionar». El conteo no
se pudo observar.

### Comprobación

1. **Motor (API).** El análisis estático de los 5 archivos del zip, analizados juntos como al subirlo, dio 14 hallazgos.
   De ellos, **4 son de optimización (RF-18)**, uno por archivo de patrón y en la línea de `esperados.json`:
   `rf18_concatenacion_bucle.py:7`, `rf18_range_len.py:6`, `rf18_in_lista_bucle.py:7` y `rf18_append_bucle.py:7`.
   **`limpio.py` no tiene ninguno de optimización**: solo tiene 2 de código muerto (RF-11), que son de buenas prácticas.
   `api/tests/test_optimizacion_corpus.py` lo comprueba con `pytest` y pasa.
2. **Tablero (web).** Los conteos por tipo (`contarPorTipo`) y la lista filtrada (`filtrarHallazgos`) se calculan sobre la
   misma lista. El tipo sale de `eje` si la API lo manda, o de `RF-18` si no lo manda.

### Prueba

`web/src/lib/corpus-optimizacion.test.tsx` (nuevo, 5 casos). La entrada es la salida real del motor para el corpus
(`web/src/lib/__fixtures__/corpus-optimizacion.ts`, sin `eje`, como la entrega hoy `GET …/analisis/ultimo`). Los
esperados son los de Mariana y Francisco, escritos a mano. La prueba dibuja la barra `FiltrosTablero` con el filtro
«Optimización» y comprueba:

- la tira dice «**4 Optimización**» y «Mostrando 4 de 14»;
- la lista filtrada tiene 4 renglones, uno por archivo de patrón, en las líneas 7, 7, 7 y 6;
- **`limpio.py` da 0** de optimización;
- con `eje: "optimizacion"` (v0.7) el resultado es el mismo;
- los tres tipos suman la lista completa (RF-25).

**Conclusión:** con el motor actual (regla nueva de RF-18 del 9-nov), el conteo coincide con la lista y el archivo limpio
da 0. La falla del 9-nov fue de disponibilidad de la API, no de conteo. Lo confirma en lo desplegado la repetición de
Francisco (SP8-A21.1, domingo 15-nov).

## 3 · A17.3 · Capturas en Vercel (pendiente)

Se toman después del despliegue del sábado 14-nov 22:00, con la barra de direcciones visible y sin editar:

- [ ] AC-S7-03: el proyecto con V-1, «Proponer alternativas» y el aviso «Ninguna alternativa se puede recomendar», sin
  «★ Recomendada»;
- [ ] AC-S7-10: el proyecto `Aceptación S7 · Optimización` con el filtro «Optimización»: la tira con 4, la lista con 4 y
  `limpio.py` sin hallazgos de optimización.

## 4 · Comandos y números

| Qué | Antes (`develop` 446ebf5) | Después (esta rama) |
|---|---|---|
| `npx vitest run` (web) | 30 archivos · 328 pasan | 32 archivos · 344 pasan |
| `npm run lint` (web) | — | sin errores |
| `npx tsc --noEmit` (web) | — | sin errores |
| `pytest -q` (api, sin cambios) | 1062 pasan · 3 omitidas | igual |
| Prueba de desbordamiento (`npx playwright test`) | — | 42 de 42 pasan (390, 768, 1366 y 1600 px y alternativas largas) |
| `git grep -nE "AIza\|AQ\." -- docs api web` | 3 coincidencias anteriores, ninguna en esta rama | igual |

- Las 3 pruebas omitidas de `pytest` ya se omitían en `develop`; esta rama no toca `api/`.
- **Build:** `npm run build` (Turbopack) **no pudo terminar en esta computadora**. Turbopack no logró descargar IBM Plex de
  Google Fonts («Failed to fetch»), aunque Node sí llega a `fonts.googleapis.com` (200). Con `npx next build` (sin
  Turbopack, mismo código y mismas variables de la CI) compila y genera las 15 páginas, y con ese build corrió la prueba de
  desbordamiento. La CI del PR corre el `npm run build` oficial.
- Las coincidencias del `git grep` son `api/tests/test_health.py:46` (una llave falsa sembrada a propósito para la prueba
  de que no se filtra), la línea del propio `LEEME.md` que muestra el comando y un JPEG binario del Sprint 5. Ninguna es
  de esta rama.

### Capturas de terminal (sábado 14-nov, esta rama)

Son salidas de la terminal y no reemplazan las capturas en Vercel de §3. El nombre de cada archivo es el de la captura,
no el de la subactividad. `A17.3.jpg` es la suite de la web, no la subactividad A17.3.

- `A17.1.jpg`, A17.1 (AC-S7-03): `sin-recomendada.test.ts` (9) y `propuesta-correccion.test.tsx` (16). Son 2 archivos y
  25 pruebas, todas pasan.

  ![AC-S7-03: 25 pruebas pasan](A17.1.jpg)

- `A17.2.jpg`, A17.2 (AC-S7-10): `corpus-optimizacion.test.tsx`. Pasan los 5 casos: «4 Optimización», un renglón por
  archivo de patrón, `limpio.py` con 0, el mismo resultado con `eje` y la suma de los tipos.

  ![AC-S7-10: 5 pruebas pasan](A17.2.jpg)

- `A17.3.jpg`: la suite completa de la web, 32 archivos y 344 pruebas, todas pasan. En la captura también se ven
  `npm run lint` y `npx tsc --noEmit`; terminaron sin errores.

  ![Suite de la web: 344 pasan](A17.3.jpg)

- `A17.4.jpg`: la suite de la API, sin cambios en esta rama. Pasan 1062, se omiten 3 (igual que en `develop`) y sale 1
  aviso de Starlette. Se corrió con `python -m pytest`, porque el `pytest.exe` del `.venv` apunta a la carpeta anterior
  del repo.

  ![API: 1062 pasan, 3 omitidas](A17.4.jpg)

## 5 · Lo que no incluye

- No cambia la regla que elige la recomendada (ADR-0011) ni nada de `api/`.
- No cambia `api/tests/corpus/`.
