# SP5-A08 · Ver la corrección propuesta en el detalle del hallazgo

Responsable: Jorge Samuel Mendoza Domínguez (Yorch) · Subequipo: Plataforma

Rama: `feat/plataforma/detalle-correccion`

## A08.1 · Solicitud y diff de la propuesta

**Qué se hizo:** se agregó «Proponer corrección» al detalle del hallazgo. La solicitud usa `apiJson` y la ruta real `POST /proyectos/{id}/hallazgos/{hid}/correccion`; envía archivo, línea, regla y severidad del hallazgo. La interfaz presenta el diff con los tokens semánticos `text-codigo-borrado` y `text-codigo-agregado`, marca `[IA]` y muestra modelo y versión. Los estados de espera, error, respuesta y ruta no disponible tienen mensajes accesibles. La bandera `CORRECCION_DISPONIBLE` está en `true`; para desactivar el consumo por decisión de Luis se cambia a `false` en una sola línea.

**Archivos:** `web/src/app/proyectos/[id]/analisis/page.tsx`, `web/src/components/sentinels/detalle-hallazgo.tsx`, `web/src/components/sentinels/propuesta-correccion.tsx`, `web/src/lib/correccion.ts`, `web/src/lib/correccion.test.ts`.

**Commit de implementación:** `6401b0f` (`feat(web): muestra la corrección propuesta`).

**Pruebas automatizadas:** Vitest cubre llamadas, parseo de respuesta, errores y estados con fixtures basadas en el esquema de A06/A36 y la estructura de veredicto de A15. No se llamó a la API real desde estas pruebas.

**Prueba manual reportada por Jorge:** propuesta con diff, `[IA]`, modelo y versión: OK. Estado de carga: OK. Tema claro y oscuro: OK. Las pruebas se hicieron localmente con la API real y el proveedor simulado determinista-v1. El diff del simulador quita y agrega la misma línea, por lo que la regla no se resuelve y el veredicto queda en «no cumple».

**Capturas:**
- `docs/insumos/sprint-05/capturas-a08/a08-propuesta-claro.png`: captura local del detalle con propuesta/diff, etiqueta «sin validar» y veredicto «no cumple» en tema claro. Se reemplazará por captura de Vercel cuando haya vista previa.
- `docs/insumos/sprint-05/capturas-a08/a08-propuesta-oscuro.png`: captura local del detalle con propuesta/diff, etiqueta «sin validar» y veredicto «no cumple» en tema oscuro. Se reemplazará por captura de Vercel cuando haya vista previa.

**Commit de pruebas:** `fe5c38f` (`test(web): cubre veredicto cumplido de A08`).

## A08.2 · Veredicto de A15 y RN-03

**Qué se hizo:** el parser centralizado lee el veredicto estructurado `{cumple, resumen, criterios}`. Se presentan resumen y criterios, y se aclara que el diff solo se muestra: nunca se aplica al proyecto. La lógica de `etiquetaVeredicto` no se cambió: muestra «sin validar» cuando el estado es `sin validar` o el veredicto tiene `cumple: false`.

**Archivos:** `web/src/lib/correccion.ts`, `web/src/lib/correccion.test.ts`, `web/src/components/sentinels/propuesta-correccion.tsx`.

**Commit:** `6401b0f` (`feat(web): muestra la corrección propuesta`).

**Pruebas automatizadas:** fixtures cubren veredicto que cumple, veredicto que no cumple, estado `sin validar` y ausencia de diff según el contrato real. El caso real de A06 con diff presente y `cumple: true` falla: la etiqueta actual es «sin validar», mientras la prueba espera que se muestre el veredicto cumplido. Esta falla se conserva como evidencia de la discrepancia; no se modificó la lógica hasta recibir confirmación de Luis sobre RN-03. No se ejecutó ni aplicó código del proyecto analizado.

