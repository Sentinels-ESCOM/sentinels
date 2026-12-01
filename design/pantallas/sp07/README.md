# Pantallas del Sprint 7 — diseño de Luis (SP7-A13.1)

Responden a lo que pidió la profesora el 3-nov (`requerimientos/enunciado-de-la-maestra.md` §11, RF-35): **varias
alternativas de corrección, por qué cada una es correcta y la validación de que funciona.** Están hechas sobre este sistema
(`design/sistema.md`, tokens de `design/tokens/`, ADR-0008). **Quien implementa no cambia el diseño:** mismos textos, mismo
orden, mismos componentes. Lo que no se pueda, se pregunta a Luis por escrito antes de cambiarlo (LEEME del Sprint 7,
regla 10). Los colores del diseño son los hex de los tokens en modo claro; en el código se usan **los tokens**
(`bg-superficie`, `text-texto-terciario`, `border-borde`, `bg-exito-suave`…), nunca el hex, y el modo oscuro sale solo.

| Qué | Dónde | Para qué |
|---|---|---|
| Una imagen por pantalla, a su tamaño real (1366 px de ancho; el teléfono, 390 px) | `imagenes/*.png` | Es lo que se implementa. Ábrela junto a tu pantalla y compara |
| La fuente del diseño | `fuentes/alternativas.html` | Para consultar textos, espacios y colores exactos (ábrela como texto o en el navegador). **No se importa al código**. Los nombres de sus variables CSS son los de los tokens |

Las notas amarillas de las imágenes son explicaciones del diseño, no parte de la pantalla.

### 1 · Alternativas y «¿Por qué funciona?» · laptop (SP7-A16 · Jorge, SP7-A17 · Juan José)
![Alternativas y ¿Por qué funciona?, laptop](imagenes/alternativas-laptop.png)

### 2 · Alternativa que rompe pruebas (SP7-A17 · Juan José)
![Alternativa que rompe pruebas](imagenes/alternativa-rompe.png)

### 3 · Estados (SP7-A16.2, A16.3 · Jorge; SP7-A17.3 · Juan José)
![Estados de las alternativas](imagenes/estados-alternativas.png)

### 4 · Teléfono (SP7-A16, A17)
![Alternativas en teléfono](imagenes/alternativas-telefono.png)

## Cómo se arma

- **Dónde vive.** En el detalle del hallazgo, el botón «Proponer corrección» cambia a **«Proponer alternativas»** y abre un
  `Dialog` (`components/ui/dialog.tsx`) de **1040 px** de ancho máximo; en teléfono ocupa toda la pantalla con «←» para
  volver. Llama a `POST /proyectos/{id}/hallazgos/{hid}/alternativas` (contrato v0.7, SP7-A14). Mientras espera: «Proponiendo y
  probando alternativas… puede tardar hasta un minuto».
- **Cabecera.** Severidad, `archivo:línea` y regla en mono, título «Correcciones propuestas» y una línea con el mensaje del
  hallazgo y «La IA propuso N alternativas; Sentinels revisó y probó cada una».
- **Comparación** (Jorge). Una tabla `table-fixed` con una fila por alternativa: *Alternativa* (nombre corto que da la API) ·
  *Revisión sin ejecutar* («Cumple n de 3») · *Pruebas ejecutadas* («Conserva · n de n pasan», «Rompe N pruebas» o «No se pudo
  validar») · *Líneas* · la insignia «★ Recomendada» solo donde `recomendada` es `true`. Tocar una fila abre su pestaña. Debajo,
  siempre, la línea: «La recomendada es la que cumple la revisión **y** conserva el comportamiento; si varias lo hacen, la que
  cambia menos líneas. No la elige el modelo.» Con una sola alternativa la tabla no se muestra.
- **Pestañas** (`components/ui/tabs.tsx`), una por alternativa; la recomendada lleva su insignia también en la pestaña.
- **Columna izquierda (Jorge):** «El cambio» con `BloqueCodigo` (el diff se desplaza **dentro** del bloque) y debajo la caja
  `[IA]` con borde discontinuo, «sin validar» y el modelo: «Por qué la propone el modelo» con *Qué cambia*, *Por qué resuelve*
  y *Qué conserva*. Con una sola alternativa, la caja se titula «Por qué hay una sola» y muestra `razon_una_sola`.
- **Columna derecha (Juan José): «¿Por qué funciona?»**, una tarjeta «Evidencia · lo comprobó Sentinels, no el modelo» con dos
  partes. **Ningún texto del modelo va aquí.**
  1. *Revisión sin ejecutar*: los tres criterios de `veredicto.criterios` con su ícono y su detalle (como hoy).
  2. *Pruebas ejecutadas en el entorno aislado*: la franja del resultado (`exito-suave` «Conserva el comportamiento»,
     `error-suave` «Rompe N pruebas», neutra «No se pudo validar» con el `motivo`); tres cifras (pasan con el original, pasan
     con la corrección, descartadas); la lista de pruebas con ✓/✕/– (las rotas en `text-error`); la línea de dónde salieron
     (`pruebas.origen`: «del proyecto» o «generadas por la IA… Solo cuentan las que pasan con el código original») y «▸ Ver el
     archivo de pruebas (N)», que despliega `pruebas.archivo` en un `BloqueCodigo`.
  Con «No se pudo validar» **no se muestran cifras** (ni «0 de 0»).
- **Pie.** «Las propuestas solo se muestran; no se aplican a tu proyecto.», modelo, tokens, tiempo y «1 consulta», y el botón
  «Copiar el cambio» (copia el diff de la pestaña abierta).
- **Teléfono.** Tarjetas en lugar de la tabla (la elegida con borde `marca` de 2 px); después «El cambio», luego **la evidencia
  y al final la explicación del modelo**.

## Qué no puede faltar

| Pieza | Quién | Actividad | Qué no puede faltar |
|---|---|---|---|
| Comparación y pestañas | Jorge | SP7-A16.1 | «★ Recomendada» solo si la API la manda; la línea de la regla de la recomendada; tocar fila = abrir pestaña |
| El cambio y la explicación | Jorge | SP7-A16.1, A16.2 | Borde discontinuo, `[IA]`, «sin validar», modelo; las tres partes; «Por qué hay una sola» |
| Estados de la vista | Jorge | SP7-A16.3 | Los textos de la imagen 3 (403 con «Revisar y aceptar», 429, 503, servidor despertando) |
| «¿Por qué funciona?» | Juan José | SP7-A17.1, A17.2 | Evidencia separada del modelo; tres cifras; lista de pruebas; el archivo de pruebas desplegable |
| Sin entorno aislado | Juan José | SP7-A17.3 | «No se pudo validar» con su motivo y sin números; ninguna recomendada |

Comprobación al implementar: `npm run build`, la prueba de desbordamiento en verde en 390/768/1366/1600 px con 3
alternativas largas (SP7-A19.2), cero colores crudos y cero `dark:` (convenciones §8), y una captura en Vercel **en claro y en
oscuro** junto a la imagen del diseño.
