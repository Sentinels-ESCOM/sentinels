# ADR-0005 — Proveedor inicial de IA y presupuesto de explicación

- **Estado:** propuesta con validación técnica; ratificación del equipo pendiente.
- **Fecha:** 2026-09-29 · **Decide:** equipo Sentinels · **Consultado:** Mauricio Santiago De Luis.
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
promedio de **1,535 ms**. La decisión de equipo permanece en propuesta hasta registrar su votación.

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

Google publica entrada/salida gratuitas para ambos candidatos en
[precios oficiales](https://ai.google.dev/gemini-api/docs/pricing). La disponibilidad y los valores
RPM (peticiones por minuto), TPM (tokens de entrada por minuto) y RPD (peticiones por día) dependen del
proyecto/modelo; no son cifras universales ni garantizadas. Las RPD se reinician a medianoche del
Pacífico. Fuente: [límites oficiales](https://ai.google.dev/gemini-api/docs/rate-limits), consultada
el 29-sep-2026.

| Modelo | RPM del proyecto | TPM del proyecto | RPD del proyecto |
|---|---|---|---|
| Gemini 3.5 Flash-Lite | Pendiente de consultar en AI Studio | Pendiente | Pendiente |
| Gemini 3.5 Flash | Pendiente de consultar en AI Studio | Pendiente | Pendiente |

La página de cuotas requirió iniciar sesión en el navegador disponible. La llave permite consultar
Gemini, pero no sustituye la sesión del dueño para leer esos límites. **No se considera A10 cerrado
al 100 %** mientras falten estos valores y la encuesta.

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

## Encuesta del equipo

**Pendiente de recibir.** No hay resultado de encuesta sobre proveedor/modelo en los insumos
consultados. La preferencia técnica de Mauricio es Flash-Lite por los resultados anteriores; no
equivale a una votación de once personas. Para ratificar, agregar fecha, opciones, número de votos por
opción y acuerdo del equipo, junto con las cuotas reales.