**Prueba manual reportada por Jorge:** resumen y criterios en colores, casos de cumple y no cumple: OK. «No cumple» produjo la etiqueta «sin validar»: OK. El caso manual `cumple: true` no se probó; tampoco se probó manualmente el caso sin diff.

**Commit separado de pruebas:** `fe5c38f` (`test(web): cubre veredicto cumplido de A08`).

## A08.3 · Errores y disponibilidad

**Qué se hizo:** se conserva el mensaje devuelto por la API para 403, 429 y 503. El 404 se traduce a «La propuesta de corrección aún no está disponible»; un error de conexión presenta un mensaje claro. El detalle del hallazgo permanece visible porque el panel de propuesta vive dentro de ese detalle. La respuesta real `diff: null` / `estado: sin corrección` muestra que no se pudo proponer una corrección aplicable.

**Archivos:** `web/src/lib/correccion.ts`, `web/src/lib/correccion.test.ts`, `web/src/components/sentinels/propuesta-correccion.tsx`, `web/src/components/sentinels/detalle-hallazgo.tsx`.

**Commit:** `6401b0f` (`feat(web): muestra la corrección propuesta`).

**Prueba manual reportada por Jorge:** error 403 con el hallazgo aún visible: OK. La captura local `docs/insumos/sprint-05/capturas-a08/a08-error-403.png` muestra un mensaje de error/bloqueo de IA junto al detalle del hallazgo; la imagen no permite atribuir visualmente el mensaje específicamente al endpoint de corrección. El usuario no reportó pruebas manuales de 429, 503, 404 ni API caída.

**Validación contra API real:** Jorge probó localmente con la API real y el proveedor simulado determinista-v1. A06 y el contrato A36 ya están integrados en `develop`; los tests automatizados usan datos de prueba basados en el esquema real, no respuestas reales. No se verificaron manualmente las respuestas 429, 503, 404 o API caída. La captura local se reemplazará por una de Vercel cuando haya vista previa.

## Contrato observado y alcance de las pruebas

La ruta de A06 devuelve un objeto con `diff` (string o `null`), `modelo` y `version` (strings), `tokens` (objeto), `estado` (`sin validar` o `sin corrección`) y `veredicto` como objeto con `cumple`, `resumen` y `criterios`. El parser web y los datos de prueba se ajustaron a esa forma real. Las pruebas usan datos de fixture basados en el esquema y los tests de A06/A15; no son respuestas obtenidas de la API real.

**Riesgos y pendientes para el PR:** A06 devuelve `estado: "sin validar"` incluso cuando hay diff y el veredicto de A15 tiene `cumple: true`; queda pendiente la confirmación de Luis sobre el comportamiento requerido por RN-03 antes de cambiar `etiquetaVeredicto`. Los casos manuales `cumple: true` y diff nulo no se probaron. A06 y el contrato A36 son dependencias de la implementación, aunque ya están integrados en `develop`. La verificación manual se hizo localmente con API real y proveedor simulado; las capturas disponibles son locales y falta repetirlas en Vercel.

## Validación automatizada

Comandos ejecutados desde `web/`:

- `npm ci`: correcto; reportó 5 vulnerabilidades de dependencias (3 críticas, 1 alta y 1 moderada). No se modificaron dependencias ni se ejecutó `npm audit fix`.
- `npm run lint`: sin errores.
- `npm run build`: compilación correcta; 13 rutas.
- `npm test`: 9 archivos, 63 pruebas; 62 pasan y 1 falla. La falla es el caso real con diff y `cumple: true`: espera el veredicto cumplido y recibe «sin validar»; no se ocultó ni se ajustó la expectativa.
- `npm run tokens`: correcto; generador ejecutado.
- `npm run contraste`: 166 aprobados, 0 reprobados, 20 saltados.

El encadenamiento `npm ci && npm run lint && npm run build && npm test && npm run tokens && npm run contraste` se detuvo en `npm test` por la falla descrita. `tokens` y `contraste` se ejecutaron luego por separado y ambos finalizaron correctamente.
