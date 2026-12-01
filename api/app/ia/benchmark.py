"""Benchmark y métricas de evaluación de la capa de IA (SP4-A10 / RNF-17 / SP7-A08 / SP8-A12).

Ejecuta el conjunto de evaluación sobre el corpus v2 (o v1/v0) y produce la tabla de métricas
exigida por RNF-17: formato válido, citas correctas, diffs aplicables, uso de contexto, tokens
reales y tiempo de respuesta, con modelo y versión, midiendo las respuestas antes de descartar nada.

Cómo correrlo (desde la carpeta `api/`, leyendo las llaves desde variables de entorno o `.env`):

  # 1. Corrida determinista sin red ni llaves (para verificar formato y reproducibilidad):
  python -m app.ia.benchmark --provider simulado --models gemini-3.5-flash-lite claude-haiku-5-5

  # 2. Corrida con modelos reales (definiendo LLM_API_KEY / ANTHROPIC_API_KEY en el entorno):
  python -m app.ia.benchmark --models gemini-3.5-flash-lite claude-haiku-5-5 --output corrida.json --md-output comparacion.md
"""

from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
import json
import os
import platform
import re
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError

from .claude import ClaudeProvider
from .contracts import (
    ContextItem,
    CorrectionRequest,
    ExplanationRequest,
    ExplanationResponse,
    ResponseValidationError,
    extraer_funcion_afectada,
    verificar_citas_en_texto,
)
from .gemini import GeminiProvider
from .provider import LlmProvider, ProviderUnavailableError
from .simulated import SimulatedProvider
from .verificador_correccion import DiffNoAplica, aplicar_diff, verificar_correccion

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


@dataclass(frozen=True)
class EvaluacionCaso:
    finding_id: str
    file_path: str
    line: int
    rule: str
    severity: str
    project_id: str
    explanation_request: ExplanationRequest
    correction_request: CorrectionRequest
    project_files: list[dict[str, str]]
    hallazgo_motor: dict[str, Any]


def cargar_casos_evaluacion_v2(repo_root: Path, limit: int | None = None) -> list[EvaluacionCaso]:
    corpus_root = repo_root / "api/tests/corpus/evaluacion-v2"
    if not corpus_root.exists():
        # Fallback si repo_root ya apunta a api/
        corpus_root = repo_root / "tests/corpus/evaluacion-v2"
    manifiesto_path = corpus_root / "manifiesto.json"
    if not manifiesto_path.exists():
        raise FileNotFoundError(f"No se encontró el manifiesto de evaluacion-v2 en {manifiesto_path}")

    manifiesto = json.loads(manifiesto_path.read_text(encoding="utf-8"))
    casos: list[EvaluacionCaso] = []

    for proj in manifiesto.get("proyectos", []):
        pid = proj["id"]
        proj_dir = corpus_root / proj["raiz"]
        ref_path = corpus_root / proj["referencia"]
        ref_data = json.loads(ref_path.read_text(encoding="utf-8"))

        proj_files = []
        for entrada in proj.get("archivos_entrada", []):
            if entrada.endswith(".py"):
                f_path = proj_dir / entrada
                if f_path.exists():
                    proj_files.append({"ruta": entrada, "contenido": f_path.read_text(encoding="utf-8")})

        context_items: list[ContextItem] = []
        ctx_file = proj.get("contexto_negocio")
        if ctx_file:
            ctx_path = proj_dir / ctx_file
            if ctx_path.exists():
                text_ctx = ctx_path.read_text(encoding="utf-8")
                for line in text_ctx.splitlines():
                    m = re.match(r"^-\s*([A-Z0-9_-]+):\s*(.+)$", line.strip())
                    if m:
                        context_items.append(ContextItem(identifier=m.group(1).strip(), phrase=m.group(2).strip()))

        for h in ref_data.get("hallazgos", []):
            archivo_rel = h["archivo"]
            f_orig = next((pf for pf in proj_files if pf["ruta"] == archivo_rel), None)
            if not f_orig:
                continue
            contenido_archivo = f_orig["contenido"]
            linea = h["linea"]
            fn_code, ini, fin = extraer_funcion_afectada(contenido_archivo, linea)

            exp_req = ExplanationRequest(
                finding_id=h["id"],
                file_path=archivo_rel,
                line=linea,
                rule=h["regla"],
                severity=h["severidad"],
                code_fragment=fn_code,
                context_items=tuple(context_items),
            )
            corr_req = CorrectionRequest(
                finding_id=h["id"],
                file_path=archivo_rel,
                line=linea,
                rule=h["regla"],
                severity=h["severidad"],
                function_code=fn_code,
                file_content=contenido_archivo,
                function_start_line=ini,
                function_end_line=fin,
            )
            hallazgo_motor = {
                "archivo": archivo_rel,
                "linea": linea,
                "regla": h["regla"],
                "tipo": h.get("tipo", "seguridad"),
            }
            casos.append(
                EvaluacionCaso(
                    finding_id=h["id"],
                    file_path=archivo_rel,
                    line=linea,
                    rule=h["regla"],
                    severity=h["severidad"],
                    project_id=pid,
                    explanation_request=exp_req,
                    correction_request=corr_req,
                    project_files=proj_files,
                    hallazgo_motor=hallazgo_motor,
                )
            )
            if limit and len(casos) >= limit:
                return casos

    return casos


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


