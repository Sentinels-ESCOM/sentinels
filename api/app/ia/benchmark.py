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

from .contracts import ContextItem, ExplanationRequest
from .gemini import GeminiProvider
from .provider import ProviderUnavailableError
from .service import ExplanationService
from .simulated import SimulatedProvider

# Corpus v0 (Sprint 1)
CASES = (
    ("01_nombres_incorrectos.py", 3, "RF-07", "baja", 3, 3),
    ("02_sin_docstrings.py", 4, "RF-08", "baja", 4, 7),
    ("03_eval_inseguro.py", 20, "RF-13", "critica", 19, 20),
    ("04_sql_fstring.py", 9, "RF-14", "alta", 6, 11),
    ("05_contrasena_hardcodeada.py", 5, "RF-15", "alta", 5, 5),
)

# Conjunto de evaluación Mary (Sprint 3: flores-evaluacion-ia-v1 / 04-hallazgos-esperados.md)
MARY_CASES = (
    ("H01", "01_nombres_incorrectos.py", 3, "RF-07", "baja", 3, 3),
    ("H02", "01_nombres_incorrectos.py", 5, "RF-07", "baja", 5, 5),
    ("H03", "01_nombres_incorrectos.py", 8, "RF-07", "baja", 8, 14),
    ("H04", "01_nombres_incorrectos.py", 11, "RF-07", "baja", 11, 14),
    ("H05", "01_nombres_incorrectos.py", 13, "RF-07", "baja", 11, 14),
    ("H06", "01_nombres_incorrectos.py", 14, "RF-07", "baja", 11, 14),
    ("H07", "01_nombres_incorrectos.py", 17, "RF-07", "baja", 17, 20),
    ("H08", "01_nombres_incorrectos.py", 19, "RF-07", "baja", 17, 20),
    ("H09", "02_sin_docstrings.py", 1, "RF-08", "baja", 1, 3),
    ("H10", "02_sin_docstrings.py", 4, "RF-08", "baja", 4, 13),
    ("H11", "02_sin_docstrings.py", 6, "RF-08", "baja", 6, 7),
    ("H12", "02_sin_docstrings.py", 9, "RF-08", "baja", 9, 10),
    ("H13", "02_sin_docstrings.py", 12, "RF-08", "baja", 12, 13),
    ("H14", "03_eval_inseguro.py", 10, "RF-13", "baja", 4, 11),
    ("H15", "03_eval_inseguro.py", 20, "RF-13", "critica", 14, 21),
    ("H16", "03_eval_inseguro.py", 28, "RF-13", "critica", 24, 28),
    ("H17", "04_sql_fstring.py", 9, "RF-14", "alta", 6, 11),
    ("H18", "04_sql_fstring.py", 17, "RF-14", "alta", 14, 20),
    ("H19", "05_contrasena_hardcodeada.py", 5, "RF-15", "alta", 5, 5),
    ("H20", "05_contrasena_hardcodeada.py", 7, "RF-15", "alta", 7, 7),
)


def corpus_requests(dataset: str = "corpus-v0", context_name: str | None = None) -> list[ExplanationRequest]:
    repo_root = Path(__file__).resolve().parents[3]
    corpus_root = repo_root / "docs/insumos/sprint-01/corpus-v0"
    
    context_items: tuple[ContextItem, ...] = ()
    if context_name:
        context_file = repo_root / f"docs/insumos/sprint-03/flores-evaluacion-ia-v1/{context_name}-esperado.json"
        if context_file.exists():
            c_data = json.loads(context_file.read_text(encoding="utf-8"))
            context_items = tuple(
                ContextItem(identifier=item["id"], phrase=item.get("frase_origen", item.get("texto", "")))
                for item in c_data.get("elementos", [])
            )

    requests = []
    if dataset == "flores-v1" or dataset == "mary":
        for hid, filename, line, rule, severity, start, end in MARY_CASES:
            lines = (corpus_root / filename).read_text(encoding="utf-8").splitlines()
            requests.append(ExplanationRequest(
                finding_id=hid, file_path=filename,
                line=line, rule=rule, severity=severity,
                code_fragment="\n".join(lines[start - 1:end]),
                context_items=context_items,
            ))
    else:
        for index, (filename, line, rule, severity, start, end) in enumerate(CASES, 1):
            lines = (corpus_root / filename).read_text(encoding="utf-8").splitlines()
            requests.append(ExplanationRequest(
                finding_id=f"CORPUS-{index:02d}-L{line}", file_path=filename,
                line=line, rule=rule, severity=severity,
                code_fragment="\n".join(lines[start - 1:end]),
                context_items=context_items,
            ))
    return requests


