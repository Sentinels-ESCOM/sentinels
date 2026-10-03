# Reporte individual de actividades — Sprint 2

## Datos de identificación

| Campo | Información |
|---|---|
| Nombre del equipo | Sentinels |
| Integrante | Mauricio Santiago De Luis |
| Subequipo | Núcleo — Inteligencia Artificial |
| Sprint | 2 |
| Rama de trabajo | `feat/nucleo/ia-proveedor` |
| Fecha de elaboración | 2 de octubre de 2026 |

## Resumen de cumplimiento

El cumplimiento global de las actividades asignadas es **95 %**. La capa de proveedor está implementada y probada; la única parte pendiente de cierre formal es completar en la ADR el resultado de la votación del equipo y los límites confirmados de la cuenta gratuita.

| Actividad | Descripción | Cumplimiento |
|---|---|---:|
| SP2-A08 | Capa del proveedor de IA en `api/app/ia/`, con proveedor simulado y Gemini | 100 % |
| SP2-A10 | ADR de selección de proveedor/modelo y comparativa de modelos gratuitos | 90 % |

## Actividades realizadas

### SP2-A08 — Capa del proveedor de IA

Se implementó una interfaz común para proveedores, un proveedor simulado para pruebas sin red y un adaptador de Gemini. La capa recibe un hallazgo estático y código/contexto como texto; valida la respuesta contra el contrato JSON, comprueba identidad, archivo, línea, regla, contexto y límite de 120 palabras. También controla presupuesto por análisis, tiempo de espera y errores del proveedor.

La implementación no reemplaza el reporte estático: si el modelo falla, devuelve un aviso para conservar el diagnóstico estático. Con presupuesto cero no realiza ninguna consulta. La respuesta aceptada se marca como `sin_validar`, porque esta actividad no ejecuta código generado por el modelo.

Pruebas realizadas:

- `ruff check`: sin errores.
- `pytest`: **31 pruebas aprobadas** en 0.30 s, sin llave y sin red.
- Consulta real autenticada contra Gemini Flash-Lite: **10 de 10** respuestas con formato e identidad válidos en cinco casos del corpus y dos rondas.
- Pruebas de fallos: presupuesto agotado, timeout, HTTP 400/401/403/404/429/503, JSON inválido/truncado, identidad incorrecta y contexto inválido.

### SP2-A10 — ADR y comparativa de proveedores

Se documentó la selección provisional de Gemini Flash-Lite, temperatura 0, máximo de 1,024 tokens de salida por consulta y presupuesto de 5,120 tokens por análisis. Se registró una comparativa de dos modelos gratuitos contra cinco hallazgos del corpus, con formato válido/no válido, tiempos y consumos reportados.

La ADR deja explícitamente pendientes la confirmación de los límites reales de la cuenta (RPM, TPM y RPD) y el resultado de la votación del equipo. No se incluyeron llaves, número de proyecto ni credenciales en el repositorio.

## Evidencias disponibles

Los archivos que respaldan este reporte son:

1. [Reporte técnico A08](santiago-ia-proveedor.md).
2. [Pruebas automatizadas](santiago-evidencias-ia/pruebas-automatizadas.md).
3. [Comparativa resumida](santiago-evidencias-ia/comparativa-resumen.md).
4. [Resultados completos en JSON](santiago-evidencias-ia/comparativa-2026-09-29.json).
5. [Consulta manual reproducible](santiago-evidencias-ia/consulta-manual.md).
6. [Diagnóstico de disponibilidad y límites observados](santiago-evidencias-ia/diagnostico-2026-09-29.md).
7. [ADR-0005 del proveedor de LLM](../../decisiones/ADR-0005-proveedor-llm.md).
8. Rama publicada en GitHub: `feat/nucleo/ia-proveedor`, commit `7ed5825`.

## Capturas que deben agregarse al documento de Teams/PDF

El repositorio no contiene capturas para estas actividades. Se deben tomar y pegar las siguientes, con una línea explicativa debajo de cada una:

1. **Pruebas locales:** terminal mostrando los comandos de Ruff y Pytest y el resultado `31 passed`.
2. **Código implementado:** editor o explorador mostrando `api/app/ia/` y los archivos `provider.py`, `simulated.py`, `gemini.py`, `contracts.py`, `service.py` y `factory.py`.
3. **Evidencia real:** vista de `comparativa-resumen.md` o del JSON donde se vean las 10 respuestas válidas, sin mostrar ninguna variable de entorno.
4. **ADR:** vista de `ADR-0005-proveedor-llm.md` mostrando la decisión, límites configurados y pendientes de validación.
5. **GitHub:** rama `feat/nucleo/ia-proveedor` y el commit `7ed5825` publicados en el repositorio.
6. **Búsqueda de secretos:** resultado de la búsqueda sin coincidencias de la llave o del número de proyecto.

Las capturas deben ocultar llaves, tokens, correos personales, números de proyecto y cualquier valor de `.env`. No debe capturarse ni compartirse la clave de Gemini.

## Pendientes para cerrar al 100 %

- Agregar a la ADR el resultado de la votación del equipo sobre proveedor/modelo.
- Confirmar y documentar RPM, TPM y RPD de la cuenta gratuita, usando solo datos numéricos; nunca compartir la llave.
- Integrar la capa con el esqueleto FastAPI de SP2-A12 y sustituir el esquema provisional cuando Sergio publique A09.
- Realizar la revisión semántica con las explicaciones esperadas de Mary (A21); el formato JSON válido por sí solo no demuestra que la explicación sea correcta.
- Integrar la rama a `develop` mediante la revisión del equipo.

