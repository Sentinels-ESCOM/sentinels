"""Comparación reproducible, exclusivamente sobre el corpus sintético de Sprint 1.

No importa ni ejecuta los archivos del corpus. Las respuestas miden formato y
latencia; no sustituyen las explicaciones esperadas de Mary ni la evaluación A21.
"""

import argparse
import asyncio
import hashlib
import json
import os
import platform
import time
from datetime import UTC, datetime
from pathlib import Path

from .contracts import ExplanationRequest
from .gemini import GeminiProvider
from .provider import ProviderUnavailableError
from .service import ExplanationService

CASES = (
    ("01_nombres_incorrectos.py", 3, "RF-07", "baja", 3, 3),
    ("02_sin_docstrings.py", 4, "RF-08", "baja", 4, 7),
    ("03_eval_inseguro.py", 20, "RF-13", "critica", 19, 20),
    ("04_sql_fstring.py", 9, "RF-14", "alta", 6, 11),
    ("05_contrasena_hardcodeada.py", 5, "RF-15", "alta", 5, 5),
)


def corpus_requests() -> list[ExplanationRequest]:
    root = Path(__file__).resolve().parents[3] / "docs/insumos/sprint-01/corpus-v0"
    requests = []
    for index, (filename, line, rule, severity, start, end) in enumerate(CASES, 1):
        lines = (root / filename).read_text(encoding="utf-8").splitlines()
        requests.append(ExplanationRequest(
            finding_id=f"CORPUS-{index:02d}-L{line}", file_path=filename,
            line=line, rule=rule, severity=severity,
            code_fragment="\n".join(lines[start - 1:end]),
        ))
    return requests


async def compare(args: argparse.Namespace) -> dict:
    api_key = os.environ.get("LLM_API_KEY", "")
    if not api_key.strip():
        raise SystemExit("Configura LLM_API_KEY localmente para la comparación real.")
    results = []
    report = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "python": platform.python_version(), "temperatura": 0,
        "tokens_salida_por_consulta": 1024, "tokens_salida_por_analisis": 5120,
        "repeticiones": args.repeats, "pausa_entre_consultas_s": args.interval,
        "timeout_transporte_s": 30, "timeout_servicio_s": 35,
        "reintentos_automaticos": 0,
        "alcance": "Formato, identidad y latencia; no evaluación semántica A21.",
        "resultados": results,
    }
    for repetition in range(1, args.repeats + 1):
        for model in args.models:
            telemetry = {}

            def transport(request, timeout, telemetry=telemetry):
                try:
                    response = GeminiProvider._post_request(request, timeout)
                except ProviderUnavailableError as error:
                    telemetry["http"] = error.http_status
                    telemetry["diagnostico"] = str(error)
                    raise
                telemetry["http"] = 200
                # Solo contadores. No persiste headers, llave, ids de cuenta ni firmas.
                usage = response.get("usageMetadata", {})
                telemetry["uso_tokens"] = {
                    field: usage[field] for field in (
                        "promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount", "totalTokenCount"
                    ) if field in usage
                }
                return response

            provider = GeminiProvider(api_key, model=model, transport=transport)
            service = ExplanationService(provider, 5120, max_tokens_per_explanation=1024)
            for request in corpus_requests():
                if results:
                    await asyncio.sleep(args.interval)
                telemetry.clear()
                start = time.perf_counter()
                outcome = await service.explain(request)
                elapsed_ms = round((time.perf_counter() - start) * 1000)
                row = {
                    "repeticion": repetition, "modelo": model,
                    "hallazgo_id": request.finding_id, "archivo": request.file_path,
                    "linea": request.line, "regla": request.rule,
                    "fragmento_sha256": hashlib.sha256(request.code_fragment.encode()).hexdigest(),
                    "formato_e_identidad_validos": outcome.explanation is not None,
                    "tiempo_ms": elapsed_ms, "estado": outcome.status,
                    "advertencia": outcome.warning, **telemetry,
                    "respuesta": outcome.explanation.to_mapping() if outcome.explanation else None,
                }
                results.append(row)
                print(json.dumps({key: row[key] for key in (
                    "repeticion", "modelo", "hallazgo_id", "tiempo_ms", "estado"
                )}, ensure_ascii=False), flush=True)
                if args.output:
                    # Artefacto generado, actualizado en cada caso para conservar fallos.
                    args.output.parent.mkdir(parents=True, exist_ok=True)
                    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", default=["gemini-3.5-flash-lite", "gemini-3.5-flash"])
    parser.add_argument("--repeats", type=int, choices=(1, 2), default=2)
    parser.add_argument("--interval", type=float, default=15)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.interval < 0:
        parser.error("--interval no puede ser negativo")
    report = asyncio.run(compare(args))
    rows = report["resultados"]
    valid = sum(row["formato_e_identidad_validos"] for row in rows)
    print(f"Respuestas válidas: {valid}/{len(rows)}. No mide corrección semántica.")


if __name__ == "__main__":
    main()
