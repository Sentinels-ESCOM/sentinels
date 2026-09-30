"""Consulta manual a Gemini con un caso sintético; no imprime la llave."""

import asyncio
import json
import os

from .contracts import ExplanationRequest
from .factory import provider_from_environment
from .service import ExplanationService


def main() -> None:
    if os.getenv("LLM_PROVIDER", "").strip().lower() != "gemini":
        raise SystemExit("Configura LLM_PROVIDER=gemini antes de ejecutar esta comprobación.")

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
            max_tokens_per_analysis=int(os.getenv("LLM_MAX_TOKENS_PER_ANALYSIS", "120")),
            timeout_seconds=float(os.getenv("LLM_TIMEOUT_SECONDS", "25")),
        ).explain(request)
    )
    payload = {
        "estado": outcome.status,
        "proveedor": outcome.provider,
        "modelo": outcome.model,
        "advertencia": outcome.warning,
        "explicacion": outcome.explanation.explanation if outcome.explanation else None,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
