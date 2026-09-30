# Diagnóstico real de Gemini — 29 de septiembre de 2026

Responsable: Mauricio Santiago De Luis. Entorno: Windows, Python 3.12.8, rama
`feat/nucleo/ia-proveedor`. Solo se enviaron fragmentos del corpus sintético. La llave se pasó en
encabezado mediante variable temporal, sin guardarse en los artefactos.

## Hechos observados

1. `GET /v1beta/models` autenticado devolvió **HTTP 200**. La llave permite acceder a Gemini y los
   modelos ensayados aparecen en el catálogo. Este listado por sí solo no garantiza que un modelo
   acepte solicitudes de generación para una cuenta nueva.
2. Las pruebas iniciales de generación con `gemini-3.7-flash`, `gemini-3.5-flash` y
   `gemini-3.8-flash` devolvieron **HTTP 503 / UNAVAILABLE**: el servicio indicó alta demanda.
   Mediciones de diagnóstico con PowerShell: 11,402 ms; 655 ms; 8,576 ms, respectivamente. Son
   sondeos independientes, no se mezclan con la tabla reproducible de la comparación.
3. `gemini-2.5-flash-lite` devolvió **HTTP 404** en 496 ms: el mensaje indicó que ya no está disponible
   para usuarios nuevos y recomendó `gemini-3.5-flash-lite`.
4. `gemini-3.5-flash-lite` devolvió **HTTP 200** en 1,796 ms, con `finishReason: STOP`, JSON completo
   y 309 tokens totales (159 entrada + 150 salida) en el primer sondeo. Después se comprobó
   también mediante `py -3.12 -m app.ia.manual_check`, usando el adaptador Python del proyecto:
   `estado: sin_validar`, explicación en español y sin advertencia de error.
5. Con el adaptador final y `maxOutputTokens=120`, una consulta del caso `CORPUS-03-L20` a Flash-Lite
   produjo **`finishReason: MAX_TOKENS`**: 237 tokens de entrada, 105 de salida y 342 totales. Es
   evidencia de truncamiento, aunque el proveedor reporte menos tokens de salida que el límite.
   El adaptador ahora descarta cualquier finalización distinta de `STOP`.

## Correcciones sustentadas

- Los 120 de RF-21 son **palabras**, no tokens. Se configuraron 1,024 tokens de salida por explicación
  para permitir JSON y explicación; la validación de 120 palabras se mantiene.
- El límite del servicio de 5 s era insuficiente para algunas respuestas reales. Se usan 30 s de
  transporte y 35 s de espera del servicio. No se interpreta todo timeout como llave inválida.
- Se conserva HTTP como diagnóstico seguro, sin cuerpo de error ni encabezados secretos en logs.
- El presupuesto de salida ahora se comparte por análisis. Antes, cada hallazgo reutilizaba el tope
  completo; ahora se reserva un bloque por solicitud hasta agotar el total.
- Se valida identidad y contexto, además del esquema. Un JSON correcto que cambie archivo/línea/regla
  también se descarta. Se procesan partes de texto de Gemini, omitiendo partes marcadas como pensamiento.

La comparación formal se conserva en `comparativa-2026-09-29.json`. Los sondeos fallidos anteriores
siguen siendo evidencia del diagnóstico, pero ya no constituyen un bloqueo general de la API.

## Consulta de cuotas

La página oficial de límites requiere inicio de sesión en el navegador disponible. La llave de Gemini
no reemplaza esa sesión. Los valores RPM/TPM/RPD específicos deben copiarse de AI Studio por el dueño
del proyecto; no se infieren del catálogo ni del éxito de las consultas. No se activó facturación.

Fuentes consultadas el 29-sep-2026:
[llaves](https://ai.google.dev/gemini-api/docs/api-key),
[precios](https://ai.google.dev/gemini-api/docs/pricing),
[cuotas](https://ai.google.dev/gemini-api/docs/rate-limits).
