# ADR-0005 - Proveedor y modelo inicial de lenguaje

- **Estado:** propuesta
- **Fecha:** 2026-09-29 · **Decide:** equipo Sentinels (pendiente de votación) · **Consultado:** Mauricio
  Santiago de Luis · **Informado:** equipo y profesora al integrar el documento del Sprint 2

## Contexto y problema

Sentinels usa un proveedor externo por API para explicar hallazgos, proponer cambios, generar pruebas
y resumir resultados. El modelo no genera hallazgos ni valida recomendaciones. RF-21 exige una
explicación en español de máximo 120 palabras y salida en esquema JSON; RNF-05 exige un tope
configurable de consumo y RNF-12 que el análisis entregue el reporte estático si el proveedor falla.

La profesora pidió que la IA se implemente desde Sprint 2 y que sus resultados se midan. El documento
del Sprint 2 establece Gemini Flash gratuito como proveedor inicial provisional, con código sintético
del corpus hasta que exista el enmascarado de secretos. Las pruebas automáticas usan un proveedor
simulado y no consumen cuota.

## Opciones consideradas

1. **Gemini 3.7 Flash, capa gratuita.** Adaptador REST implementado, salida estructurada, temperatura
   0 y uso exclusivamente sobre corpus sintético durante este sprint. Los límites reales (RPM, TPM y
   RPD) se consultan en la cuenta de Google AI Studio del dueño de la llave, porque son por proyecto y
   pueden cambiar.
2. **Gemini 3.5 Flash, capa gratuita.** Segundo candidato para la comparación mínima: mismo contrato
   y misma temperatura, para medir formato válido y tiempo con los cinco hallazgos del corpus.
3. **Proveedor simulado.** No reemplaza a un modelo real; permite pruebas automatizadas sin red, sin
   llave y sin consumo. Es obligatorio en CI.

## Decisión

La decisión definitiva queda pendiente de dos evidencias obligatorias: la encuesta/votación del equipo
y la comparación de los dos modelos gratuitos sobre los cinco hallazgos del corpus. Hasta entonces se
adopta únicamente esta configuración **provisional de desarrollo**:

- Proveedor real preparado: `gemini`.
- Modelo inicial propuesto: `gemini-3.7-flash`.
- Temperatura: `0`.
- Tope inicial por explicación: `120` tokens de salida; `0` bloquea la consulta y conserva el reporte
  estático.
- Pruebas automatizadas: `simulado/determinista-v1`.

No se declara esta propuesta como aceptada ni se activa facturación. La llave vive solo en `.env` local
o en las variables del servidor; nunca en Git, documentos, capturas o mensajes.

## Consecuencias

- Bueno: la API queda desacoplada de Gemini y las pruebas no dependen de la red ni de una cuota.
- Bueno: el formato JSON se valida antes de mostrar una salida de IA.
- Malo: los límites gratuitos y la disponibilidad no son garantizados; una falla devuelve un reporte
  estático con aviso.
- Malo: hasta tener enmascarado de secretos, solo puede enviarse el corpus sintético o código con
  consentimiento explícito del dueño.
- Pendiente: una respuesta de IA permanece `sin_validar`; el sandbox de Sprint 6/8 decide si una
  propuesta conserva comportamiento.

## Comprobación

La propuesta de implementación se comprueba con:

```powershell
Set-Location api
py -3.12 -m ruff check --target-version py312 app/ia tests/test_ia_provider.py
py -3.12 -m pytest -q
```

La decisión final se comprueba cuando se guarde una tabla de **dos modelos gratuitos por cinco
hallazgos** con temperatura 0: modelo, archivo/línea/regla, formato válido (sí/no), tiempo en ms,
estado y observación. Se repite la corrida una vez y se registra la cuota visible en AI Studio: RPM,
TPM, RPD y cuántas consultas consume un análisis. La tabla debe indicar los diez resultados, incluso
los fallidos.

## Evidencia

- Implementación local de la capa en `api/app/ia/`: proveedor simulado, adaptador Gemini, límite 0,
  timeout y validación de esquema; `8 passed` y `ruff` sin hallazgos el 2026-09-29.
- Documentación de Gemini: la capa Free ofrece acceso limitado a modelos y sus límites se aplican por
  proyecto; se consultan en AI Studio. Fuentes: [precios](https://ai.google.dev/gemini-api/docs/pricing)
  y [límites](https://ai.google.dev/gemini-api/docs/rate-limits).
- Prueba real, sin persistir la llave: los preflights de `gemini-3.7-flash` y `gemini-3.5-flash` sobre
  `CORPUS-03-L20` devolvieron `sin_respuesta` al agotarse el timeout de 5 s; una llamada directa de
  3.7 agotó la lectura de red a 15 s sin recibir HTTP. TCP 443 hacia el servicio sí fue accesible. No
  permite concluir si la causa es llave, habilitación, cuota o ruta de red.
- **No medida todavía:** la comparación real de diez consultas y los RPM/TPM/RPD visibles en Google AI
  Studio. Se pospone hasta resolver el preflight; no se inventan métricas ni se repiten consultas que
  no devuelven respuesta.
- **No recibido todavía:** resultado de la encuesta/votación del equipo sobre proveedor/modelo. No se
  inventa ni se infiere de la encuesta de especialización del Sprint 1.
