"""Validadores de esquemas de IA para el Sprint 6 (SP6-A20.2, RF-34, SP6-A25, contrato v0.6).

Los esquemas de respuesta de IA viven únicamente en `api/app/ia/` (acuerdo v0.6, PR #241/#242).
"""

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

DIR_IA = Path(__file__).resolve().parent / "ia"
DIR_MOTOR = Path(__file__).resolve().parent / "motor"
RUTA_ESQUEMA_RESUMEN = DIR_IA / "resumen.schema.json"
RUTA_ESQUEMA_REGLA_AHORA = DIR_IA / "regla-ahora.schema.json"


class ResumenInvalido(ValueError):
    """El resumen del diagnóstico no cumple el esquema; `motivos` dice qué falla."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


class ReglaAhoraInvalida(ValueError):
    """La respuesta de evaluación de regla no cumple el esquema; `motivos` dice qué falla."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


def verificar_sin_copias_en_motor() -> None:
    """Verifica que no existan copias divergentes de esquemas de IA en `api/app/motor/`."""
    duplicados = [
        nombre for nombre in ["resumen.schema.json", "regla-ahora.schema.json"]
        if (DIR_MOTOR / nombre).exists()
    ]
    if duplicados:
        raise RuntimeError(
            f"Los esquemas de IA deben vivir únicamente en api/app/ia/. "
            f"Se encontraron copias duplicadas en api/app/motor/: {', '.join(duplicados)}"
        )


def _crear_validador(ruta: Path) -> Draft202012Validator:
    esquema = json.loads(ruta.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(esquema)
    return Draft202012Validator(esquema)


_VALIDADOR_RESUMEN = _crear_validador(RUTA_ESQUEMA_RESUMEN)
_VALIDADOR_REGLA_AHORA = _crear_validador(RUTA_ESQUEMA_REGLA_AHORA)
# S043-P7: los esquemas, para podar lo que el modelo inventa antes de validar (app/ia/poda.py).
ESQUEMA_RESUMEN = _VALIDADOR_RESUMEN.schema
ESQUEMA_REGLA_AHORA = _VALIDADOR_REGLA_AHORA.schema


def motivos_rechazo_resumen(datos: Any) -> list[str]:
    """Lista de motivos por los que el resumen no cumple el esquema; vacía si cumple."""
    errores = sorted(
        _VALIDADOR_RESUMEN.iter_errors(datos),
        key=lambda e: [str(p) for p in e.absolute_path],
    )
    return [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'resumen'}: {e.message}"
        for e in errores
    ]


def validar_resumen(datos: Any) -> dict[str, Any]:
    """Valida que los datos cumplan el esquema de resumen y priorización de diagnóstico."""
    motivos = motivos_rechazo_resumen(datos)
    if motivos:
        raise ResumenInvalido(motivos)
    return datos


def motivos_rechazo_regla_ahora(datos: Any) -> list[str]:
    """Lista de motivos por los que la respuesta de regla-ahora no cumple el esquema; vacía si cumple."""
    errores = sorted(
        _VALIDADOR_REGLA_AHORA.iter_errors(datos),
        key=lambda e: [str(p) for p in e.absolute_path],
    )
    return [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'regla_ahora'}: {e.message}"
        for e in errores
    ]


def validar_regla_ahora(datos: Any) -> dict[str, Any]:
    """Valida que los datos cumplan el esquema de coincidencias de regla ad-hoc."""
    motivos = motivos_rechazo_regla_ahora(datos)
    if motivos:
        raise ReglaAhoraInvalida(motivos)
    return datos
