# ADR-0005 — Proveedor inicial de IA y presupuesto de explicación

- **Estado:** aceptada como decisión provisional para Sprint 2; sujeta a revisión del equipo en el siguiente sprint.
- **Fecha:** 2026-10-03 · **Decide:** selección provisional tomada por Codex por instrucción expresa de Mauricio Santiago De Luis, responsable de SP2-A10; **Consulta al equipo:** no realizada (no es requisito para usar esta configuración provisional).
- **Informado:** equipo y profesora mediante los insumos de Sprint 2.

## Contexto y problema

RF-21 exige explicar un hallazgo en español con máximo 120 palabras y esquema JSON. RNF-05 requiere
un presupuesto configurable y RNF-12 conservar el reporte estático cuando falla la IA. A08 necesita
una integración real desde este sprint; A10 exige comparar al menos dos modelos gratuitos sobre los
cinco hallazgos del corpus y registrar la encuesta del equipo.

## Opciones consideradas

1. **Gemini 3.5 Flash-Lite:** capa gratuita publicada, disponible con la llave y con respuestas reales
   verificadas en los cinco casos. Menor latencia observada.
2. **Gemini 3.5 Flash:** también con capa gratuita publicada; probado con el mismo contrato, temperatura
   y presupuesto. Presentó alta demanda y tiempos agotados durante la medición.
3. **Proveedor simulado:** determinista, sin red ni llave, para CI. No reemplaza la evidencia real.

## Decisión

Se selecciona **Gemini 3.5 Flash-Lite** como configuración operativa de desarrollo: completó
**10/10 solicitudes** de los cinco hallazgos repetidos dos veces, con formato e identidad válidos y
promedio de **1,535 ms**. El 3-oct Mauricio confirmó que Gemini será el proveedor provisional. Se
registra esa decisión directa para fijar la selección operativa del sprint; no se presenta como una
votación ni como unanimidad del equipo. Si el equipo propone otro proveedor en una revisión posterior,
se documentará una nueva decisión.

- Modelo: `gemini-3.5-flash-lite`; temperatura 0; salida JSON estructurada.
- Presupuesto por análisis: **5,120 tokens de salida**; máximo **1,024 por explicación**.
- Máximo 120 **palabras** por explicación, validado por separado. Una prueba con 120 tokens produjo
  `MAX_TOKENS`, por lo que ese tope anterior no era adecuado para el JSON.
- Una instancia de servicio por análisis; reserva antes de cada consulta, sin reembolsar fallos.
- Timeout HTTP 30 s y espera del servicio 35 s. Sin reintentos ni conmutación automática de modelo.
- Pruebas automatizadas: proveedor simulado por defecto y conexiones bloqueadas.

No se afirma un límite de tokens totales: el presupuesto anterior cubre salida, mientras los tokens
de entrada se registran aparte. El control global de otras operaciones de IA debe integrarse cuando
esas operaciones existan.

## Cuota gratuita y consultas por análisis

