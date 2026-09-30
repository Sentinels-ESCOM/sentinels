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
| `factory.py` | Elige `simulado` por defecto o Gemini con `LLM_PROVIDER`, `LLM_API_KEY` y `LLM_MODEL`. |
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
7 passed in 0.17s
```

Las siete pruebas no usan red ni `LLM_API_KEY`: cubren proveedor simulado, tope 0, timeout,
respuesta inválida, contrato JSON de Gemini con transporte falso, fábrica sin llave y límite de 120
palabras.

## Consulta real de Gemini

No se realizó consulta real en esta computadora al momento de la entrega: no existe `.env` local ni
`LLM_API_KEY` configurada. Esto se registra como pendiente, no como resultado exitoso. La persona que
ejecute esta evidencia debe usar únicamente la llave gratuita propia y el corpus sintético, sin subir
la llave ni copiarla en el reporte.

En una terminal local, con las variables cargadas solo para esa sesión:

```powershell
$env:LLM_PROVIDER = "gemini"
$env:LLM_MODEL = "gemini-3.7-flash"
$env:LLM_MAX_TOKENS_PER_ANALYSIS = "120"
$env:LLM_API_KEY = "<llave-local-no-compartir>"
Set-Location api
py -3.12 -m app.ia.manual_check
```

La evidencia a pegar después es el estado, proveedor, modelo y explicación devuelta, sin registrar la
llave. Si la cuota se agota o el proveedor falla, la salida esperada es `sin_respuesta`, no una caída.