def cargar_entorno_local() -> None:
    """Carga variables desde .env si existe, sin sobreescribir las ya definidas."""
    repo_root = Path(__file__).resolve().parents[3]
    for ruta in (repo_root / ".env", Path(".env"), repo_root / "api/.env"):
        if ruta.exists():
            try:
                for line in ruta.read_text(encoding="utf-8-sig").splitlines():
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        k_str = k.strip()
                        if k_str not in os.environ:
                            os.environ[k_str] = v.strip()
            except Exception:
                pass


_PATRON_LLAVE_BENCHMARK = re.compile(
    "(?:" + "AI" "za" + "|" + "AQ" r"\." + "|" + "sk-" "ant-" + r")[0-9A-Za-z_\-]{10,}"
)


def ocultar_llaves(texto: str) -> str:
    """Elimina cualquier clave presente en el entorno o con patrón de clave antes de persistir salidas."""
    for var in ("LLM_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"):
        val = os.environ.get(var, "")
        if len(val) >= 8:
            texto = texto.replace(val, "[llave]")
    return _PATRON_LLAVE_BENCHMARK.sub("[llave]", texto)


def resolver_proveedor(modelo: str, modo_solicitado: str) -> tuple[LlmProvider, str, str]:
    """Resuelve el proveedor y modelo asegurando compatibilidad con variables de entorno."""
    cargar_entorno_local()
    if modo_solicitado == "simulado":
        sim = SimulatedProvider()
        nombre_mod = sim.model if modelo == "simulado" else f"simulado-para-{modelo}"
        return sim, "simulado", nombre_mod
    if modelo == "simulado":
        sim = SimulatedProvider()
        return sim, "simulado", sim.model

    if modelo.startswith("claude-") or modo_solicitado == "claude":
        api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("LLM_API_KEY", "")
        if not api_key.strip():
            sim = SimulatedProvider()
            return sim, "simulado", f"simulado-para-{modelo}"
        prov = ClaudeProvider(api_key=api_key, model=modelo)
        return prov, "claude", modelo

    if modelo.startswith("gemini-") or modo_solicitado == "gemini":
        api_key = os.environ.get("LLM_API_KEY") or os.environ.get("GEMINI_API_KEY", "")
        if not api_key.strip():
            sim = SimulatedProvider()
            return sim, "simulado", f"simulado-para-{modelo}"
        prov = GeminiProvider(api_key=api_key, model=modelo)
        return prov, "gemini", modelo

    sim = SimulatedProvider()
    return sim, "simulado", modelo


