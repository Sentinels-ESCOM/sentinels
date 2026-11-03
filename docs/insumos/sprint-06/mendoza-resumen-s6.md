# SP6-A07 — Resumen de diagnóstico con IA

## Qué se implementó

- `solicitarResumen` llama a `POST /proyectos/{id}/analisis/{aid}/resumen`, valida la forma de la respuesta y conserva el mensaje de error de la API.
- Se añadió «Resumir con IA» al tablero. Cuando hay respuesta válida, muestra resumen, modelo, versión, consumo de tokens y la lista «Atender primero».
- Cada prioridad se cruza con los hallazgos reales; al pulsarla selecciona y abre su detalle mediante `onSeleccionar`. Los identificadores desconocidos se omiten y se conserva el orden.
- El resumen y las razones se renderizan como texto; no se ejecutan ni se interpretan como código.

## Archivos de implementación y prueba

- `web/src/lib/resumen.ts`
- `web/src/lib/resumen.test.ts`
- `web/src/components/sentinels/resumen-diagnostico.tsx`
- `web/src/app/proyectos/[id]/analisis/page.tsx`
- `docs/insumos/sprint-06/mendoza-resumen-s6.md`

## Estados cubiertos (A07.3)

- 403 — Se muestra el mensaje devuelto por la API y el tablero sigue usable.
- 429 — Se muestra el mensaje devuelto por la API y el tablero sigue usable.
- 503 — Se muestra el mensaje devuelto por la API y el tablero sigue usable.
- API apagada — Se muestra `No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.`; no se muestran datos simulados.

La implementación coincide con `web/src/lib/resumen.ts`, `web/src/components/sentinels/resumen-diagnostico.tsx` y `web/src/app/proyectos/[id]/analisis/page.tsx`: el componente recibe el proyecto, análisis y hallazgos del tablero, y el tablero conserva sus estados de carga, error y datos.

## Capturas en Vercel — éxito

### Claro

![Resumen de diagnóstico con IA en claro](capturas-a07/a07-resumen-exito-claro.png)

La captura muestra la barra de direcciones con la vista de análisis en Vercel y tema claro. Se ve «Resumen del diagnóstico», el texto del resumen, modelo `gemini-3.1-flash-lite`, versión `gemini-3.1-flash-lite`, consumo de `2472 tokens`, la marca `[IA] sin validar` y cinco hallazgos en «Atender primero», con sus razones, severidades y ubicaciones. No aparece un correo completo, token ni llave; la interfaz del navegador sí muestra un icono de llave sin ningún secreto legible.

URL desplegada: `<<COMPLETAR: https://sentinels-web-phi.vercel.app/proyectos/2b556568-9263-48e6-8917-ce73212e4b7a/analisis>>`.
Versión desplegada: `<<COMPLETAR: versión o commit desplegado>>`.
Fecha y hora de la captura: `<<COMPLETAR: fecha y hora local>>`.

### Oscuro

![Resumen de diagnóstico con IA en oscuro](capturas-a07/a07-resumen-exito-oscuro.png)

La captura muestra la barra de direcciones con la misma vista de análisis en tema oscuro. Se ve «Resumen del diagnóstico», el resumen, modelo `gemini-3.1-flash-lite`, versión `gemini-3.1-flash-lite`, consumo de `2472 tokens`, la marca `[IA] sin validar` y cinco hallazgos priorizados en «Atender primero», con sus razones, severidades y ubicaciones. No aparece un correo completo, token ni llave; la interfaz del navegador sí muestra un icono de llave sin ningún secreto legible.

URL desplegada: `<<COMPLETAR: https://sentinels-web-phi.vercel.app/proyectos/2b556568-9263-48e6-8917-ce73212e4b7a/analisis>>`.
Versión desplegada: `<<COMPLETAR: versión o commit desplegado>>`.
Fecha y hora de la captura: `<<COMPLETAR: fecha y hora local>>`.

## Estados sin captura en Vercel

Los estados 403, 429, 503 y API apagada están cubiertos por las pruebas unitarias de `web/src/lib/resumen.test.ts`. No se tomaron capturas de estos estados en Vercel: la regla 8 del `LEEME.md` exige explicar la evidencia que no se realizó, y la API desplegada no se apagó para producir una captura.

Número del PR: `<<COMPLETAR: número del PR #251>>`.

