# SP1-A08 - Comparativa de proveedores de modelos de lenguaje

- **Responsable:** Mauricio Santiago de Luis
- **Fecha de investigación:** 2026-09-26
- **Estado:** propuesta para votar en ADR-0005. No crea cuentas, no registra tarjetas y no consume una API.
- **Alcance que respalda:** RF-19, RF-21, RF-22, RF-24 y RNF-05.

## Necesidad de Sentinels

El modelo no decide por sí solo que existe un defecto. Las reglas estáticas encuentran y localizan el
hallazgo; el modelo recibe un hallazgo estructurado y el contexto opcional del proyecto para explicarlo
en español, proponer un `diff` y, si aplica, ayudar a redactar una prueba. Todo resultado generado por
modelo se etiqueta `instrumento=ia`; solo se marca como validado después de la ejecución aislada.

El proveedor debe integrarse detrás de una interfaz propia para no acoplar FastAPI a un SDK:

```text
generate_explanation(finding, project_context, limits) -> LlmExplanation
```

`LlmExplanation` debe validar un esquema JSON con explicación, justificación, `diff` opcional,
supuestos y advertencias. La clave vive solo en el servidor como `LLM_API_KEY`; la interfaz web nunca
la recibe. Antes de invocar al modelo se enmascaran secretos detectados y se limita el tamaño de código,
contexto y salida.

## Comparativa de costo, límites y capa gratuita

Precios consultados el 2026-09-26, en USD por millón de tokens de texto de entrada/salida. Los límites
reales dependen de cuenta, región, modelo y nivel de uso; se verifican en la consola del proveedor antes
de la demo. Un plan gratuito no es una autorización para enviar código confidencial.

| Proveedor y modelo de referencia | Entrada / salida por 1M tokens | Capa gratuita y límites publicados | Estimado por análisis* | Riesgo o nota relevante |
|---|---:|---|---:|---|
| Google Gemini 3.8 Flash | USD 0.75 / 3.75 en pago | Hay capa gratuita con acceso limitado a modelos y cuotas por proyecto; mide RPM, TPM y RPD. | USD 0.0135 en pago; USD 0 mientras exista cuota gratuita. | En servicios sin pago Google puede usar entradas/salidas para mejorar productos; exige aviso y consentimiento explícito. |
| Google AI Plus para estudiantes (México; app Gemini) | No es tarifa de API | Un año sin costo, 400 GB, límites de uso 2× y acceso a Gemini Omni; se puede canjear hasta el 31-dic-2026. | No aplica a Sentinels. | Es una suscripción personal para la app; no concede una llave ni cuota adicional de Gemini Developer API. Al terminar, cobra MXN 99/mes si no se cancela. |
| OpenAI GPT-5 mini | USD 0.25 / 2.00 | Sin capa API gratuita. En Tier 1: 500 RPM y 500,000 TPM; los límites crecen por nivel. | USD 0.0060 | Buen contrato de API y salida estructurada; requiere presupuesto aprobado. |
| Mistral Small 4 | USD 0.15 / 0.60 | El plan Free anuncia acceso limitado a Studio y USD 10 de créditos de API; los límites efectivos se consultan en Studio. | USD 0.0024 | Menor costo de las opciones pagadas comparadas; calidad para diffs Python debe medirse con el corpus del proyecto. |
| Anthropic Claude Sonnet 5 | USD 2.00 / 10.00 | No se toma una capa gratuita como supuesto para la API; sus límites devuelven 429 y `retry-after` al excederse. | USD 0.0360 | Alternativa de mayor costo; se considera solo si el benchmark justifica su calidad. |

\*Supuesto reproducible: 8,000 tokens de entrada (hallazgo, fragmento y contexto) + 2,000 tokens de
salida (explicación y diff). Fórmula: `(8,000 / 1,000,000 × precio_entrada) + (2,000 / 1,000,000 × precio_salida)`.
No incluye caché, herramientas, impuestos ni reintentos. Para 100 análisis con ese supuesto: Gemini
pago USD 1.35, OpenAI USD 0.60, Mistral USD 0.24 y Claude USD 3.60.