Google indica que las cuotas RPM (peticiones por minuto), TPM (tokens de entrada por minuto) y RPD
(peticiones por día) dependen del nivel, proyecto y modelo; el valor activo se consulta en AI Studio y
puede cambiar. Las RPD se reinician a medianoche del Pacífico. La documentación consultada el
3-oct-2026 confirma que `gemini-3.5-flash-lite` es estable y que su precio estándar de entrada/salida
en nivel Free es gratuito. Fuentes oficiales: [modelo](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite),
[precios](https://ai.google.dev/gemini-api/docs/pricing), [límites](https://ai.google.dev/gemini-api/docs/rate-limits).

| Modelo | RPM del proyecto | TPM del proyecto | RPD del proyecto |
|---|---|---|---|
| Gemini 3.5 Flash-Lite | Valor activo visible solo en AI Studio del proyecto | Valor activo visible solo en AI Studio | Valor activo visible solo en AI Studio |
| Gemini 3.5 Flash | Valor activo visible solo en AI Studio del proyecto | Valor activo visible solo en AI Studio | Valor activo visible solo en AI Studio |

Se intentó abrir la consola de cuotas, pero la sesión del navegador no está autenticada. No se ingresó
ningún correo, contraseña ni llave. Por ello no es posible certificar los números concretos de este
proyecto desde esta sesión. La selección provisional no depende de una votación: se tomó por
instrucción directa de Mauricio. Queda anotado que el titular de la cuenta puede revisar las cuotas
en AI Studio si necesita ajustar la configuración. No se inventan cifras ni se declara una encuesta
inexistente.

Con cinco hallazgos y esta configuración se hacen **cinco solicitudes de generación por análisis**,
una por explicación; con tope 0 se hacen cero. Con H hallazgos, a lo sumo `min(H, 5)` para el
presupuesto predeterminado. La comparación consume 20 intentos: 2 modelos × 5 casos × 2 rondas;
los sondeos de diagnóstico son adicionales. El listado de modelos no se ejecuta en cada análisis.
No se activó facturación ni se usaron herramientas de búsqueda de pago.

## Consecuencias

- El proveedor queda desacoplado de FastAPI y del motor estático. CI no depende de disponibilidad.
- El resultado conserva id/archivo/línea/regla y solo puede citar ids de contexto existentes.
- Formato válido no garantiza veracidad: la salida sigue `sin_validar` hasta revisión y sandbox.
- La capa gratuita puede devolver 503, 429 o agotar el tiempo de espera. El llamador mantiene el
  reporte estático y adjunta el aviso que entrega la capa.
- Solo se usa el corpus sintético mientras no exista enmascarado de secretos y consentimiento.
- Los resultados de esta comparación no deben convertirse en los esperados independientes de A21.

## Comprobación

Desde `api/`:

```powershell
py -3.12 -m ruff check --target-version py312 app/ia tests/test_ia_provider.py
py -3.12 -m pytest -q
# Con LLM_API_KEY cargada temporalmente:
py -3.12 -m app.ia.benchmark --repeats 2 --interval 15 --output ../docs/insumos/sprint-02/santiago-evidencias-ia/comparativa-nueva.json
```

La comparación usa los hallazgos escritos en el README del corpus (RF-07, RF-08, RF-13, RF-14, RF-15),
fragmentos leídos como texto, hash SHA-256, temperatura 0 y condiciones iguales. Registra formato
e identidad válidos sí/no, latencia, HTTP, estado y tokens. No evalúa concordancia con los esperados
de Mary ni ejecuta los fragmentos.

## Evidencia

- [Reporte A08](../insumos/sprint-02/santiago-ia-proveedor.md): integración y uso.
- [Pruebas locales](../insumos/sprint-02/santiago-evidencias-ia/pruebas-automatizadas.md):
  **31 pruebas correctas**, lint sin hallazgos.
- [Mediciones y respuestas](../insumos/sprint-02/santiago-evidencias-ia/comparativa-2026-09-29.json):
  resultados individuales, incluidos los fallidos, y consumo comunicado por Google.
- [Tabla comparativa](../insumos/sprint-02/santiago-evidencias-ia/comparativa-resumen.md): Flash-Lite
  10/10 válidos, Flash 1/10. Las latencias de fallos son tiempos hasta error/timeout.
- [Diagnóstico](../insumos/sprint-02/santiago-evidencias-ia/diagnostico-2026-09-29.md):
  autenticación HTTP 200, alta demanda, truncamiento con 120 tokens y correcciones.

## Registro de consulta y decisión

**No hubo encuesta formal.** Por instrucción directa de Mauricio Santiago De Luis, responsable de A10,
se selecciona Gemini 3.5 Flash-Lite como modelo inicial y el proveedor simulado para CI y desarrollo
sin red. Es una decisión provisional de configuración, no una afirmación de votos ni de unanimidad.
Los valores numéricos RPM/TPM/RPD son específicos de la cuenta y no se muestran en la documentación
pública; se pueden consultar en AI Studio si el titular decide ajustar el límite operativo documentado
arriba.
