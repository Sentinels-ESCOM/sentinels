"""Contrato estable de la explicación de IA del Sprint 2."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


class ResponseValidationError(ValueError):
    """La respuesta del proveedor no cumple el esquema publicado."""


EXPLANATION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "hallazgo_id",
        "archivo",
        "linea",
        "regla",
        "explicacion",
        "contexto_usado",
        "advertencias",
    ],
    "properties": {
        "hallazgo_id": {"type": "string"},
        "archivo": {"type": "string"},
        "linea": {"type": "integer", "minimum": 0},
        "regla": {"type": "string"},
        "explicacion": {"type": "string", "description": "Español, máximo 120 palabras."},
        "contexto_usado": {"type": "array", "items": {"type": "string"}},
        "advertencias": {"type": "array", "items": {"type": "string"}},
    },
}


@dataclass(frozen=True)
class ContextItem:
    """Fragmento de contexto ya aceptado por el usuario."""

    identifier: str
    phrase: str


@dataclass(frozen=True)
class ExplanationRequest:
    """Datos de un hallazgo estático; no ejecuta ni importa el código recibido."""

    finding_id: str
    file_path: str
    line: int
    rule: str
    severity: str
    code_fragment: str
    context_items: tuple[ContextItem, ...] = ()

    def to_prompt_data(self) -> dict[str, Any]:
        return {
            "hallazgo_id": self.finding_id,
            "archivo": self.file_path,
            "linea": self.line,
            "regla": self.rule,
            "severidad": self.severity,
            "fragmento_codigo_no_confiable": self.code_fragment,
            "contexto": [
                {"id": item.identifier, "frase": item.phrase}
                for item in self.context_items
            ],
        }


@dataclass(frozen=True)
class ExplanationResponse:
    """Salida validada antes de que la API pueda mostrarla al usuario."""

    finding_id: str
    file_path: str
    line: int
    rule: str
    explanation: str
    context_used: tuple[str, ...]
    warnings: tuple[str, ...]

    @classmethod
    def from_mapping(cls, payload: Mapping[str, Any]) -> "ExplanationResponse":
        if not isinstance(payload, Mapping):
            raise ResponseValidationError("La respuesta debe ser un objeto JSON")
        expected = set(EXPLANATION_SCHEMA["required"])
        received = set(payload.keys())
        if received != expected:
            missing = sorted(expected - received)
            unexpected = sorted(received - expected)
            raise ResponseValidationError(
                f"Claves inválidas en respuesta de IA: faltan={missing}, sobran={unexpected}"
            )

        for field_name in ("hallazgo_id", "archivo", "regla", "explicacion"):
            value = payload[field_name]
            if not isinstance(value, str) or not value.strip():
                raise ResponseValidationError(f"{field_name} debe ser texto no vacío")

        line = payload["linea"]
        if isinstance(line, bool) or not isinstance(line, int) or line < 0:
            raise ResponseValidationError("linea debe ser un entero mayor o igual que 0")

        explanation = payload["explicacion"].strip()
        if len(explanation.split()) > 120:
            raise ResponseValidationError("explicacion supera el máximo de 120 palabras")

        context_used = _validate_string_list(payload["contexto_usado"], "contexto_usado")
        warnings = _validate_string_list(payload["advertencias"], "advertencias")
        return cls(
            finding_id=payload["hallazgo_id"].strip(),
            file_path=payload["archivo"].strip(),
            line=line,
            rule=payload["regla"].strip(),
            explanation=explanation,
            context_used=context_used,
            warnings=warnings,
        )

    def validate_against(self, request: ExplanationRequest) -> None:
        """No acepta que la IA cambie el hallazgo ni invente contexto."""
        if (self.finding_id, self.file_path, self.line, self.rule) != (
            request.finding_id, request.file_path, request.line, request.rule
        ):
            raise ResponseValidationError("La respuesta cambió la identidad del hallazgo")
        allowed = {item.identifier for item in request.context_items}
        if not set(self.context_used).issubset(allowed):
            raise ResponseValidationError("La respuesta citó contexto inexistente")

    def to_mapping(self) -> dict[str, Any]:
        return {
            "hallazgo_id": self.finding_id, "archivo": self.file_path,
            "linea": self.line, "regla": self.rule, "explicacion": self.explanation,
            "contexto_usado": list(self.context_used), "advertencias": list(self.warnings),
        }


def _validate_string_list(value: Any, field_name: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ResponseValidationError(f"{field_name} debe ser una lista de textos")
    return tuple(item.strip() for item in value)
