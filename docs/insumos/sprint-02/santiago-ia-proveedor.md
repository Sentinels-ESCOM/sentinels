# SP2-A08 - Capa del proveedor de IA

- **Responsable:** Mauricio Santiago de Luis
- **Fecha:** 2026-09-29
- **Rama:** `feat/nucleo/ia-proveedor`
- **Alcance:** RNF-05 y RNF-12; contrato provisional de explicación de RF-21.

## Entrega implementada

La capa está en `api/app/ia/` y no depende de FastAPI para poder integrarse después con el esqueleto
de SP2-A12. No importa, evalúa ni ejecuta código analizado: recibe un fragmento como texto y lo delimita
como `DATOS_NO_CONFIABLES` en el prompt.

| Archivo | Propósito |
|---|---|
| `contracts.py` y `explanation.schema.json` | Contrato de la explicación: `hallazgo_id`, archivo, línea, regla, explicación, contexto usado y advertencias. Rechaza claves ausentes/sobrantes, tipos incorrectos y explicaciones de más de 120 palabras. |
| `provider.py` | Interfaz `LlmProvider` y error controlado ante indisponibilidad. |
| `simulated.py` | Proveedor determinista, con modo de espera infinita para probar timeout; no usa red ni llave. |
| `gemini.py` | Adaptador REST de Gemini con temperatura 0, salida JSON estructurada y llave enviada solo como encabezado. |
| `service.py` | Aplica el tope de tokens, timeout, validación de la respuesta y los estados `sin_presupuesto`, `sin_respuesta`, `descartada` o `sin_validar`. |
| `factory.py` | Elige `simulado` por defecto o Gemini con `LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL` y un timeout de transporte configurable. |
| `manual_check.py` | Consulta manual sobre el caso sintético `03_eval_inseguro.py`; no imprime la llave. |

Con `LLM_MAX_TOKENS_PER_ANALYSIS=0`, el servicio no llama al proveedor y devuelve un aviso. Si el
proveedor tarda más que el tiempo configurado, no rompe el análisis: devuelve el reporte estático con
aviso, conforme a RNF-12. La salida válida queda en estado `sin_validar`; no se presenta como una
recomendación validada porque todavía no existe la comprobación del sandbox.

## Pruebas automatizadas

Comando ejecutado el 2026-09-29, desde `api/` con Python 3.12:

```powershell
py -3.12 -m ruff check --target-version py312 app/ia tests/test_ia_provider.py
py -3.12 -m pytest -q
```

Resultado:

```text
All checks passed!
8 passed in 0.17s
```

Las ocho pruebas no usan red ni `LLM_API_KEY`: cubren proveedor simulado, tope 0, timeout,
respuesta inválida, contrato JSON de Gemini con transporte falso, configuración de fábrica sin
exponer la llave y límite de 120 palabras.

## Consulta real de Gemini

Se realizaron pruebas reales el 2026-09-29 usando una llave cargada exclusivamente como variable
temporal de la sesión; no se guardó en `.env`, Git, este archivo, capturas ni salida de comandos. El
caso consultado fue `CORPUS-03-L20` de `03_eval_inseguro.py` (código sintético). En ambos modelos se
configuraron temperatura `0`, máximo `120` tokens, timeout de servicio `5 s` y timeout de transporte
`15 s`.

| Modelo | Caso | Resultado observable | Interpretación |
|---|---|---|---|
| `gemini-3.7-flash` | CORPUS-03-L20 | `sin_respuesta`; aviso de tiempo de espera | La explicación no llegó dentro del tiempo límite; el reporte estático se conservó. |
| `gemini-3.5-flash` | CORPUS-03-L20 | `sin_respuesta`; aviso de tiempo de espera | Mismo comportamiento seguro; no se afirma que el modelo o la llave sean inválidos. |

Una comprobación TCP a `generativelanguage.googleapis.com:443` fue exitosa, pero una llamada directa
del primer modelo agotó el timeout de lectura de `15 s` antes de recibir respuesta HTTP. Por ello no
hay base confiable para medir formato, calidad ni duración del modelo, y **no se ejecutaron las diez
consultas de la comparación** (dos modelos por cinco hallazgos): repetir solicitudes sin respuesta
podría consumir cuota sin aportar evidencia. La ADR queda en estado de propuesta.

Para completar la comparación pendiente, primero hay que verificar en Google AI Studio que la llave y
el proyecto tengan Gemini API habilitada y cuota Free disponible, y ejecutar desde una red que reciba
respuesta HTTP. Solo entonces se corren los cinco casos con cada modelo y se registran formato válido,
milisegundos, estado y límites RPM/TPM/RPD visibles en la cuenta.

En una terminal local, con las variables cargadas solo para esa sesión:

```powershell
$env:LLM_PROVIDER = "gemini"
$env:LLM_MODEL = "gemini-3.7-flash"
$env:LLM_MAX_TOKENS_PER_ANALYSIS = "120"
$env:LLM_TIMEOUT_SECONDS = "5"
$env:LLM_PROVIDER_TIMEOUT_SECONDS = "15"
$env:LLM_API_KEY = "<llave-local-no-compartir>"
Set-Location api
py -3.12 -m app.ia.manual_check
```

La evidencia a pegar después es el estado, proveedor, modelo y explicación devuelta, sin registrar la
llave. Si la cuota se agota o el proveedor falla, la salida esperada es `sin_respuesta`, no una caída.
