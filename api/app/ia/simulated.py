"""Proveedor determinista para pruebas sin red, llave ni consumo."""

import asyncio
from collections.abc import Mapping
from typing import Any

from .contracts import ExplanationRequest


class SimulatedProvider:
    name = "simulado"
    model = "determinista-v1"

    def __init__(
        self,
        response: Mapping[str, Any] | None = None,
        delay_seconds: float | None = 0.0,
    ) -> None:
        self.response = dict(response) if response is not None else None
        self.delay_seconds = delay_seconds
        self.calls = 0

    async def generate_explanation(
        self, request: ExplanationRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        self.calls += 1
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
