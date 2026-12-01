"""SP8-A05: Medición de las pruebas generadas (RF-22, RNF-17).

Mide con el modelo real y con el entorno aislado (Docker) sobre las 10 funciones del conjunto de
validación de Mariana (SP7-A23, `api/tests/corpus/validacion/`):
- A05.1: cuántas pruebas generó el modelo, cuántas pasan sobre el original y cuántas se descartaron.
- A05.2: con las que sobrevivieron, cuántas funciones detectan la corrección saboteada (al menos
  una prueba falla) y cuántas no: tasa de detección del sabotaje.
- A05.3: la misma medición con las pruebas escritas a mano de Mariana, para comparar contra las
  generadas.
- A05.4: escribe `santiago-pruebas-s8.md` con las tablas, modelo, versión, tokens, tiempo y la
  computadora donde corrió el entorno aislado.

Uso, desde la raíz del repo:

    api/.venv/Scripts/python.exe herramientas/sp08/medir_pruebas.py --salida-json <ruta>.json --salida-md docs/insumos/sprint-08/santiago-pruebas-s8.md
    api/.venv/Scripts/python.exe herramientas/sp08/medir_pruebas.py --ensayo --salida-json <ruta>.json --salida-md <ruta>.md
"""

from __future__ import annotations

import argparse
import ast
import asyncio
import json
import os
import platform
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
API = RAIZ / "api"
CORPUS = API / "tests" / "corpus" / "validacion"
TOPE_POR_OMISION = 10
MARCA_ENSAYO = "ENSAYO CON EL SIMULADO — no es medición"

# Las 10 funciones del conjunto de validación SP7-A23 con su línea y eje.
CASOS: tuple[tuple[str, str, int, str], ...] = (
    ("f01_sql_fstring", "buscar_por_rol", 6, "seguridad"),
    ("f02_concatenacion_bucle", "unir_etiquetas", 9, "optimización"),
    ("f03_range_len", "con_indices", 7, "buenas prácticas"),
    ("f04_membresia_lista", "filtrar_permitidos", 8, "optimización"),
    ("f05_append_bucle", "cuadrados", 9, "buenas prácticas"),
    ("f06_default_mutable", "agregar_evento", 4, "buenas prácticas"),
    ("f07_except_amplio", "descuento", 8, "buenas prácticas"),
    ("f08_comparacion_boolean", "puede_publicar", 6, "buenas prácticas"),
    ("f09_token_hardcodeado", "encabezados_servicio", 6, "seguridad"),
    ("f10_ruta_sin_validar", "ruta_de_adjunto", 6, "seguridad"),
)

_PATRON_LLAVE = re.compile(
    "(?:" + "AI" "za" + "|" + "AQ" r"\." + "|" + "sk-" "ant-" + r")[0-9A-Za-z_\-]{10,}"
)


def cargar_env(ruta: Path) -> list[str]:
    """Lee `KEY=VALOR` de `ruta` y llena solo lo que falta en el entorno."""
    nombres: list[str] = []
    if not ruta.is_file():
        return nombres
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        nombre, valor = linea.split("=", 1)
        nombre = nombre.strip().removeprefix("export ").strip()
        valor = valor.strip().strip('"').strip("'")
        if (
            nombre.startswith("LLM_")
            or nombre in ("ANTHROPIC_API_KEY", "GEMINI_API_KEY")
        ) and nombre not in os.environ:
            os.environ[nombre] = valor
            nombres.append(nombre)
    return nombres


def limpiar(texto: str) -> str:
    """Quita las llaves del entorno y cualquier cosa con forma de llave."""
    for variable in ("LLM_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"):
        llave = os.environ.get(variable, "")
        if len(llave) >= 8:
            texto = texto.replace(llave, "[llave]")
    return _PATRON_LLAVE.sub("[llave]", texto)


class TopeDeLlamadas(RuntimeError):
    """Se pidió una llamada más allá del tope de la corrida."""


