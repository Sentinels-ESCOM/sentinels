"""Benchmark y métricas de evaluación de la capa de IA (SP4-A10 / RNF-17).

Ejecuta el conjunto de evaluación sobre el corpus y produce la tabla de métricas exigida por RNF-17:
formato válido, citas correctas, uso de contexto, tokens reales y tiempo de respuesta, con modelo
y versión, midiendo las respuestas antes de descartar nada.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import platform
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError

from .contracts import (
    ContextItem,
    ExplanationRequest,
    ExplanationResponse,
    ResponseValidationError,
    verificar_citas_en_texto,
)
from .gemini import GeminiProvider
from .provider import ProviderUnavailableError
from .simulated import SimulatedProvider

# Corpus v0 (Sprint 1)
CASES_CORPUS_V0 = (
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


def corpus_requests(
    dataset: str = "flores-v1", context_name: str | None = None
) -> list[ExplanationRequest]:
    repo_root = Path(__file__).resolve().parents[3]
    corpus_root = repo_root / "docs/insumos/sprint-01/corpus-v0"

    context_items: tuple[ContextItem, ...] = ()
    if context_name:
        context_file = (
            repo_root / f"docs/insumos/sprint-03/flores-evaluacion-ia-v1/{context_name}-esperado.json"
        )
        if context_file.exists():
            c_data = json.loads(context_file.read_text(encoding="utf-8"))
            context_items = tuple(
                ContextItem(
                    identifier=item["id"],
                    phrase=item.get("frase_origen", item.get("texto", "")),
                )
                for item in c_data.get("elementos", [])
            )

    requests: list[ExplanationRequest] = []
    if dataset in ("flores-v1", "mary"):
        for hid, filename, line, rule, severity, start, end in MARY_CASES:
            lines = (corpus_root / filename).read_text(encoding="utf-8").splitlines()
            requests.append(
                ExplanationRequest(
                    finding_id=hid,
                    file_path=filename,
                    line=line,
                    rule=rule,
                    severity=severity,
                    code_fragment="\n".join(lines[start - 1 : end]),
                    context_items=context_items,
                )
            )
    else:
        for index, (filename, line, rule, severity, start, end) in enumerate(CASES_CORPUS_V0, 1):
            lines = (corpus_root / filename).read_text(encoding="utf-8").splitlines()
            requests.append(
                ExplanationRequest(
                    finding_id=f"CORPUS-{index:02d}-L{line}",
                    file_path=filename,
                    line=line,
                    rule=rule,
                    severity=severity,
                    code_fragment="\n".join(lines[start - 1 : end]),
                    context_items=context_items,
                )
            )
    return requests


def imprimir_tabla_metricas(report: dict[str, Any]) -> None:
    """Imprime la tabla de métricas en formato Markdown exigida por SP4-A10 (RNF-17)."""
    rows = report.get("resultados", [])
    if not rows:
        print("\nNo hay resultados para mostrar.")
        return

    print("\n### Tabla de Métricas de Evaluación de IA (RNF-17)\n")
    print(
        "| Rep | Proveedor | Modelo | Versión | Hallazgo | Archivo:Línea | Regla | "
        "Formato Válido | Citas Correctas | Contexto Usado | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |"
    )
    print(
        "|:---:|:---|:---|:---|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|"
    )

    total_valid = 0
    total_citas_ok = 0
    for r in rows:
        rep = r.get("repeticion", 1)
        prov = r.get("proveedor", "")
        mod = r.get("modelo", "")
        ver = r.get("version", "v1")
        hid = r.get("hallazgo_id", "")
        arch = r.get("archivo", "")
        lin = r.get("linea", "")
        reg = r.get("regla", "")
        fmt = "Sí" if r.get("formato_valido") else "No"
        citas = "Sí" if r.get("citas_correctas") else "No"
        ctx = ", ".join(r.get("contexto_usado", [])) or "—"
        tokens_info = r.get("uso_tokens")
        if isinstance(tokens_info, dict) and "promptTokenCount" in tokens_info:
            t_prompt = str(tokens_info.get("promptTokenCount", "—"))
            t_out = str(tokens_info.get("candidatesTokenCount", "—"))
        else:
            t_prompt = "—"
            t_out = "—"
        ms = r.get("tiempo_ms", 0)
        st = r.get("estado", "")

        if r.get("formato_valido"):
            total_valid += 1
        if r.get("citas_correctas"):
            total_citas_ok += 1

        print(
            f"| {rep} | {prov} | {mod} | {ver} | {hid} | `{arch}:{lin}` | {reg} | "
            f"{fmt} | {citas} | {ctx} | {t_prompt} | {t_out} | {ms} | `{st}` |"
        )

    total_n = len(rows)
    pct_fmt = (total_valid / total_n) * 100 if total_n else 0.0
    pct_cit = (total_citas_ok / total_n) * 100 if total_n else 0.0
    print(
        f"\n**Resumen:** {total_valid}/{total_n} con formato válido ({pct_fmt:.1f}%), "
        f"{total_citas_ok}/{total_n} con citas correctas ({pct_cit:.1f}%).\n"
    )


async def compare(args: argparse.Namespace) -> dict[str, Any]:
    api_key = os.environ.get("LLM_API_KEY", "")
    use_simulated = args.provider == "simulado" or not api_key.strip()

    if args.provider == "gemini" and not api_key.strip():
        raise SystemExit(
            "Error: Se solicitó --provider gemini pero la variable LLM_API_KEY no está configurada.\n"
            "Configura LLM_API_KEY en tu entorno o usa --provider simulado."
        )

    results: list[dict[str, Any]] = []
    report: dict[str, Any] = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "python": platform.python_version(),
        "temperatura": 0,
        "tokens_salida_por_consulta": 1024,
        "tokens_salida_por_analisis": 51200,
        "repeticiones": args.repeats,
        "pausa_entre_consultas_s": args.interval,
        "timeout_transporte_s": 30,
        "timeout_servicio_s": 35,
        "reintentos_automaticos": 0,
        "dataset": args.dataset,
        "contexto": args.context,
        "proveedor": "simulado" if use_simulated else "gemini",
        "alcance": "Formato, identidad, citas, contexto, tokens y latencia medidos antes de descartar (RNF-17).",
        "resultados": results,
    }

    requests_list = corpus_requests(dataset=args.dataset, context_name=args.context)

    for repetition in range(1, args.repeats + 1):
        for model in args.models:
            if use_simulated:
                provider = SimulatedProvider()
                prov_name = "simulado"
                mod_name = provider.model
                mod_version = "1.0.0"
            else:
                provider = GeminiProvider(api_key, model=model)
                prov_name = "gemini"
                mod_name = model
                mod_version = getattr(provider, "last_model_version", None) or "v1"

            for request in requests_list:
                if results and not use_simulated and args.interval > 0:
                    await asyncio.sleep(args.interval)

                start = time.perf_counter()
                raw_payload: Any = None
                telemetry: dict[str, Any] = {}
                falla_red: str | None = None

                try:
                    raw_payload = await provider.generate_explanation(request, max_output_tokens=1024)
                except ProviderUnavailableError as error:
                    falla_red = str(error)
                except (TimeoutError, URLError, HTTPError, OSError, ValueError) as error:
                    falla_red = f"{type(error).__name__}: {error}"

                elapsed_ms = max(0, round((time.perf_counter() - start) * 1000))

                # Extraer métricas de tokens reales comunicados por el proveedor (A10.3)
                tokens_reales = getattr(provider, "last_usage", None)
                if tokens_reales is not None:
                    telemetry["uso_tokens"] = tokens_reales
                elif use_simulated:
                    telemetry["uso_tokens"] = None
                else:
                    telemetry["uso_tokens"] = None

                if hasattr(provider, "last_model_version") and provider.last_model_version:
                    mod_version = provider.last_model_version

                # A10.2: Medir ANTES de descartar nada (RNF-17)
                formato_valido = False
                citas_correctas = False
                contexto_usado: list[str] = []
                motivo_descarte: str | None = None

                if falla_red:
                    estado = "sin_respuesta"
                    motivo_descarte = falla_red
                elif isinstance(raw_payload, dict):
                    # 1. Validar esquema e identidad
                    try:
                        exp_obj = ExplanationResponse.from_mapping(raw_payload)
                        exp_obj.validate_against(request)
                        formato_valido = True
                        contexto_usado = list(exp_obj.context_used)

                        # 2. Validar citas en texto
                        try:
                            verificar_citas_en_texto(
                                exp_obj.explanation,
                                request.file_path,
                                request.line,
                                request.rule,
                            )
                            citas_correctas = True
                            estado = "válida"
                        except ResponseValidationError as e_cit:
                            citas_correctas = False
                            estado = "citas_incompletas"
                            motivo_descarte = str(e_cit)
                    except ResponseValidationError as e_val:
                        formato_valido = False
                        estado = "descartada"
                        motivo_descarte = str(e_val)
                else:
                    estado = "descartada"
                    motivo_descarte = "El proveedor no devolvió un objeto JSON"

                row = {
                    "repeticion": repetition,
                    "proveedor": prov_name,
                    "modelo": mod_name,
                    "version": mod_version,
                    "hallazgo_id": request.finding_id,
                    "archivo": request.file_path,
                    "linea": request.line,
                    "regla": request.rule,
                    "fragmento_sha256": hashlib.sha256(request.code_fragment.encode()).hexdigest(),
                    "formato_valido": formato_valido,
                    "citas_correctas": citas_correctas,
                    "contexto_usado": contexto_usado,
                    "tiempo_ms": elapsed_ms,
                    "estado": estado,
                    "motivo_descarte": motivo_descarte,
                    **telemetry,
                    "respuesta_cruda": raw_payload,
                }
                results.append(row)

                print(
                    json.dumps(
                        {
                            "repeticion": repetition,
                            "proveedor": prov_name,
                            "modelo": mod_name,
                            "version": mod_version,
                            "hallazgo_id": request.finding_id,
                            "tiempo_ms": elapsed_ms,
                            "estado": estado,
                            "formato_valido": formato_valido,
                            "citas_correctas": citas_correctas,
                        },
                        ensure_ascii=False,
                    ),
                    flush=True,
                )

                if args.output:
                    args.output.parent.mkdir(parents=True, exist_ok=True)
                    args.output.write_text(
                        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8",
                    )

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", default=["gemini-3.5-flash-lite"])
    parser.add_argument(
        "--dataset",
        choices=("corpus-v0", "flores-v1", "mary"),
        default="flores-v1",
        help="Conjunto de evaluación a usar (flores-v1 / corpus-v0)",
    )
    parser.add_argument(
        "--context",
        choices=("01", "02", "03"),
        default=None,
        help="Contexto de flores-evaluacion-ia-v1 a asociar (opcional: 01, 02 o 03)",
    )
    parser.add_argument(
        "--provider",
        choices=("gemini", "simulado"),
        default="gemini",
        help="Proveedor a usar ('simulado' para corridas sin red ni llave)",
    )
    parser.add_argument("--repeats", type=int, choices=(1, 2), default=1)
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--output", type=Path, default=None)

    args = parser.parse_args()
    if args.interval < 0:
        parser.error("--interval no puede ser negativo")

    report = asyncio.run(compare(args))
    imprimir_tabla_metricas(report)


if __name__ == "__main__":
    main()