Fuentes: [Gemini: precios](https://ai.google.dev/gemini-api/docs/pricing),
[Gemini: límites](https://ai.google.dev/gemini-api/docs/rate-limits),
[Gemini para estudiantes en México](https://gemini.google/mx/students/?hl=es-419),
[condiciones de la oferta estudiantil](https://one.google.com/offer/studentoffer8?hl=es-MX),
[inicio de Gemini Developer API](https://ai.google.dev/gemini-api/docs/get-started),
[OpenAI: GPT-5 mini](https://developers.openai.com/api/docs/models/gpt-5-mini),
[Mistral: precios de inferencia](https://docs.mistral.ai/inference/pricing),
[Mistral: plan Free](https://mistral.ai/pricing/) y
[Anthropic: Claude Sonnet 5](https://www.anthropic.com/news/claude-sonnet-5).

## Oferta vigente de Gemini para estudiantes en México

La promoción vigente en México es el **plan Google AI Plus para estudiantes**, no una beca de la API.
Da un año sin costo con límites de uso de Gemini dos veces mayores, 400 GB de almacenamiento y acceso
a Gemini Omni. Se puede canjear hasta el **31 de diciembre de 2026**. Salvo cancelación previa, al
terminar el año se cobra **MXN 99 al mes**. Google puede cambiar límites de uso; por ello no se debe
prometer un número fijo de mensajes al equipo.

Es útil para que cada integrante investigue, redacte y pruebe prompts manualmente en la app Gemini,
pero **no puede ser la credencial del backend de Sentinels**: la suscripción no documenta una llave de
API, crédito de API ni aumento de cuotas de Gemini Developer API. Para el producto, una cuenta de
estudiante y la cuota API son recursos separados.

### Cómo obtener la oferta estudiantil

1. Confirmar que se tiene 18 años o más, inscripción vigente en educación superior y una Cuenta de
   Google **personal**. La elegibilidad final para ESCOM-IPN la decide SheerID; no se debe asumir que
   basta con pertenecer al equipo.
2. Entrar desde una computadora a [Gemini para estudiantes México](https://gemini.google/mx/students/?hl=es-419)
   o a [Google One para estudiantes](https://one.google.com/ai-student), elegir el plan para estudiantes
   y seguir la verificación de SheerID con el correo institucional o los comprobantes que solicite.
3. Tener una cuenta de Google Payments y una forma de pago válida. Leer la fecha exacta de cobro antes
   de confirmar: es necesaria para registrarse aunque el primer año no tenga costo.
4. Al activarla, anotar la fecha de renovación y cancelarla antes de que termine el periodo si no se
   desea el cobro mensual. Google solicita volver a comprobar la condición de estudiante para conservar
   ofertas estudiantiles que lo requieran.

No es elegible quien usa una cuenta supervisada, participa en un grupo familiar de Google One o tiene
ciertas suscripciones adquiridas por terceros. La oferta no está disponible en una cuenta de
Workspace for Education entregada por la institución; se usa la cuenta personal para el plan y el correo
escolar únicamente para la verificación cuando SheerID lo solicite.

### Cómo obtener cuota gratuita de API para Sentinels

Esta es la vía técnica independiente que serviría al sistema, aun si ningún integrante canjea la oferta
estudiantil:

1. Con una cuenta autorizada por el equipo, abrir Google AI Studio y aceptar las condiciones. Para una
   cuenta nueva, AI Studio crea un proyecto y una llave; también permite crear un par llave-proyecto
   desde su página de claves.
2. Conservar el proyecto en el nivel **Free**, comprobar en AI Studio sus RPM, TPM y RPD vigentes para
   el modelo seleccionado, y configurar `LLM_API_KEY` únicamente en el servidor. La llave no se guarda
   en Git, `.env.example`, frontend ni capturas.
3. Ejecutar el benchmark con corpus sintético y un presupuesto de tokens. La capa Free tiene modelos y
   cuota limitados; al alcanzar el límite, Sentinels devuelve el reporte estático y no cambia
   silenciosamente de proveedor.
4. No activar facturación ni una llave de nivel pagado sin autorización del equipo. Pasar a pago enlaza
   facturación y, según la documentación vigente, requiere prepagar al menos USD 5 o su equivalente.

## Recomendación

Se recomienda mantener la abstracción de proveedor desde Sprint 2 y tomar una decisión de servicio al
inicio de Sprint 6, después de un benchmark pequeño y reproducible. Para las pruebas académicas de
Sprint 6, **Gemini Flash en la capa gratuita de Developer API** es la opción provisional de menor barrera
económica, pero solo para corpus sintético, repositorios públicos o contenido cuyo dueño haya aceptado
expresamente el uso de ese servicio. El plan Google AI Plus para estudiantes no sustituye esa cuota API.
Si falta consentimiento, se debe omitir la explicación de IA y conservar el reporte estático; nunca se
manda el código en silencio.

Si el equipo aprueba presupuesto o no puede usar la capa gratuita por privacidad, **Mistral Small 4** es
el primer candidato de pago por su costo estimado. Esta no es una promesa de mejor calidad: antes de
adoptarlo, el benchmark debe comprobar español, formato JSON, exactitud del `diff` y utilidad sobre el
corpus. OpenAI GPT-5 mini y Claude Sonnet 5 quedan como comparadores de calidad, no como dependencias
del MVP.

## Controles de costo, privacidad y confiabilidad

| Control | Decisión propuesta |
|---|---|
| Presupuesto | `LLM_MAX_TOKENS_PER_ANALYSIS` y una cuota diaria por usuario. Si se agota, responder con hallazgos estáticos y explicar que no hubo generación de IA. |
| Contenido | Enmascarar secretos antes del prompt; no enviar `.env`, credenciales, claves, archivos binarios ni el repositorio completo si basta el fragmento. |
| Consentimiento | Mostrar al usuario el proveedor y advertir cuando se use una capa gratuita con tratamiento de datos distinto. Sin consentimiento, no invocar el modelo. |
| Salida | Exigir JSON y límite de salida; rechazar una respuesta fuera del esquema en vez de mostrarla como hallazgo. |
| Reintentos | Ante 429 o timeout, reintentar como máximo una vez con espera acotada; registrar el motivo y no ocultar el fallo. |
| Trazabilidad | Guardar proveedor, modelo, versión/configuración, tokens de entrada/salida, costo estimado y fecha. El texto de usuario no se registra en logs de depuración. |
| Pruebas | En pruebas automatizadas usar un proveedor falso; ninguna suite requiere una llave ni hace llamadas pagadas. |
| Validación | Un `diff` del modelo es propuesta. Solo el sandbox y las pruebas determinan el estado de validación. |

## Benchmark requerido antes de ADR-0005

Se ejecutan al menos 20 casos del corpus con el mismo prompt y los mismos límites para los candidatos
que el equipo pueda usar. Cada respuesta se califica por: (1) JSON válido, (2) español comprensible,
(3) cita correcta de archivo/línea/regla, (4) uso pertinente del contexto, (5) ausencia de secretos en
la salida y (6) `diff` aplicable cuando se solicita. Se publican tasa de formato válido, costo real,
latencia y ejemplos fallidos, sin copiar secretos ni código privado.

La persona que integre el benchmark debe proponer proveedor, modelo, límite por análisis y presupuesto;
el equipo vota y registra esa decisión en ADR-0005. Este documento cumple SP1-A08 como comparativa y
recomendación inicial, pero no sustituye la votación.
