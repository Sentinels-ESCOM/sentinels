"""Servicio de propuesta de correcciones con IA (SP5-A06, RF-33)."""

import ast
import asyncio
import builtins
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .contracts import CorrectionRequest
from .enmascarar import enmascarar_texto
from .provider import LlmProvider
from .verificador_correccion import aplicar_diff, verificar_correccion


def _obtener_funciones_no_definidas(codigo: str) -> list[str]:
    """Identifica llamadas a funciones que no están definidas ni importadas en el archivo (PA-027.6)."""
    try:
        tree = ast.parse(codigo)
    except SyntaxError:
        return []

    definidos = set(dir(builtins))
    definidos.update([
        "__file__", "__name__", "__doc__", "__package__",
        "super", "self", "cls", "args", "kwargs",
    ])

    for nodo in ast.walk(tree):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                definidos.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(nodo, ast.ImportFrom):
            for alias in nodo.names:
                definidos.add(alias.asname or alias.name)
        elif isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            definidos.add(nodo.name)
        elif isinstance(nodo, ast.Name) and isinstance(nodo.ctx, ast.Store):
            definidos.add(nodo.id)

    no_definidas = set()
    for nodo in ast.walk(tree):
        if isinstance(nodo, ast.Call):
            if isinstance(nodo.func, ast.Name):
                if nodo.func.id not in definidos:
                    no_definidas.add(nodo.func.id)
    return sorted(no_definidas)


@dataclass(frozen=True)
class CorrectionOutcome:
    diff: str | None
    model: str
    version: str
    tokens: dict[str, int]
    status: str
    verdict: dict[str, Any]
    warning: str | None = None


class CorrectionService:
    def __init__(
        self,
        provider: LlmProvider,
        max_output_tokens: int = 2048,
    ) -> None:
        self.provider = provider
        self.max_output_tokens = max_output_tokens

    async def propose_correction(
        self,
        request: CorrectionRequest,
        project_files: list[dict],
        hallazgo_motor: dict,
    ) -> CorrectionOutcome:
        """Propone una corrección para el hallazgo, enmascarando secretos y verificando sin ejecutar."""
        # 1. Enmascarar la función afectada antes de enviar al modelo (RN-10, SP5-A07.1)
        funcion_enmascarada = enmascarar_texto(request.function_code)
        req_enmascarado = CorrectionRequest(
            finding_id=request.finding_id,
            file_path=request.file_path,
            line=request.line,
            rule=request.rule,
            severity=request.severity,
            function_code=funcion_enmascarada,
            file_content=request.file_content,
            function_start_line=request.function_start_line,
            function_end_line=request.function_end_line,
        )

        # 2. Consultar al proveedor
        raw = await self.provider.generate_correction(
            req_enmascarado, max_output_tokens=self.max_output_tokens
        )

        tokens_reales = getattr(self.provider, "last_usage", None) or {
            "promptTokenCount": 0,
            "candidatesTokenCount": 0,
            "totalTokenCount": 0,
        }
        version = (
            getattr(self.provider, "last_model_version", None)
            or ("1.0.0" if self.provider.name == "simulado" else "v1")
        )

        diff_raw = raw.get("diff") if isinstance(raw, Mapping) else None
        if not isinstance(diff_raw, str) or not diff_raw.strip():
            veredicto_fallido = {
                "cumple": False,
                "resumen": "no aplica: el modelo no devolvió un diff",
                "criterios": [],
            }
            return CorrectionOutcome(
                diff=None,
                model=self.provider.model,
                version=version,
                tokens=tokens_reales,
                status="sin corrección",
                verdict=veredicto_fallido,
                warning="No se pudo proponer una corrección.",
            )

        diff_str = diff_raw.strip() + "\n"

        # 3. Validar con verificar_correccion (SP5-A15, Luis)
        # S042-P2 (H1): el motor corre en un hilo; en el event loop congelaba toda la API.
        veredicto = await asyncio.to_thread(
            verificar_correccion, project_files, hallazgo_motor, diff_str
        )
        veredicto_dict = veredicto.a_dict()

        # Si el diff no aplica sobre el archivo original (A06.3)
        if veredicto.resumen.startswith("no aplica:"):
            return CorrectionOutcome(
                diff=None,
                model=self.provider.model,
                version=version,
                tokens=tokens_reales,
                status="sin corrección",
                verdict=veredicto_dict,
                warning="No se pudo proponer una corrección: el diff no aplica sobre el original.",
            )

        # 4. Descartar si llama a una función que no está definida ni importada (PA-027.6 / SP10-A01.2)
        try:
            archivo_orig = next(
                (a["contenido"] for a in project_files if a.get("ruta") == request.file_path),
                request.file_content,
            )
            corregido = aplicar_diff(archivo_orig, diff_str, request.file_path)
            no_definidas = _obtener_funciones_no_definidas(corregido)
            if no_definidas:
                nombres = ", ".join(f"'{f}'" for f in no_definidas)
                veredicto_descarte = {
                    "cumple": False,
                    "resumen": f"descartada: llama a función no definida ni importada ({nombres})",
                    "criterios": veredicto_dict.get("criterios", []),
                }
                return CorrectionOutcome(
                    diff=None,
                    model=self.provider.model,
                    version=version,
                    tokens=tokens_reales,
                    status="sin corrección",
                    verdict=veredicto_descarte,
                    warning=f"La corrección fue descartada porque llama a función no definida ni importada: {nombres}.",
                )
        except Exception:
            pass

        return CorrectionOutcome(
            diff=diff_str,
            model=self.provider.model,
            version=version,
            tokens=tokens_reales,
            status="sin validar",
            verdict=veredicto_dict,
            warning=None,
        )
