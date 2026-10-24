# SP5-A08 · Ver la corrección propuesta en el detalle del hallazgo

Responsable: Jorge Samuel Mendoza Domínguez (Yorch) · Subequipo: Plataforma

Rama: `feat/plataforma/detalle-correccion`

## A08.1 · Solicitud y diff de la propuesta

**Qué se hizo:** se agregó «Proponer corrección» al detalle del hallazgo. La solicitud usa `apiJson` y la ruta real `POST /proyectos/{id}/hallazgos/{hid}/correccion`; envía archivo, línea, regla y severidad del hallazgo. La interfaz presenta el diff con los tokens semánticos `text-codigo-borrado` y `text-codigo-agregado`, marca `[IA]` y muestra modelo y versión. Los estados de espera, error, respuesta y ruta no disponible tienen mensajes accesibles. La bandera `CORRECCION_DISPONIBLE` está en `true`; para desactivar el consumo por decisión de Luis se cambia a `false` en una sola línea.

**Archivos:** `web/src/app/proyectos/[id]/analisis/page.tsx`, `web/src/components/sentinels/detalle-hallazgo.tsx`, `web/src/components/sentinels/propuesta-correccion.tsx`, `web/src/lib/correccion.ts`, `web/src/lib/correccion.test.ts`.

**Commit de implementación:** `6401b0f` (`feat(web): muestra la corrección propuesta`).

**Pruebas:** llamadas, parseo de respuesta, errores y estados probados con Vitest usando fixtures basadas en el esquema actual de A06/A36 y la estructura de veredicto de A15. No se llamó a la API real desde estas pruebas.

**Capturas:**
- Captura pendiente: detalle del hallazgo con propuesta y diff en tema claro; se reemplazará cuando haya vista previa de Vercel.
- Captura pendiente: detalle del hallazgo con propuesta y diff en tema oscuro; se reemplazará cuando haya vista previa de Vercel.

## A08.2 · Veredicto de A15 y RN-03

**Qué se hizo:** el parser centralizado lee el veredicto estructurado `{cumple, resumen, criterios}`. La propuesta se muestra como «sin validar» cuando el estado es `sin validar` o el veredicto tiene `cumple: false`. Se presentan resumen y criterios, y se aclara que el diff solo se muestra: nunca se aplica al proyecto.

**Archivos:** `web/src/lib/correccion.ts`, `web/src/lib/correccion.test.ts`, `web/src/components/sentinels/propuesta-correccion.tsx`.

**Commit:** `6401b0f` (`feat(web): muestra la corrección propuesta`).

**Pruebas:** fixtures cubren veredicto que cumple, veredicto que no cumple, estado `sin validar` y ausencia de diff según el contrato real. No se ejecutó ni aplicó código del proyecto analizado.

## A08.3 · Errores y disponibilidad

**Qué se hizo:** se conserva el mensaje devuelto por la API para 403, 429 y 503. El 404 se traduce a «La propuesta de corrección aún no está disponible»; un error de conexión presenta un mensaje claro. El detalle del hallazgo permanece visible porque el panel de propuesta vive dentro de ese detalle. La respuesta real `diff: null` / `estado: sin corrección` muestra que no se pudo proponer una corrección aplicable.

**Archivos:** `web/src/lib/correccion.ts`, `web/src/lib/correccion.test.ts`, `web/src/components/sentinels/propuesta-correccion.tsx`, `web/src/components/sentinels/detalle-hallazgo.tsx`.

**Commit:** `6401b0f` (`feat(web): muestra la corrección propuesta`).

**Validación contra API real:** A06 y el contrato A36 ya están integrados en `develop`. Se inspeccionaron la ruta real y su esquema. El agente no realizó una llamada autenticada al endpoint; Jorge aún no ha proporcionado resultados cerrados de su recorrido manual. Por ello, no se afirma que el flujo esté probado contra una instancia real.

## Contrato observado y alcance de las pruebas

La ruta de A06 devuelve un objeto con `diff` (string o `null`), `modelo` y `version` (strings), `tokens` (objeto), `estado` (`sin validar` o `sin corrección`) y `veredicto` como objeto con `cumple`, `resumen` y `criterios`. El parser web y los datos de prueba se ajustaron a esa forma real. Las pruebas usan datos de fixture basados en el esquema y los tests de A06/A15; no son respuestas obtenidas de la API real.

**Riesgos y pendientes:** la interfaz depende de la ruta de A06 y del contrato A36; ambos ya están disponibles en la rama base. Falta la verificación manual autenticada contra una API real y la confirmación de Luis sobre el valor de `CORRECCION_DISPONIBLE`.

## Validación automatizada

Comandos ejecutados desde `web/`:

- `npm ci`: correcto; reportó 5 vulnerabilidades de dependencias (3 críticas, 1 alta y 1 moderada). No se modificaron dependencias ni se ejecutó `npm audit fix`.
- `npm run lint`: sin errores.
- `npm run build`: compilación correcta; 13 rutas.
- `npm test`: 9 archivos, 60 pruebas aprobadas.
- `npm run tokens`: generador ejecutado; `globals.css` no quedó con diferencias.
- `npm run contraste`: 166 aprobados, 0 reprobados, 20 saltados.
