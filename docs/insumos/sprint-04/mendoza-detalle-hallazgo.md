# SP4-A11 · Detalle del hallazgo con su explicación · Jorge Samuel Mendoza Domínguez (Yorch)

Rama: `feat/plataforma/detalle-hallazgo` (subida al remoto; integra `origin/develop` en `ad85ceb`)
Commits de la rama: `941ec27`, `d189cca`, `33fc3fe` (y el merge `ad85ceb`).
Nota de historial: `3a4464e` (mismo mensaje que `941ec27`) se creó por error sobre `develop` local y quedó en la historia de la rama. No hay cambio de contenido entre ambos commits.
Estado general: **PARCIAL**. Se construyó la presentación, el panel de explicación y la llamada con pruebas. La integración funcional depende de A04, A07 y A19, que no están integradas en `develop`.

## Plazo
- Plazo del LEEME: sábado 17-oct, 20:00.
- Extensión: Luis Fernando Martínez González autorizó entregar A11 el domingo 18-oct, con las integraciones de Valois, Mau y Jess. Confirmación: [liga o captura del mensaje en el grupo].

## Resumen por subactividad
| Subactividad | Estado | Qué falta |
|---|---|---|
| A11.1 Detalle del hallazgo | **Componente listo** (`941ec27`); ruta y navegación **pendientes** | Tablero de A04 y ruta del detalle |
| A11.2 Botón "Explicar con IA" | **Panel y llamada listos con pruebas** (`d189cca`, `33fc3fe`); llamada real **pendiente** | Ruta POST de A07 integrada en `develop` |
| A11.3 Errores 403, 429 y 503 | **Manejo listo con pruebas**; capturas en Vercel **pendientes** | Integración de A07 y A04 |

## Lo que sí quedó hecho
- **Detalle presentacional:** `web/src/components/sentinels/detalle-hallazgo.tsx` (`941ec27`). Recibe el hallazgo por props tipadas según el contrato v0.3.
- **Panel de explicación:** `web/src/components/sentinels/explicacion-hallazgo.tsx` (`d189cca`). Estados sin pedir, cargando, con explicación y error. Muestra [IA], modelo, versión y "sin validar".
- **Llamada a la explicación:** `web/src/lib/explicaciones.ts` y `explicaciones.test.ts` (`33fc3fe`). Tipos en `web/src/lib/tipos-hallazgo.ts`.
- Sin datos de ejemplo ni mocks: el componente solo muestra lo que recibe.
- No se creó ruta ni navegación, porque dependen de A04.

## Causas por las que no se completó
1. **A04, tablero de Valois, no está integrada.** No existe `/proyectos/[id]/analisis` ni el renglón desde el que se abre el detalle. No hay rama remota `origin/feat/plataforma/tablero`.
2. **A07, explicación de Mau, no está integrada.** La ruta `POST /proyectos/{id}/hallazgos/{hid}/explicacion` existe solo en `origin/feat/nucleo/explicacion-hallazgo` (`e6b65c6`), que no es ancestro de `develop`.
3. **A19, análisis de Jess, tiene contrato pero no rutas.** El contrato v0.3 marca como pendientes `POST /proyectos/{id}/analisis` y `GET /proyectos/{id}/analisis/ultimo`, y ninguna está registrada en `api/app/main.py`.
4. **Decisiones de contrato sin definir:**
   - No hay `GET` de un hallazgo individual; el detalle dependería de `analisis/ultimo`.
   - La URL del detalle no está confirmada. Propuesta: `/proyectos/[id]/analisis/[hid]`.
   - La respuesta de explicación no define `estado`; A07 lo devuelve como "sin validar" o "sin explicación", y la interfaz presenta el estado que pide A11.
   - `tokens` es entero en el YAML y objeto en A07. La interfaz no consume ese campo.
   - El POST de explicación no documenta cuerpo en el contrato; A07 acepta uno opcional con los campos del hallazgo. La llamada envía esos campos.

## Preguntas abiertas al equipo
- Valois: ¿el renglón navega a `/proyectos/[id]/analisis/[hid]` y cuándo se integra A04?
- Jess: ¿cuándo se registran las rutas de análisis y los hallazgos tienen `id` estable?
- Mau: ¿cuándo se integra la ruta de explicación? ¿Cuál es el tipo final de `tokens` y el cuerpo del POST?
- Luis: ¿confirma la URL del detalle y la extensión al domingo por escrito?

## Evidencias pendientes
- Caso sin explicación (hallazgo visible, botón "Explicar con IA"): [captura en Vercel pendiente].
- Caso con explicación (texto, [IA], modelo, versión, "sin validar"): [captura pendiente].
- Caso de error (403, 429 o 503, con el mensaje de la API y el hallazgo visible): [captura pendiente].
- Prueba contra la API real de 403, 429 y 503: [pendiente de integración].

## Verificaciones locales (rama `feat/plataforma/detalle-hallazgo`)
- `npm run lint`: sin errores.
- `npm run build`: compilado, 12 rutas generadas.
- `npm test`: `Test Files 2 passed (2)`, `Tests 20 passed (20)` (15 de `errores-auth` y 5 de `explicaciones`).
- `npm run contraste`: 166 aprobados, 0 reprobados.
- Grep de `zinc-|slate-|cyan-|indigo-|text-white|bg-white|#|rgb\(|dark:` en archivos nuevos: sin coincidencias.

## Actualización prevista
Domingo 18-oct, cuando lleguen las integraciones. Se agregará:
- Los hashes de la integración de A04, A07 y A19, y la liga de la rama integrada.
- Las capturas de los tres casos en Vercel.
- El resultado de las pruebas contra la API real.
- Las causas que sigan abiertas, si alguna queda pendiente.