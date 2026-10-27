# Pantallas del Sprint 6 — diseño de Luis (SP6-A24.1)

Diseñadas en Claude Design sobre este sistema (`design/sistema.md`, tokens de `design/tokens/`, ADR-0008). **Quien
implementa no cambia el diseño:** mismos textos, mismo orden, mismos componentes. Lo que no se pueda, se pregunta a Luis
por escrito antes de cambiarlo (LEEME del Sprint 6, regla 10). Los colores del diseño son los hex de los tokens en modo
claro; en el código se usan **los tokens**, nunca el hex (`bg-superficie`, `text-texto-terciario`, `border-borde`…), y el
modo oscuro sale solo.

Lienzo: «Sentinels · Pantallas del Sprint 6» (Luis lo comparte con cada quien; la liga va en el grupo, no en el repo).

## Dónde está el diseño — aquí, en el repo

| Qué | Dónde | Para qué |
|---|---|---|
| Una imagen por pantalla, a su tamaño real (1366 px de ancho; el teléfono, 390 px) | `imagenes/*.png` | Es lo que se implementa. Ábrela junto a tu pantalla y compara |
| Los archivos del lienzo | `fuentes/*.dc.html` y `fuentes/canvas.json` | Solo para consultar textos, espacios y colores exactos (ábrelos como texto). **No se importan al código** |
| Reglas de uso de los tokens | `../../sistema.md` y `../../componentes.md` | Qué token y qué componente usar |

Las imágenes son una exportación del lienzo del 27-oct (S023), con la tipografía del diseño (IBM Plex Sans y Mono). Si
una imagen y el lienzo no coinciden, manda el lienzo y se avisa a Luis. Si Luis cambia un diseño, cambia aquí la imagen y
la fuente en el mismo PR, y avisa a quien lo implementa.

### Tablero de hallazgos · laptop (SP6-A15 · Juan José)
![Tablero de hallazgos, laptop](imagenes/tablero-laptop.png)

### Tablero de hallazgos · teléfono (SP6-A15.2 · Juan José)
![Tablero de hallazgos, teléfono](imagenes/tablero-telefono.png)

### Resumen del diagnóstico con IA (SP6-A07 · Jorge)
![Resumen del diagnóstico con IA](imagenes/resumen-ia.png)

### Menú de cuenta y Ajustes (SP6-A36 · Jorge)
![Menú de cuenta y Ajustes](imagenes/menu-y-ajustes.png)

### Reglas de negocio y «Probar una regla ahora» (SP6-A21 · Diego, SP6-A18 · Jessica)
![Reglas de negocio y Probar una regla ahora](imagenes/reglas-y-probar-regla.png)

### Estados (SP6-A07.3 · Jorge, SP6-A18.2 · Jessica)
![Estados de la IA](imagenes/estados.png)

## Qué no puede faltar en cada pantalla

| Pantalla (artboard) | Quién la implementa | Actividad | Qué no puede faltar |
|---|---|---|---|
| Tablero de hallazgos · laptop | Juan José | SP6-A15 | Una sola barra de filtros (severidad + tipo, cada conteo es un botón con `aria-pressed`); tabla `table-fixed` con columnas Severidad 96 px · Archivo:línea 30 % · Hallazgo (resto) · Regla 76 px · Tipo 132 px, texto truncado con `title`; detalle de 400 px a la derecha con `ListaDetalle` (A12); en 1366 px no hay barra horizontal |
| Tablero de hallazgos · teléfono | Juan José | SP6-A15.2 | Conteos en rejilla de 4; tipos como chips con desplazamiento horizontal propio; cada hallazgo en tarjeta (severidad, RF, mensaje, archivo:línea); el detalle abre a pantalla completa con «Volver al tablero» |
| Resumen del diagnóstico con IA | Jorge | SP6-A07 | Borde discontinuo y `[IA]` (firma del sistema, §1); «sin validar»; modelo, tokens, tiempo y qué leyó; «Atender primero» con 5 elementos que seleccionan su hallazgo; la línea «Los hallazgos los detectó el motor. El orden y las razones los propuso un modelo» |
| Menú de cuenta y Ajustes | Jorge | SP6-A36 | El menú lleva solo «Sesión iniciada como», Ajustes y Salir; **el tema vive solo en Ajustes** |
| Reglas de negocio | Diego | SP6-A21 | Cada regla: id en mono, texto completo, tipo, y «De tu contexto: “…”» con la `frase_origen` |
| Probar una regla ahora (misma pantalla) | Jessica | SP6-A18 | Borde discontinuo y `[IA]`; contador de 300 caracteres; «Usa 1 de tus n consultas de hoy»; resultado con «sin validar», modelo y tokens; la aclaración de que no se suma al tablero |
| Estados | Jorge, Jessica | A07.3, A18.2 | Los cinco textos tal cual (403, 429, 503, API apagada, sin coincidencias) |

Comprobación al implementar: `npm run build`, la prueba de desbordamiento de SP6-A11 en verde en 390/768/1366/1600 px, cero
colores crudos y cero `dark:` (convenciones §8), y una captura en Vercel **en claro y en oscuro** junto a la imagen del diseño
(el diseño está dibujado en claro; el oscuro sale de los tokens).