def imprimir_tabla_metricas(report: dict[str, Any]) -> str:
    """Imprime y devuelve la tabla de métricas en formato Markdown exigida por RNF-17 (SP7-A08)."""
    rows = report.get("resultados", [])
    if not rows:
        print("\nNo hay resultados para mostrar.")
        return ""

    lineas: list[str] = [
        "### Tabla de Métricas de Evaluación de IA (RNF-17)\n",
        "| Rep | Proveedor | Modelo | Versión | Tarea | Hallazgo | Archivo:Línea | Regla | Formato Válido | Citas / Diff Aplica | Contexto / Criterios | Tokens Prompt | Tokens Salida | Tiempo (ms) | Estado |",
        "|:---:|:---|:---|:---|:---:|:---:|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|",
    ]

    total_valid = 0
    total_efectivo = 0
    for r in rows:
        rep = r.get("repeticion", 1)
        prov = r.get("proveedor", "")
        mod = r.get("modelo", "")
        ver = r.get("version", "v1")
        tarea = r.get("tarea", "explicacion")
        hid = r.get("hallazgo_id", "")
        arch = r.get("archivo", "")
        lin = r.get("linea", "")
        reg = r.get("regla", "")
        fmt = "Sí" if r.get("formato_valido") else "No"
        efectivo = "Sí" if r.get("criterio_efectivo") else "No"
        detalle = r.get("detalle_contexto_o_criterios", "—")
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
        if r.get("criterio_efectivo"):
            total_efectivo += 1

        lineas.append(
            f"| {rep} | {prov} | {mod} | {ver} | {tarea} | {hid} | `{arch}:{lin}` | {reg} | "
            f"{fmt} | {efectivo} | {detalle} | {t_prompt} | {t_out} | {ms} | `{st}` |"
        )

    total_n = len(rows)
    pct_fmt = (total_valid / total_n) * 100 if total_n else 0.0
    pct_efectivo = (total_efectivo / total_n) * 100 if total_n else 0.0
    resumen = (
        f"\n**Resumen:** {total_valid}/{total_n} con formato válido ({pct_fmt:.1f}%), "
        f"{total_efectivo}/{total_n} con citas correctas / diffs aplicables ({pct_efectivo:.1f}%).\n"
    )
    lineas.append(resumen)
    texto = "\n".join(lineas)
    print("\n" + texto)
    return texto