def imprimir_tabla_metricas(report: dict) -> None:
    """Imprime la tabla de métricas en formato Markdown exigida por SP4-A10 (RNF-17)."""
    rows = report.get("resultados", [])
    if not rows:
        print("\nNo hay resultados para mostrar.")
        return

    print("\n### Tabla de Métricas de Evaluación de IA (RNF-17)\n")
    print("| Rep | Modelo | Hallazgo | Archivo:Línea | Regla | Formato Válido | Citas Correctas | Contexto Usado | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |")
    print("|:---:|:---|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|")

    total_valid = 0
    total_citas_ok = 0
    for r in rows:
        hid = r.get("hallazgo_id", "")
        arch = r.get("archivo", "")
        lin = r.get("linea", "")
        reg = r.get("regla", "")
        mod = r.get("modelo", "")
        rep = r.get("repeticion", 1)
        fmt = "Sí" if r.get("formato_e_identidad_validos") else "No"
        citas = "Sí" if r.get("citas_correctas") else "No"
        ctx = ", ".join(r.get("contexto_usado", [])) or "—"
        tokens_info = r.get("uso_tokens", {})
        t_prompt = tokens_info.get("promptTokenCount", "—")
        t_out = tokens_info.get("candidatesTokenCount", "—")
        ms = r.get("tiempo_ms", 0)
        st = r.get("estado", "")
        if r.get("formato_e_identidad_validos"):
            total_valid += 1
        if r.get("citas_correctas"):
            total_citas_ok += 1

        print(f"| {rep} | {mod} | {hid} | `{arch}:{lin}` | {reg} | {fmt} | {citas} | {ctx} | {t_prompt} | {t_out} | {ms} | `{st}` |")

    total_n = len(rows)
    print(f"\n**Resumen:** {total_valid}/{total_n} con formato válido ({(total_valid/total_n)*100:.1f}%), {total_citas_ok}/{total_n} con citas correctas ({(total_citas_ok/total_n)*100:.1f}%).\n")


async def compare(args: argparse.Namespace) -> dict:
    api_key = os.environ.get("LLM_API_KEY", "")
    use_simulated = args.provider == "simulado" or not api_key.strip()
    if not use_simulated and not api_key.strip():
        raise SystemExit("Configura LLM_API_KEY localmente o usa --provider simulado.")
        
    results = []
    report = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "python": platform.python_version(), "temperatura": 0,
        "tokens_salida_por_consulta": 1024, "tokens_salida_por_analisis": 51200,
        "repeticiones": args.repeats, "pausa_entre_consultas_s": args.interval,
        "timeout_transporte_s": 30, "timeout_servicio_s": 35,
        "reintentos_automaticos": 0,
        "dataset": args.dataset,
        "contexto": args.context,
        "proveedor": "simulado" if use_simulated else "gemini",
        "alcance": "Formato, identidad, citas, contexto, tokens y latencia (RNF-17).",
        "resultados": results,
    }
    
    requests_list = corpus_requests(dataset=args.dataset, context_name=args.context)
    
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
                usage = response.get("usageMetadata", {})
                telemetry["uso_tokens"] = {
                    field: usage[field] for field in (
                        "promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount", "totalTokenCount"
                    ) if field in usage
                }
                return response

            if use_simulated:
                provider = SimulatedProvider()
                # Simular tokens comunicados por el proveedor para fines de métricas locales
                telemetry["http"] = 200
                telemetry["uso_tokens"] = {
                    "promptTokenCount": 215,
                    "candidatesTokenCount": 68,
                    "totalTokenCount": 283,
                }
            else:
                provider = GeminiProvider(api_key, model=model, transport=transport)
                
            service = ExplanationService(provider, 51200, max_tokens_per_explanation=1024)
            for request in requests_list:
                if results and not use_simulated:
                    await asyncio.sleep(args.interval)
                telemetry.clear()
                if use_simulated:
                    telemetry["http"] = 200
                    telemetry["uso_tokens"] = {
                        "promptTokenCount": 215,
                        "candidatesTokenCount": 68,
                        "totalTokenCount": 283,
                    }
                start = time.perf_counter()
                outcome = await service.explain(request)
                elapsed_ms = round((time.perf_counter() - start) * 1000)
                
                exp_map = outcome.explanation.to_mapping() if outcome.explanation else None
                
                # Comprobación de citas correctas (archivo, línea, regla y hallazgo id coinciden exactamente)
                citas_correctas = False
                contexto_usado = []
                if outcome.explanation:
                    citas_correctas = (
                        outcome.explanation.finding_id == request.finding_id
                        and outcome.explanation.file_path == request.file_path
                        and outcome.explanation.line == request.line
                        and outcome.explanation.rule == request.rule
                    )
                    contexto_usado = list(outcome.explanation.context_used)
                
                row = {
                    "repeticion": repetition, "modelo": model,
                    "hallazgo_id": request.finding_id, "archivo": request.file_path,
                    "linea": request.line, "regla": request.rule,
                    "fragmento_sha256": hashlib.sha256(request.code_fragment.encode()).hexdigest(),
                    "formato_e_identidad_validos": outcome.explanation is not None,
                    "citas_correctas": citas_correctas,
                    "contexto_usado": contexto_usado,
                    "tiempo_ms": elapsed_ms, "estado": outcome.status,
                    "advertencia": outcome.warning, **telemetry,
                    "respuesta": exp_map,
                }
                results.append(row)
                print(json.dumps({key: row[key] for key in (
                    "repeticion", "modelo", "hallazgo_id", "tiempo_ms", "estado", "citas_correctas"
                )}, ensure_ascii=False), flush=True)
                if args.output:
                    args.output.parent.mkdir(parents=True, exist_ok=True)
                    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", default=["gemini-3.5-flash-lite"])
    parser.add_argument("--dataset", choices=("corpus-v0", "flores-v1", "mary"), default="flores-v1",
                        help="Conjunto de evaluación a usar (flores-v1 / corpus-v0)")
    parser.add_argument("--context", choices=("01", "02", "03"), default=None,
                        help="Contexto de flores-evaluacion-ia-v1 a asociar (opcional)")
    parser.add_argument("--provider", choices=("gemini", "simulado"), default="gemini",
                        help="Proveedor a usar ('simulado' para corridas sin red ni llave)")
    parser.add_argument("--repeats", type=int, choices=(1, 2), default=1)
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.interval < 0:
        parser.error("--interval no puede ser negativo")
    report = asyncio.run(compare(args))
    imprimir_tabla_metricas(report)


if __name__ == "__main__":
    main()

