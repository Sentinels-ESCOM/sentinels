# Pantallas del Sprint 6 — diseño de Luis (SP6-A24.1)

Diseñadas en Claude Design sobre este sistema (`design/sistema.md`, tokens de `design/tokens/`, ADR-0008). **Quien
implementa no cambia el diseño:** mismos textos, mismo orden, mismos componentes. Lo que no se pueda, se pregunta a Luis
por escrito antes de cambiarlo (LEEME del Sprint 6, regla 10). Los colores del diseño son los hex de los tokens en modo
claro; en el código se usan **los tokens**, nunca el hex (`bg-superficie`, `text-texto-terciario`, `border-borde`…), y el
modo oscuro sale solo.

Lienzo: «Sentinels · Pantallas del Sprint 6» (Luis lo comparte con cada quien; la liga va en el grupo, no en el repo).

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
colores crudos y cero `dark:` (convenciones §8), y una captura en Vercel junto a la del diseño.