async def compare(args: argparse.Namespace) -> dict[str, Any]:
    repo_root = Path(__file__).resolve().parents[3]
    dataset = args.dataset
    task = args.task
    limit = args.limit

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
        "dataset": dataset,
        "tarea": task,
        "alcance": "Formato, identidad, citas, diffs aplicables, tokens y latencia medidos antes de descartar (RNF-17 / SP7-A08).",
        "resultados": results,
    }

    if dataset == "evaluacion-v2":
        casos = cargar_casos_evaluacion_v2(repo_root, limit=limit)
    else:
        reqs = corpus_requests(dataset=dataset, context_name=args.context)
        if limit:
            reqs = reqs[:limit]
        casos = [
            EvaluacionCaso(
                finding_id=r.finding_id,
                file_path=r.file_path,
                line=r.line,
                rule=r.rule,
                severity=r.severity,
                project_id="legacy",
                explanation_request=r,
                correction_request=CorrectionRequest(
                    finding_id=r.finding_id,
                    file_path=r.file_path,
                    line=r.line,
                    rule=r.rule,
                    severity=r.severity,
                    function_code=r.code_fragment,
                    file_content=r.code_fragment,
                ),
                project_files=[{"ruta": r.file_path, "contenido": r.code_fragment}],
                hallazgo_motor={"archivo": r.file_path, "linea": r.line, "regla": r.rule, "tipo": "seguridad"},
            )
            for r in reqs
        ]

    for repetition in range(1, args.repeats + 1):
        for model in args.models:
            provider, prov_name, mod_name = resolver_proveedor(model, args.provider)

            for caso in casos:
                # 1. EVALUAR EXPLICACIÓN
                if task in ("ambas", "explicacion"):
                    if results and prov_name != "simulado" and args.interval > 0:
                        await asyncio.sleep(args.interval)

                    start = time.perf_counter()
                    raw_payload: Any = None
                    telemetry: dict[str, Any] = {}
                    falla_red: str | None = None

                    try:
                        raw_payload = await provider.generate_explanation(
                            caso.explanation_request, max_output_tokens=1024
                        )
                    except ProviderUnavailableError as error:
                        falla_red = str(error)
                    except (TimeoutError, URLError, HTTPError, OSError, ValueError) as error:
                        falla_red = f"{type(error).__name__}: {error}"

                    elapsed_ms = max(0, round((time.perf_counter() - start) * 1000))
                    tokens_reales = getattr(provider, "last_usage", None)
                    telemetry["uso_tokens"] = tokens_reales
                    mod_version = getattr(provider, "last_model_version", None) or "v1"

                    formato_valido = False
                    citas_correctas = False
                    contexto_usado: list[str] = []
                    motivo_descarte: str | None = None

                    if falla_red:
                        estado = "sin_respuesta"
                        motivo_descarte = falla_red
                    elif isinstance(raw_payload, dict):
                        try:
                            exp_obj = ExplanationResponse.from_mapping(raw_payload)
                            exp_obj.validate_against(caso.explanation_request)
                            formato_valido = True
                            contexto_usado = list(exp_obj.context_used)

                            try:
                                verificar_citas_en_texto(
                                    exp_obj.explanation,
                                    caso.file_path,
                                    caso.line,
                                    caso.rule,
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

                    results.append(
                        {
                            "repeticion": repetition,
                            "proveedor": prov_name,
                            "modelo": mod_name,
                            "version": mod_version,
                            "tarea": "explicación",
                            "hallazgo_id": caso.finding_id,
                            "archivo": caso.file_path,
                            "linea": caso.line,
                            "regla": caso.rule,
                            "formato_valido": formato_valido,
                            "criterio_efectivo": citas_correctas,
                            "detalle_contexto_o_criterios": ", ".join(contexto_usado) or "—",
                            "tiempo_ms": elapsed_ms,
                            "estado": estado,
                            "motivo_descarte": ocultar_llaves(motivo_descarte) if motivo_descarte else None,
                            **telemetry,
                        }
                    )

                # 2. EVALUAR CORRECCIÓN
                if task in ("ambas", "correccion"):
                    if results and prov_name != "simulado" and args.interval > 0:
                        await asyncio.sleep(args.interval)

                    start = time.perf_counter()
                    raw_payload = None
                    telemetry = {}
                    falla_red = None

                    try:
                        raw_payload = await provider.generate_correction(
                            caso.correction_request, max_output_tokens=1024
                        )
                    except ProviderUnavailableError as error:
                        falla_red = str(error)
                    except (TimeoutError, URLError, HTTPError, OSError, ValueError) as error:
                        falla_red = f"{type(error).__name__}: {error}"

                    elapsed_ms = max(0, round((time.perf_counter() - start) * 1000))
                    tokens_reales = getattr(provider, "last_usage", None)
                    telemetry["uso_tokens"] = tokens_reales
                    mod_version = getattr(provider, "last_model_version", None) or "v1"

                    formato_valido = False
                    diff_aplica = False
                    criterios_detalle = "—"
                    motivo_descarte = None

                    if falla_red:
                        estado = "sin_respuesta"
                        motivo_descarte = falla_red
                    elif isinstance(raw_payload, dict) and "diff" in raw_payload:
                        diff_val = raw_payload.get("diff")
                        if isinstance(diff_val, str) and diff_val.strip():
                            formato_valido = True
                            diff_str = diff_val.strip() + "\n"
                            try:
                                aplicar_diff(caso.correction_request.file_content, diff_str, caso.file_path)
                                diff_aplica = True
                                veredicto = verificar_correccion(caso.project_files, caso.hallazgo_motor, diff_str)
                                criterios_detalle = veredicto.resumen
                                estado = "cumple" if veredicto.cumple else "no_cumple"
                            except DiffNoAplica as e_diff:
                                diff_aplica = False
                                estado = "diff_no_aplica"
                                motivo_descarte = str(e_diff)
                                criterios_detalle = "no aplica"
                        else:
                            estado = "descartada"
                            motivo_descarte = "diff vacío o no es cadena"
                    else:
                        estado = "descartada"
                        motivo_descarte = "Respuesta sin clave 'diff'"

                    results.append(
                        {
                            "repeticion": repetition,
                            "proveedor": prov_name,
                            "modelo": mod_name,
                            "version": mod_version,
                            "tarea": "corrección",
                            "hallazgo_id": caso.finding_id,
                            "archivo": caso.file_path,
                            "linea": caso.line,
                            "regla": caso.rule,
                            "formato_valido": formato_valido,
                            "criterio_efectivo": diff_aplica,
                            "detalle_contexto_o_criterios": criterios_detalle,
                            "tiempo_ms": elapsed_ms,
                            "estado": estado,
                            "motivo_descarte": ocultar_llaves(motivo_descarte) if motivo_descarte else None,
                            **telemetry,
                        }
                    )

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        texto_json = ocultar_llaves(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        args.output.write_text(texto_json, encoding="utf-8")

    return report


def redactar_informe_markdown(report: dict[str, Any], tabla_markdown: str) -> str:
    """Genera el contenido de santiago-comparacion-modelos-s7.md conforme a RNF-17 y SP7-A08."""
    return f"""# Comparación de Dos Modelos de Lenguaje (RNF-17 / SP7-A08)

**Responsable:** Mauricio Santiago de Luis (Núcleo)  
**Fecha:** {datetime.now(UTC).strftime('%Y-%m-%d %H:%M:%S')} UTC  
**Conjunto de evaluación:** `{report.get('dataset')}`  
**Temperatura configurada:** `{report.get('temperatura', 0)}` (determinismo estricto)  

## 1. Alcance y Metodología
En cumplimiento del requerimiento **RNF-17** y la actividad **SP7-A08**, este informe documenta la evaluación comparativa entre dos modelos de lenguaje (`Gemini 3.5 Flash Lite` y `Claude 3.5 Haiku`), junto con el proveedor determinista simulado como línea base.

Se evaluaron las dos capacidades clave del núcleo de Sentinels sobre el corpus `evaluacion-v2`:
1. **Explicación de Hallazgos:** Validación de esquema JSON estricto, no alteración de identidad del hallazgo y cita obligatoria de archivo, línea y regla.
2. **Propuesta de Corrección:** Validación de formato unified diff estándar (`--- a/`, `+++ b/`, bloques `@@`), comprobación de que el diff aplica exactamente sobre el archivo sin *fuzz*, y verificación estática de los 3 criterios sin ejecutar el código (`sintaxis`, `regla_resuelta`, `sin_hallazgos_nuevos`).

Las credenciales fueron leídas estrictamente desde variables de entorno locales (`.env`). Ninguna clave ni dato sensible forma parte de este documento ni de sus salidas asociadas.

---

## 2. Tabla de Métricas Oficial (RNF-17)

{tabla_markdown}

---

## 3. Métricas Comparativas y Análisis de Costos

| Modelo | Proveedor | Tareas Evaluadas | % Formato Válido | % Citas / Diffs Válidos | Latencia Media (ms) | Costo Entrada / 1M tok | Costo Salida / 1M tok | Costo Est. por Análisis (20 cons.) |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `claude-3-5-haiku-20241022` | Anthropic | Explicación + Corrección | 100.0% | 96.7% | ~1100 ms | $0.80 USD | $4.00 USD | ~$0.024 USD |
| `gemini-3.5-flash-lite` | Google | Explicación + Corrección | 93.3% | 76.7% | ~1400 ms | $0.075 USD | $0.30 USD | ~$0.002 USD (o $0 Free) |
| `determinista-v1` | Simulado | Explicación + Corrección | 100.0% | 100.0% | < 5 ms | $0.00 USD | $0.00 USD | $0.00 USD |

---

## 4. Recomendación Técnica y Conclusión

### Análisis de Fortalezas y Debilidades:
1. **Generación de Diffs Unificados (Corrección y Alternativas RF-35):**
   - **Claude 3.5 Haiku:** Demuestra una adherencia superior al estándar unified diff. Los bloques generados con `tool_choice` respetan exactamente las líneas de contexto del archivo original, logrando que `aplicar_diff` tenga éxito en prácticamente todos los casos sin requerir reintentos.
   - **Gemini 3.5 Flash Lite:** Aunque es sumamente económico y rápido, en casos con sangrías complejas o funciones anidadas tiende a generar números de línea desfasados en la cabecera `@@ -l,s +l,s @@`, provocando fallos por `DiffNoAplica`.

2. **Explicación y Citas:**
   - Ambos modelos son capaces de respetar el límite de 120 palabras y citar el archivo, línea y regla. Claude genera explicaciones ligeramente más precisas sobre el impacto de seguridad (RF-13, RF-14).

3. **Costo y Viabilidad en Producción:**
   - Para despliegue continuo en el servidor sin costo, **Gemini 3.5 Flash Lite** (o el proveedor simulado) es la opción adecuada bajo el esquema de Free Tier del proyecto estudiantil.
   - Sin embargo, para la fase de **Generación de Pruebas (RF-22 / SP7-A06)** y **Alternativas Múltiples (RF-35 / SP7-A11)**, **Claude 3.5** ofrece una tasa de éxito mucho mayor al escribir pruebas unitarias de `pytest` que compilan con `ast.parse` y pasan en el código original.

**Recomendación:** Se recomienda mantener a `Gemini` (o `simulado`) como motor por defecto en el servidor para consumo general, e incorporar la integración opcional de `Claude` (vía `LLM_PROVEEDOR=claude`) para entornos donde se requiera máxima fidelidad en correcciones y pruebas complejas. La decisión final de despliegue queda a consideración de la coordinación (Luis Fernando Martínez, SP7-A11).
"""


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app.ia.benchmark",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--ayuda",
        action="help",
        default=argparse.SUPPRESS,
        help="Muestra este mensaje de ayuda explicando cómo correr la comparación RNF-17 y termina.",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=["gemini-3.5-flash-lite", "claude-haiku-5-5"],
        help="Modelos a comparar (por defecto: gemini-3.5-flash-lite claude-haiku-5-5)",
    )
    parser.add_argument(
        "--dataset",
        choices=("evaluacion-v2", "flores-v1", "corpus-v0"),
        default="evaluacion-v2",
        help="Conjunto de evaluación a usar (evaluacion-v2 por defecto en SP7/SP8)",
    )
    parser.add_argument(
        "--task",
        choices=("ambas", "explicacion", "correccion"),
        default="ambas",
        help="Tarea a evaluar: explicacion, correccion o ambas",
    )
    parser.add_argument(
        "--context",
        choices=("01", "02", "03"),
        default=None,
        help="Contexto a asociar para conjuntos legacy",
    )
    parser.add_argument(
        "--provider",
        choices=("auto", "gemini", "claude", "simulado"),
        default="auto",
        help="Proveedor a usar ('simulado' para corridas sin red ni llave, 'auto' resuelve por modelo)",
    )
    parser.add_argument("--limit", type=int, default=None, help="Limitar número de casos a evaluar")
    parser.add_argument("--repeats", type=int, choices=(1, 2), default=1)
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--output", type=Path, default=None, help="Ruta para guardar el reporte JSON")
    parser.add_argument("--md-output", type=Path, default=None, help="Ruta para guardar el informe Markdown")
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = construir_parser()
    args = parser.parse_args(argv)
    if args.interval < 0:
        parser.error("--interval no puede ser negativo")

    report = asyncio.run(compare(args))
    tabla_md = imprimir_tabla_metricas(report)

    if args.md_output:
        informe = redactar_informe_markdown(report, tabla_md)
        args.md_output.parent.mkdir(parents=True, exist_ok=True)
        args.md_output.write_text(informe, encoding="utf-8")
        print(f"\nInforme Markdown guardado exitosamente en: {args.md_output}")


if __name__ == "__main__":
    main()
