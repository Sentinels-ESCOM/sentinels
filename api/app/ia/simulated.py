"""Proveedor determinista para pruebas sin red, llave ni consumo."""

import asyncio
import re
from collections.abc import Mapping
from typing import Any

from .contracts import CorrectionRequest, ExplanationRequest


class SimulatedProvider:
    name = "simulado"
    model = "determinista-v1"

    def __init__(
        self,
        response: Mapping[str, Any] | None = None,
        delay_seconds: float | None = 0.0,
        context_response: Mapping[str, Any] | None = None,
        correction_response: Mapping[str, Any] | None = None,
    ) -> None:
        self.response = dict(response) if response is not None else None
        self.context_response = dict(context_response) if context_response is not None else None
        self.correction_response = dict(correction_response) if correction_response is not None else None
        self.delay_seconds = delay_seconds
        self.calls = 0
        # Lo que llegó al proveedor, tal cual (para probar que los secretos no salen, SP5-A07.1).
        self.recibidos: list[ExplanationRequest] = []
        self.recibidos_correccion: list[CorrectionRequest] = []
        self.recibidos_contexto: list[str] = []

    async def generate_explanation(
        self, request: ExplanationRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        self.calls += 1
        self.recibidos.append(request)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        if self.response is not None:
            return dict(self.response)
        ids_contexto = [item.identifier for item in request.context_items]
        nota_contexto = (
            f" considerando el contexto del proyecto ({', '.join(ids_contexto)})"
            if ids_contexto
            else ""
        )
        return {
            "hallazgo_id": request.finding_id,
            "archivo": request.file_path,
            "linea": request.line,
            "regla": request.rule,
            "explicacion": (
                f"Explicación simulada del hallazgo en {request.file_path} (línea {request.line}) "
                f"por la regla {request.rule}{nota_contexto}, para comprobar el contrato sin "
                "consultar un modelo externo."
            ),
            "contexto_usado": ids_contexto,
            "advertencias": ["Resultado de proveedor simulado."],
        }

    async def generate_context_elements(
        self, context_text: str, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP3-A07. Sin `context_response`, cada oración del texto es una regla de negocio.

        No interpreta nada: solo permite probar la ruta y las validaciones sin red ni llave.
        Cada frase_origen es una oración literal del texto, así que pasa la comprobación.
        """
        self.calls += 1
        self.recibidos_contexto.append(context_text)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        if self.context_response is not None:
            return dict(self.context_response)
        oraciones = [
            o.strip()
            for linea in context_text.splitlines()
            for o in re.split(r"(?<=[.!?])\s+", linea)
            if o.strip()
        ]
        return {
            "elementos": [
                {"id": f"E{n}", "tipo": "regla_negocio", "texto": oracion, "frase_origen": oracion}
                for n, oracion in enumerate(oraciones, start=1)
            ],
            "advertencias": ["Resultado de proveedor simulado."],
        }

    async def generate_correction(
        self, request: CorrectionRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP5-A06: propone corrección mínima como diff unificado de la función afectada."""
        import difflib

        self.calls += 1
        self.recibidos_correccion.append(request)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        if self.correction_response is not None:
            return dict(self.correction_response)

        # Si el hallazgo pide explícitamente un diff inválido para probar A06.3
        if "DIFF_INVALIDO" in (request.rule, request.finding_id) or "invalido" in request.finding_id.lower():
            diff_invalido = (
                f"--- a/{request.file_path}\n"
                f"+++ b/{request.file_path}\n"
                "@@ -999,3 +999,3 @@\n"
                "-linea_inexistente_que_no_aplica\n"
                "+linea_inventada\n"
            )
            return {"diff": diff_invalido}

        original_lines = request.file_content.splitlines(keepends=True)
        modified_lines = list(original_lines)
        idx = max(0, min(request.line - 1, len(modified_lines) - 1)) if modified_lines else 0
        if modified_lines:
            target = modified_lines[idx]
            if "eval(" in target:
                modified_lines[idx] = target.replace("eval(", "ast.literal_eval(")
            elif 'f"' in target and "execute(" in target:
                modified_lines[idx] = target.replace('f"', '"')
            elif "def " in target:
                modified_lines[idx] = re.sub(
                    r"def ([A-Z][a-zA-Z0-9_]*)",
                    lambda m: "def " + m.group(1).lower(),
                    target,
                )
            else:
                modified_lines[idx] = target.rstrip("\r\n") + "  # correccion simulada\n"

        diff_iter = difflib.unified_diff(
            original_lines,
            modified_lines,
            fromfile=f"a/{request.file_path}",
            tofile=f"b/{request.file_path}",
        )
        diff_str = "".join(diff_iter)
        if not diff_str:
            diff_str = (
                f"--- a/{request.file_path}\n"
                f"+++ b/{request.file_path}\n"
                f"@@ -{request.line},1 +{request.line},1 @@\n"
                f"-{original_lines[idx] if original_lines else ''}"
                f"+{modified_lines[idx] if modified_lines else ''}"
            )
        return {"diff": diff_str}