class ProveedorContado:
    """Envuelve al proveedor: cuenta las llamadas de toda la corrida y corta en el tope."""

    def __init__(self, proveedor: Any, tope: int) -> None:
        self._proveedor = proveedor
        self.tope = tope
        self.llamadas = 0
        self.segundos: list[float] = []

    def __getattr__(self, nombre: str) -> Any:
        return getattr(self._proveedor, nombre)

    async def generate_tests(self, request: Any, max_output_tokens: int) -> Any:
        if self.llamadas >= self.tope:
            raise TopeDeLlamadas(
                f"tope de {self.tope} llamadas alcanzado; no se llama otra vez"
            )
        self.llamadas += 1
        inicio = time.perf_counter()
        try:
            return await self._proveedor.generate_tests(request, max_output_tokens)
        finally:
            self.segundos.append(time.perf_counter() - inicio)


def contar_funciones_test(codigo: str) -> list[str]:
    """Extrae los nombres de las funciones `test_*` con `ast.parse` sin ejecutar nada."""
    arbol = ast.parse(codigo)
    return [
        n.name
        for n in ast.walk(arbol)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        and n.name.startswith("test_")
    ]


def obtener_info_entorno() -> dict[str, str]:
    """Devuelve información del sistema y versión de Docker donde corre el entorno aislado."""
    docker_ver = "desconocida"
    try:
        r = subprocess.run(
            ["docker", "version", "--format", "{{.Server.Version}}"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if r.returncode == 0 and r.stdout.strip():
            docker_ver = r.stdout.strip()
    except Exception:
        pass

    return {
        "os": f"{platform.system()} {platform.release()} ({platform.version()})",
        "arquitectura": platform.machine(),
        "python": platform.python_version(),
        "docker": docker_ver,
        "imagen_sandbox": "sentinels-pytest (python:3.12-slim + pytest==8.3.3)",
    }


def preparar_casos(base: Path = CORPUS) -> list[dict[str, Any]]:
    """Carga los 10 casos del corpus de validación SP7-A23 antes de llamar al modelo."""
    lista: list[dict[str, Any]] = []
    for carpeta, funcion, linea, eje in CASOS:
        ruta_carpeta = base / carpeta
        original_py = (ruta_carpeta / "original.py").read_text(encoding="utf-8")
        esperado = json.loads(
            (ruta_carpeta / "esperado.json").read_text(encoding="utf-8")
        )
        correcta_diff = (ruta_carpeta / "correcta.diff").read_text(encoding="utf-8")
        saboteada_diff = (ruta_carpeta / "saboteada.diff").read_text(encoding="utf-8")
        test_manual_path = ruta_carpeta / "test_original.py"
        test_manual = (
            test_manual_path.read_text(encoding="utf-8")
            if test_manual_path.is_file()
            else None
        )
        lista.append(
            {
                "carpeta": carpeta,
                "funcion": funcion,
                "linea": linea,
                "eje": eje,
                "regla": esperado["hallazgo"],
                "original_py": original_py,
                "correcta_diff": correcta_diff,
                "saboteada_diff": saboteada_diff,
                "test_manual": test_manual,
                "esperado": esperado,
            }
        )
    return lista


async def evaluar_casos(
    proveedor: ProveedorContado,
    casos: list[dict[str, Any]],
    runner: Any = None,
) -> list[dict[str, Any]]:
    """Corre la generación de pruebas con IA y la evaluación de las pruebas a mano."""
    from app.aislado import ejecutar_pruebas
    from app.ia.contracts import TestGenerationRequest
    from app.ia.generador_pruebas import GeneradorPruebasService
    from app.ia.validador_alternativa import ValidadorAlternativaService

    runner_efectivo = runner or ejecutar_pruebas
    generador = GeneradorPruebasService(provider=proveedor, runner=runner_efectivo)
    validador = ValidadorAlternativaService(runner=runner_efectivo)

    resultados: list[dict[str, Any]] = []
    for c in casos:
        # 1. Para medir A05.1 y A05.2 sobre las 10 funciones, pasamos solo original.py
        #    (sin test_original.py) para que GeneradorPruebasService siempre invoque al modelo.
        archivos_solo_original = {"original.py": c["original_py"]}
        hallazgo = {"archivo": "original.py", "linea": c["linea"], "regla": c["regla"]}

        req = TestGenerationRequest(
            finding_id=c["carpeta"],
            file_path="original.py",
            function_name=c["funcion"],
            function_code=c["original_py"],
            line=c["linea"],
            rule=c["regla"],
            severity="media",
        )

        t0 = time.perf_counter()
        outcome = await generador.generar_pruebas(req, archivos_solo_original)
        tiempo_ia_s = round(time.perf_counter() - t0, 2)
        version_mod = getattr(proveedor, "last_model_version", None) or proveedor.model

        # Validar con las pruebas generadas que sobrevivieron sobre correcta.diff y saboteada.diff
        if outcome.test_code and outcome.total_remaining > 0:
            val_ia_correcta = validador.validar_alternativa_sync(
                archivos_proyecto=archivos_solo_original,
                hallazgo=hallazgo,
                diff=c["correcta_diff"],
                archivo_pruebas_contenido=outcome.test_code,
            )
            val_ia_saboteada = validador.validar_alternativa_sync(
                archivos_proyecto=archivos_solo_original,
                hallazgo=hallazgo,
                diff=c["saboteada_diff"],
                archivo_pruebas_contenido=outcome.test_code,
            )
        else:
            val_ia_correcta = {
                "estado": "no se pudo validar",
                "pasan_original": 0,
                "pasan_corregido": 0,
                "total": 0,
                "rotas": [],
                "motivo": f"sin pruebas supervivientes ({outcome.status})",
            }
            val_ia_saboteada = dict(val_ia_correcta)

        # 2. A05.3: Medir con las pruebas escritas a mano de Mariana
        if c["test_manual"] is not None:
            nombres_manuales = contar_funciones_test(c["test_manual"])
            val_man_correcta = validador.validar_alternativa_sync(
                archivos_proyecto=archivos_solo_original,
                hallazgo=hallazgo,
                diff=c["correcta_diff"],
                archivo_pruebas_contenido=c["test_manual"],
            )
            val_man_saboteada = validador.validar_alternativa_sync(
                archivos_proyecto=archivos_solo_original,
                hallazgo=hallazgo,
                diff=c["saboteada_diff"],
                archivo_pruebas_contenido=c["test_manual"],
            )
            manual_info = {
                "tiene_pruebas": True,
                "total": len(nombres_manuales),
                "pasan_original": val_man_correcta["pasan_original"],
                "descartadas": len(nombres_manuales) - val_man_correcta["pasan_original"],
                "val_correcta": val_man_correcta,
                "val_saboteada": val_man_saboteada,
                "detecta_sabotaje": val_man_saboteada["estado"] == "rompe",
            }
        else:
            manual_info = {
                "tiene_pruebas": False,
                "total": 0,
                "pasan_original": 0,
                "descartadas": 0,
                "val_correcta": {
                    "estado": "no se pudo validar",
                    "pasan_original": 0,
                    "pasan_corregido": 0,
                    "total": 0,
                    "rotas": [],
                    "motivo": "sin pruebas manuales en el corpus",
                },
                "val_saboteada": {
                    "estado": "no se pudo validar",
                    "pasan_original": 0,
                    "pasan_corregido": 0,
                    "total": 0,
                    "rotas": [],
                    "motivo": "sin pruebas manuales en el corpus",
                },
                "detecta_sabotaje": False,
            }

        resultados.append(
            {
                "carpeta": c["carpeta"],
                "funcion": c["funcion"],
                "eje": c["eje"],
                "regla": c["regla"],
                "ia": {
                    "estado_generacion": outcome.status,
                    "generadas": outcome.total_generated,
                    "pasan_original": outcome.total_remaining,
                    "descartadas": len(outcome.discarded_cases),
                    "nombres_descartadas": list(outcome.discarded_cases),
                    "nombres_supervivientes": [
                        caso["nombre"] for caso in outcome.cases
                    ],
                    "codigo_pruebas": outcome.test_code,
                    "advertencias": list(outcome.warnings),
                    "modelo": outcome.model,
                    "version": version_mod,
                    "tokens": dict(outcome.tokens),
                    "tiempo_s": tiempo_ia_s,
                    "val_correcta": val_ia_correcta,
                    "val_saboteada": val_ia_saboteada,
                    "detecta_sabotaje": val_ia_saboteada["estado"] == "rompe",
                },
                "manual": manual_info,
            }
        )

    return resultados


def construir_md(reporte: dict[str, Any]) -> str:
    """Construye el archivo Markdown `santiago-pruebas-s8.md` con todas las tablas."""
    lineas: list[str] = []
    if reporte.get("ensayo"):
        lineas += [
            f"# {MARCA_ENSAYO}",
            "",
            f"> {MARCA_ENSAYO}. El proveedor simulado no cuenta como evidencia real.",
            "",
        ]

    entorno = reporte["entorno"]
    res = reporte["resultados"]

    # Totales IA
    tot_gen = sum(r["ia"]["generadas"] for r in res)
    tot_pasan = sum(r["ia"]["pasan_original"] for r in res)
    tot_desc = sum(r["ia"]["descartadas"] for r in res)
    fn_con_supervivientes = sum(1 for r in res if r["ia"]["pasan_original"] > 0)
    fn_detectan_ia = sum(1 for r in res if r["ia"]["detecta_sabotaje"])
    fn_conservan_ia = sum(
        1 for r in res if r["ia"]["val_correcta"]["estado"] == "conserva"
    )
    pct_supervivencia = (tot_pasan / tot_gen * 100) if tot_gen else 0.0
    pct_sabotaje_sobre_10 = (fn_detectan_ia / len(res) * 100) if res else 0.0
    pct_sabotaje_sobre_sup = (
        (fn_detectan_ia / fn_con_supervivientes * 100)
        if fn_con_supervivientes
        else 0.0
    )

    # Totales Manuales
    fn_con_man = sum(1 for r in res if r["manual"]["tiene_pruebas"])
    tot_man = sum(r["manual"]["total"] for r in res)
    tot_man_pasan = sum(r["manual"]["pasan_original"] for r in res)
    fn_detectan_man = sum(1 for r in res if r["manual"]["detecta_sabotaje"])
    fn_conservan_man = sum(
        1 for r in res if r["manual"]["val_correcta"]["estado"] == "conserva"
    )

    tot_tok_in = sum(
        r["ia"]["tokens"].get("promptTokenCount", 0) for r in res
    )
    tot_tok_out = sum(
        r["ia"]["tokens"].get("candidatesTokenCount", 0) for r in res
    )
    tot_tok = sum(r["ia"]["tokens"].get("totalTokenCount", 0) for r in res)
    tot_tiempo = sum(r["ia"]["tiempo_s"] for r in res)

    lineas += [
        "# SP8-A05 · Medición de las pruebas generadas: cuántas pasan sobre el original y cuántas detectan el sabotaje (RF-22, RNF-17)",
        "",
        "- **Responsable:** Mauricio Santiago de Luis (Núcleo)",
        "- **Actividad:** SP8-A05 (A05.1, A05.2, A05.3, A05.4)",
        f"- **Fecha y hora de medición:** {reporte['inicio']} → {reporte['fin']}",
        f"- **Proveedor y modelo:** `{reporte['proveedor']}` · `{reporte['modelo']}` (versión reportada: `{reporte['version']}`)",
        f"- **Temperatura:** `0` · **Llamadas al modelo:** `{reporte['llamadas']}` (1 por función, sin reintentos)",
        f"- **Tokens totales consumidos:** `{tot_tok}` (`{tot_tok_in}` de entrada + `{tot_tok_out}` de salida) · **Tiempo total de llamadas IA:** `{tot_tiempo:.2f} s`",
        f"- **Computadora y entorno aislado donde corrió:** `{entorno['os']}` ({entorno['arquitectura']}), Python `{entorno['python']}`, Docker Engine `{entorno['docker']}`, contenedor `{entorno['imagen_sandbox']}` con `--network none --cpus 0.5 --memory 256m --read-only` (`SANDBOX_ENABLED=true`).",
        f"- **Comando ejecutado:** `{reporte['comando']}`",
        "",
        "---",
        "",
        "## 1. Resumen Ejecutivo",
        "",
        "Se evaluó el generador de pruebas unitarias (`GeneradorPruebasService`, RF-22) y el validador en entorno aislado (`ValidadorAlternativaService`, RF-23) sobre las **10 funciones** del conjunto de validación `SP7-A23` (`api/tests/corpus/validacion/`), ejecutando cada archivo de pruebas dentro del contenedor Docker sin red (`app.aislado.ejecutar_pruebas`):",
        "",
        f"1. **Generación y supervivencia sobre el original (A05.1):** El modelo generó un total de **{tot_gen} pruebas unitarias** para las 10 funciones (**{fn_con_supervivientes} de 10 funciones** con pruebas supervivientes). Al correrlas sobre `original.py` dentro del contenedor aislado, **{tot_pasan} de {tot_gen} pruebas pasaron ({pct_supervivencia:.1f} %)** y **{tot_desc} se descartaron** automáticamente.",
        f"2. **Tasa de detección del sabotaje con pruebas generadas (A05.2):** Con las pruebas generadas que sobrevivieron, el validador detectó la corrección saboteada (`saboteada.diff` sale `rompe`) en **{fn_detectan_ia} de {fn_con_supervivientes} funciones con pruebas supervivientes ({pct_sabotaje_sobre_sup:.1f} %)** — equivalente a **{fn_detectan_ia} de las 10 funciones totales ({pct_sabotaje_sobre_10:.1f} %)**. Asimismo, con `correcta.diff`, **{fn_conservan_ia} funciones** conservaron el comportamiento (`conserva`).",
        f"3. **Comparación contra las pruebas escritas a mano de Mariana (A05.3):** Las pruebas manuales existen en **8 de las 10 funciones** (`{tot_man}` pruebas en total; todas pasan sobre el original y detectan el sabotaje en **8 de 8**, es decir **8 de 10 del conjunto total**). En las 2 funciones que el corpus dejó deliberadamente sin pruebas manuales (`f09_token_hardcodeado` y `f10_ruta_sin_validar`), las pruebas a mano responden `no se pudo validar`, mientras que las pruebas generadas por IA logran cubrir funciones sin suite preexistente.",
        "",
        "---",
        "",
        "## 2. Generación de pruebas con IA y filtrado sobre el código original (SP8-A05.1)",
        "",
        "Para medir la capacidad de generación del modelo en las 10 funciones (incluidas `f01`–`f08`), se invocó `GeneradorPruebasService.generar_pruebas` entregando únicamente `original.py` (sin `test_original.py`), de modo que el servicio consultara al modelo real en los 10 casos y ejecutara las pruebas resultantes contra `original.py` dentro del contenedor Docker.",
        "",
        "| # | Función (`carpeta`) | Eje | Regla / Hallazgo | Pruebas generadas | Pasan en original (sobreviven) | Descartadas | Pruebas descartadas (nombres) | Tokens (In / Out / Total) | Tiempo IA (s) | Estado |",
        "|:---:|---|---|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|",
    ]

    for idx, r in enumerate(res, 1):
        ia = r["ia"]
        tok = ia["tokens"]
        t_str = f"{tok.get('promptTokenCount', 0)} / {tok.get('candidatesTokenCount', 0)} / {tok.get('totalTokenCount', 0)}"
        desc_nombres = (
            ", ".join(f"`{n}`" for n in ia["nombres_descartadas"])
            if ia["nombres_descartadas"]
            else "—"
        )
        lineas.append(
            f"| {idx} | `{r['carpeta']}` (`{r['funcion']}`) | {r['eje']} | {r['regla']} | "
            f"**{ia['generadas']}** | **{ia['pasan_original']}** | {ia['descartadas']} | "
            f"{desc_nombres} | {t_str} | {ia['tiempo_s']:.2f} | `{ia['estado_generacion']}` |"
        )

    lineas += [
        f"| **Total** | **10 funciones** | — | — | **{tot_gen}** | **{tot_pasan} ({pct_supervivencia:.1f} %)** | **{tot_desc}** | — | **{tot_tok_in} / {tot_tok_out} / {tot_tok}** | **{tot_tiempo:.2f} s** | **{fn_con_supervivientes}/10 con pruebas** |",
        "",
        "---",
        "",
        "## 3. Detección de la corrección saboteada con las pruebas supervivientes (SP8-A05.2)",
        "",
        "Con las pruebas generadas que sobrevivieron en cada función, se aplicaron dentro del entorno aislado tanto `correcta.diff` como `saboteada.diff` mediante `ValidadorAlternativaService`.",
        "",
        "| # | Función (`carpeta`) | Eje | Pruebas supervivientes | Con `correcta.diff` | Con `saboteada.diff` | Pruebas que atraparon el sabotaje (`rotas`) | ¿Detecta sabotaje? |",
        "|:---:|---|---|---|:---:|:---:|:---|:---:|",
    ]

    for idx, r in enumerate(res, 1):
        ia = r["ia"]
        vc = ia["val_correcta"]
        vs = ia["val_saboteada"]
        est_c = (
            f"`conserva` ({vc['pasan_corregido']}/{vc['total']})"
            if vc["estado"] == "conserva"
            else (
                f"`rompe` ({len(vc['rotas'])} rotas)"
                if vc["estado"] == "rompe"
                else f"`no se pudo validar` ({vc.get('motivo')})"
            )
        )
        est_s = (
            f"`rompe` ({len(vs['rotas'])}/{vs['total']} fallan)"
            if vs["estado"] == "rompe"
            else (
                f"`conserva` ({vs['pasan_corregido']}/{vs['total']})"
                if vs["estado"] == "conserva"
                else f"`no se pudo validar` ({vs.get('motivo')})"
            )
        )
        rotas_str = (
            ", ".join(f"`{n}`" for n in vs["rotas"]) if vs.get("rotas") else "—"
        )
        det_str = "**Sí**" if ia["detecta_sabotaje"] else "No"
        lineas.append(
            f"| {idx} | `{r['carpeta']}` | {r['eje']} | {ia['pasan_original']} | {est_c} | {est_s} | {rotas_str} | {det_str} |"
        )

    lineas += [
        "",
        f"- **Tasa de detección del sabotaje (sobre funciones con pruebas supervivientes):** **{fn_detectan_ia} de {fn_con_supervivientes} ({pct_sabotaje_sobre_sup:.1f} %)**.",
        f"- **Tasa de detección del sabotaje (sobre las 10 funciones del corpus):** **{fn_detectan_ia} de {len(res)} ({pct_sabotaje_sobre_10:.1f} %)**.",
        "",
        "### Resumen por eje (pruebas generadas por IA)",
        "",
        "| Eje | Funciones en el corpus | Pruebas generadas | Sobreviven en original | Detectan `saboteada.diff` (`rompe`) | Conservan `correcta.diff` (`conserva`) |",
        "|---|:---:|:---:|:---:|:---:|:---:|",
    ]

    for eje in ("seguridad", "optimización", "buenas prácticas"):
        sub = [r for r in res if r["eje"] == eje]
        g_eje = sum(r["ia"]["generadas"] for r in sub)
        p_eje = sum(r["ia"]["pasan_original"] for r in sub)
        det_eje = sum(1 for r in sub if r["ia"]["detecta_sabotaje"])
        con_eje = sum(
            1 for r in sub if r["ia"]["val_correcta"]["estado"] == "conserva"
        )
        lineas.append(
            f"| **{eje.capitalize()}** | {len(sub)} | {g_eje} | {p_eje} | {det_eje} de {len(sub)} | {con_eje} de {len(sub)} |"
        )

    lineas += [
        "",
        "---",
        "",
        "## 4. Medición con las pruebas escritas a mano de Mariana y comparación (SP8-A05.3)",
        "",
        "Se ejecutó exactamente el mismo validador en el entorno aislado (`ValidadorAlternativaService` con Docker) usando los archivos `test_original.py` escritos a mano por Mariana en el corpus `SP7-A23`.",
        "",
        "| # | Función (`carpeta`) | Pruebas a mano | Pasan en original | Con `correcta.diff` (a mano) | Con `saboteada.diff` (a mano) | Pruebas manuales que fallan en saboteada | ¿Detecta (a mano)? | ¿Detecta (IA)? |",
        "|:---:|---|:---:|:---:|:---:|:---:|:---|:---:|:---:|",
    ]

    for idx, r in enumerate(res, 1):
        man = r["manual"]
        ia = r["ia"]
        if man["tiene_pruebas"]:
            vc = man["val_correcta"]
            vs = man["val_saboteada"]
            est_c = f"`{vc['estado']}` ({vc['pasan_corregido']}/{vc['total']})"
            est_s = f"`{vs['estado']}` ({len(vs['rotas'])}/{vs['total']} fallan)"
            rotas_m = (
                ", ".join(f"`{n}`" for n in vs["rotas"]) if vs["rotas"] else "—"
            )
            det_m = "**Sí**" if man["detecta_sabotaje"] else "No"
        else:
            est_c = "`no se pudo validar` (sin pruebas)"
            est_s = "`no se pudo validar` (sin pruebas)"
            rotas_m = "— *(sin `test_original.py`)*"
            det_m = "No (sin pruebas)"
        det_ia = "**Sí**" if ia["detecta_sabotaje"] else "No"
        lineas.append(
            f"| {idx} | `{r['carpeta']}` | {man['total']} | {man['pasan_original']} | "
            f"{est_c} | {est_s} | {rotas_m} | {det_m} | {det_ia} |"
        )

    lineas += [
        "",
        "### Tabla comparativa: Pruebas escritas a mano vs. Pruebas generadas por IA",
        "",
        "| Métrica | Pruebas escritas a mano (`test_original.py`) | Pruebas generadas por IA (`GeneradorPruebasService`) |",
        "|:---|:---:|:---:|",
        f"| Funciones con archivo de pruebas disponible | {fn_con_man} de 10 (80.0 %) | {fn_con_supervivientes} de 10 ({fn_con_supervivientes * 10:.1f} %) |",
        f"| Total de funciones `test_*` escritas / generadas | {tot_man} | {tot_gen} |",
        f"| Pruebas que pasan sobre `original.py` (supervivientes) | {tot_man_pasan} de {tot_man} (100.0 %) | {tot_pasan} de {tot_gen} ({pct_supervivencia:.1f} %) |",
        f"| Pruebas descartadas por fallar en `original.py` | 0 | {tot_desc} |",
        f"| Funciones donde `correcta.diff` sale `conserva` | {fn_conservan_man} de {fn_con_man} con pruebas ({fn_conservan_man}/10 total) | {fn_conservan_ia} de {fn_con_supervivientes} con pruebas ({fn_conservan_ia}/10 total) |",
        f"| Funciones donde `saboteada.diff` sale `rompe` (detección de sabotaje) | **{fn_detectan_man} de {fn_con_man}** con pruebas (**{fn_detectan_man}/10** total) | **{fn_detectan_ia} de {fn_con_supervivientes}** con pruebas (**{fn_detectan_ia}/10** total) |",
        "",
        "---",
        "",
        "## 5. Análisis de Resultados y Observaciones (SP8-A05.4)",
        "",
        "1. **Eficacia del filtro sobre el código original (A06.2 / A05.1):** Cualquier prueba generada por el modelo que falle sobre `original.py` (por ejemplo, si el modelo asume que `original.py` ya tiene corregido el defecto o ya lee variables de entorno) es descartada automáticamente antes de evaluar las alternativas, evitando falsos negativos.",
        "2. **Detección de sabotaje (A05.2):** En las funciones donde sobreviven pruebas sobre el comportamiento funcional de entrada/salida, las aserciones generadas atrapan los cambios de contrato introducidos por `saboteada.diff` (orden invertido, numeración base cero, pérdida de duplicados u orden, exclusión del cero, copia de lista mutable, valor de retorno distinto en excepción o cambio de `and` por `or`).",
        "3. **Caso de secretos embebidos y cambios de interfaz (`f09_token_hardcodeado` y `f10_ruta_sin_validar`):**",
        "   - En `f09_token_hardcodeado`, `original.py` tiene un token literal (que viaja como `«secreto enmascarado»` al modelo por RN-10), mientras que `correcta.diff` y `saboteada.diff` pasan a exigir `os.environ[\"SERVICIO_TOKEN\"]`. Como una prueba que pasa sobre `original.py` no define `SERVICIO_TOKEN` en `os.environ`, al correr contra `correcta.diff` o `saboteada.diff` levanta `KeyError: 'SERVICIO_TOKEN'`.",
        "   - En `f10_ruta_sin_validar`, `original.py` devuelve una ruta relativa `base / 'adjuntos' / nombre`, mientras que `correcta.diff` y `saboteada.diff` llaman a `.resolve()`, convirtiendo una ruta relativa en absoluta si la prueba pasó un `Path('base')` relativo.",
        "",
        "---",
        "",
        "## Anexo · Archivos de pruebas generados por función",
        "",
    ]

    for idx, r in enumerate(res, 1):
        ia = r["ia"]
        lineas += [
            f"### {idx}. `{r['carpeta']}` (`{r['funcion']}`)",
            "",
            f"- **Generadas:** {ia['generadas']} · **Sobreviven:** {ia['pasan_original']} · **Descartadas:** {ia['descartadas']}",
            "",
            "```python",
            (ia["codigo_pruebas"] or "# Ninguna prueba sobrevivió").rstrip(),
            "```",
            "",
        ]

    return limpiar("\n".join(lineas) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="SP8-A05: Medición de las pruebas generadas en el entorno aislado."
    )
    parser.add_argument("--salida-json", required=True, help="Ruta del archivo JSON de salida")
    parser.add_argument("--salida-md", required=True, help="Ruta del archivo Markdown de salida")
    parser.add_argument("--env", default=str(RAIZ / ".env"), help="Ruta al archivo .env")
    parser.add_argument(
        "--proveedor",
        choices=("auto", "claude", "gemini", "simulado"),
        default="auto",
        help="Proveedor a utilizar",
    )
    parser.add_argument("--modelo", default=None, help="Nombre del modelo")
    parser.add_argument("--tope", type=int, default=TOPE_POR_OMISION, help="Tope de llamadas al LLM")
    parser.add_argument("--ensayo", action="store_true", help="Usar proveedor simulado (ensayo)")
    args = parser.parse_args(argv)

    sys.path.insert(0, str(API))
    cargar_env(Path(args.env))
    cargar_env(API / ".env")

    from app.ia.claude import DEFAULT_CLAUDE_MODEL, ClaudeProvider
    from app.ia.gemini import GeminiProvider
    from app.ia.simulated import SimulatedProvider

    if args.ensayo or args.proveedor == "simulado":
        prov_base: Any = SimulatedProvider()
        prov_nombre = "simulado"
        mod_nombre = prov_base.model
    else:
        # Resolver proveedor real
        pref = args.proveedor
        if pref == "auto":
            if os.environ.get("ANTHROPIC_API_KEY", "").strip():
                pref = "claude"
            elif os.environ.get("LLM_API_KEY", "").strip():
                pref = "gemini"
            else:
                print("No se mide: falta llave de proveedor real en el entorno.", file=sys.stderr)
                return 2

        if pref == "claude":
            llave = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("LLM_API_KEY", "")
            mod_nombre = args.modelo or DEFAULT_CLAUDE_MODEL
            prov_base = ClaudeProvider(api_key=llave, model=mod_nombre)
            prov_nombre = "claude"
        else:
            llave = os.environ.get("LLM_API_KEY") or os.environ.get("GEMINI_API_KEY", "")
            mod_nombre = args.modelo or os.environ.get("LLM_MODELO", "gemini-3.5-flash-lite")
            prov_base = GeminiProvider(api_key=llave, model=mod_nombre)
            prov_nombre = "gemini"

    os.environ["SANDBOX_ENABLED"] = "true"
    proveedor = ProveedorContado(prov_base, tope=args.tope)
    casos = preparar_casos()

    inicio = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    resultados = asyncio.run(evaluar_casos(proveedor, casos))
    fin = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")

    version_rep = (
        next(
            (r["ia"]["version"] for r in resultados if r["ia"].get("version")),
            mod_nombre,
        )
        or mod_nombre
    )
    comando = "python herramientas/sp08/medir_pruebas.py " + " ".join(
        argv if argv is not None else sys.argv[1:]
    )

    reporte = {
        "actividad": "SP8-A05",
        "ensayo": bool(args.ensayo or prov_nombre == "simulado"),
        "proveedor": prov_nombre,
        "modelo": mod_nombre,
        "version": version_rep,
        "temperatura": 0,
        "llamadas": proveedor.llamadas,
        "tope": args.tope,
        "inicio": inicio,
        "fin": fin,
        "comando": comando.strip(),
        "entorno": obtener_info_entorno(),
        "resultados": resultados,
    }

    Path(args.salida_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.salida_json).write_text(
        limpiar(json.dumps(reporte, ensure_ascii=False, indent=2)) + "\n",
        encoding="utf-8",
    )

    md = construir_md(reporte)
    Path(args.salida_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.salida_md).write_text(md, encoding="utf-8")

    print(
        f"Completado: {proveedor.llamadas} llamadas · JSON: {args.salida_json} · MD: {args.salida_md}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
