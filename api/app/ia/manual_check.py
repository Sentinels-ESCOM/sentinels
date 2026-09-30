"""Consulta manual a Gemini con un caso sintético; no imprime la llave."""

import asyncio
import json
import os

from .contracts import ExplanationRequest
from .factory import environment_setting, provider_from_environment
from .service import ExplanationService


def main() -> None:
    if environment_setting("LLM_PROVEEDOR", "LLM_PROVIDER", "").strip().lower() != "gemini":
        raise SystemExit("Configura LLM_PROVEEDOR=gemini antes de ejecutar esta comprobación.")

    request = ExplanationRequest(
        finding_id="CORPUS-03-L20",
        file_path="03_eval_inseguro.py",
        line=20,
        rule="RF-13",
        severity="critica",
        code_fragment="expresion_usuario = input(...)\nresultado = eval(expresion_usuario)",
    )
    outcome = asyncio.run(
        ExplanationService(
            provider=provider_from_environment(),
            max_tokens_per_analysis=int(environment_setting(
                "LLM_MAX_TOKENS_POR_ANALISIS", "LLM_MAX_TOKENS_PER_ANALYSIS", "5120"
            )),
            timeout_seconds=float(os.getenv("LLM_TIMEOUT_SECONDS") or "35"),
        ).explain(request)
    )
    payload = {
        "estado": outcome.status,
        "proveedor": outcome.provider,
        "modelo": outcome.model,
        "advertencia": outcome.warning,
        "respuesta": outcome.explanation.to_mapping() if outcome.explanation else None,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    raise SystemExit(0 if outcome.explanation else 1)


if __name__ == "__main__":
    main()
