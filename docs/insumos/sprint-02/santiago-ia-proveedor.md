# SP2-A08 — Capa del proveedor de IA

- **Responsable:** Mauricio Santiago De Luis.
- **Fecha:** 29 de septiembre de 2026 (hora de Ciudad de México).
- **Rama:** `feat/nucleo/ia-proveedor`.
- **Resultado:** implementación validada con pruebas locales y respuestas reales de Gemini.
- **Alcance:** RNF-05, RNF-12 y contrato provisional de RF-21; integración posterior con SP2-A12/A09.

## Qué se entrega

La capa recibe un hallazgo estático y un fragmento como texto. El proveedor simulado permite trabajar
sin red; Gemini explica el hallazgo. El servicio valida esquema, máximo 120 palabras, identidad
(id, archivo, línea y regla) e ids de contexto. Una respuesta aceptada queda `sin_validar`: el JSON
pasó los controles, pero no se ejecutó ninguna recomendación en sandbox.

El llamador conserva siempre el reporte estático. Esta capa devuelve una explicación opcional y un
aviso; no construye por sí sola el reporte completo ni expone todavía un endpoint de FastAPI.

| Archivo en `api/app/ia/` | Función |
|---|---|
| `provider.py` | Interfaz común y error externo con código HTTP seguro. |
| `simulated.py` | Respuesta determinista y simulación de espera infinita. |
| `gemini.py` | API REST autenticada en encabezado, temperatura 0 y salida estructurada. |
| `contracts.py` / `explanation.schema.json` | Contrato, límite de palabras e identidad del hallazgo. |
| `service.py` | Presupuesto compartido por análisis, timeout y fallos controlados. |
| `factory.py` | Variables de Sprint 2 y compatibilidad con los nombres anteriores. |
| `manual_check.py` | Una consulta real reproducible; devuelve código 0 solo si hay respuesta válida. |
| `benchmark.py` | Dos modelos × cinco casos × dos repeticiones, sin ejecutar el corpus. |
| `LEEME.md` | Guía de uso, integración y comandos con entrada oculta de la llave. |

## Configuración comprobada

Gemini `gemini-3.5-flash-lite`, temperatura 0, máximo 1,024 tokens de salida por consulta y 5,120
por análisis. Una instancia del servicio se comparte entre los hallazgos del mismo análisis.
Cada consulta reserva su máximo antes de enviarse; incluso si falla, la reserva no se devuelve.
Con presupuesto cero o agotado no se consulta. No hay reintentos automáticos.

El límite de salida no incluye tokens de entrada ni representa un tope monetario. La comparación
registra ambos consumos reportados por Google. Los 120 de RF-21 son **palabras**: una prueba real con
120 tokens terminó en `MAX_TOKENS`, por lo que se corrigió esa confusión.

El transporte espera 30 s y el servicio 35 s. Las excepciones HTTP, de conexión y timeout se convierten
en aviso para el reporte estático. Un JSON truncado, inválido o con identidad cambiada se descarta.

## Pruebas automatizadas, sin llave ni red

Ejecutado en Windows / Python 3.12.8 desde `api/`:

```powershell
py -3.12 -m ruff check --target-version py312 app/ia tests/test_ia_provider.py
py -3.12 -m pytest -q
```

```text
All checks passed!
...............................                                          [100%]
31 passed in 0.30s
```

La suite bloquea conexiones y limpia la configuración externa. Comprueba proveedor simulado, tope
cero, presupuesto concurrente, timeout, errores HTTP 400/401/403/404/429/503, salida truncada,
esquema, identidad, contexto y variables. Detalle en
[pruebas-automatizadas.md](santiago-evidencias-ia/pruebas-automatizadas.md).

## Evidencia real

La llave autenticó correctamente `GET /v1beta/models` (HTTP 200). El adaptador Python del repositorio
obtuvo respuestas reales de Flash-Lite y el servicio validó los cinco hallazgos en dos rondas:
**10 de 10 con formato e identidad válidos**. Las respuestas y sus tiempos están en
[comparativa-2026-09-29.json](santiago-evidencias-ia/comparativa-2026-09-29.json), junto con todos los
resultados del modelo Flash, incluidos sus fallos.
La [tabla resumida](santiago-evidencias-ia/comparativa-resumen.md) facilita revisar las veinte
mediciones. La [consulta manual final](santiago-evidencias-ia/consulta-manual.md) conserva la salida
completa del comando y el caso de presupuesto cero.

Ejemplo real del caso `CORPUS-03-L20`, primera ronda, Flash-Lite: HTTP 200 en **1,550 ms**, 237 tokens
de entrada y 168 de salida; estado `sin_validar`. La explicación señala que `eval()` con entrada
del usuario puede ejecutar código arbitrario y aconseja usar un analizador limitado. Archivo,
línea y regla coinciden con el hallazgo de entrada. No se ejecutó el fragmento.

Los timeouts iniciales no probaban que la llave fuera inválida. El diagnóstico posterior identificó
alta demanda (HTTP 503), un límite de espera demasiado corto para Flash y truncamiento con 120
tokens. Se conserva el detalle de esos sondeos en
[diagnostico-2026-09-29.md](santiago-evidencias-ia/diagnostico-2026-09-29.md).

## Cómo reproducir y explicarlo

La [guía de uso](../../../api/app/ia/LEEME.md) contiene el comando completo para introducir la llave
sin mostrarla ni escribirla en el historial. Desde `api/`, con variables ya configuradas:

```powershell
py -3.12 -m app.ia.manual_check
py -3.12 -m app.ia.benchmark --repeats 2 --interval 15 --output ../docs/insumos/sprint-02/santiago-evidencias-ia/comparativa-nueva.json
```

Guion de demostración: «El motor estático detecta el problema; esta capa envía el hallazgo a Gemini y
valida su explicación. Si Gemini falla, el aviso permite mostrar el reporte estático; con presupuesto
cero ni siquiera se consulta».

## Alcances pendientes y revisión de contenido

SP2-A08 tiene evidencia técnica local y real. La integración HTTP depende de SP2-A12; el contrato
final se coordina con Sergio en A09. No se declara que toda la aplicación web/API esté desplegada.

Formato válido no demuestra corrección semántica. Por ejemplo, la respuesta del caso de docstrings
en la primera ronda menciona también `__init__`, además de la clase señalada: debe revisarse para
mantener la explicación centrada en un solo hallazgo. La evaluación independiente de Mary (A21) y
el sandbox siguen siendo necesarios. Estas respuestas no son el conjunto de esperados de A21.

La ADR de A10 conserva como pendientes los límites reales de la cuenta y el resultado de la votación
del equipo. La llave, número de proyecto y datos de cuenta no forman parte de la evidencia publicada.
