"""Validadores de esquemas de IA para el Sprint 7 (SP7-A14.2, RF-35, contrato v0.7).

Los esquemas de respuesta de IA viven únicamente en `api/app/ia/` (acuerdo v0.6, PR #241/#242).
"""

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

DIR_IA = Path(__file__).resolve().parent / "ia"
DIR_MOTOR = Path(__file__).resolve().parent / "motor"
RUTA_ESQUEMA_ALTERNATIVAS = DIR_IA / "alternativas.schema.json"


class AlternativasInvalida(ValueError):
    """La respuesta de alternativas de corrección no cumple el esquema o las reglas de negocio; `motivos` dice qué falla."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


def verificar_sin_copias_en_motor() -> None:
    """Verifica que no existan copias divergentes de esquemas de IA en `api/app/motor/`."""
    duplicados = [
        nombre for nombre in ["alternativas.schema.json"]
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


_VALIDADOR_ALTERNATIVAS = _crear_validador(RUTA_ESQUEMA_ALTERNATIVAS)


def motivos_reglas_recomendacion(datos: dict[str, Any]) -> list[str]:
    """Reglas de negocio para la alternativa recomendada (RF-24, RF-35, ADR-0011)."""
    motivos: list[str] = []
    alternativas = datos.get("alternativas")
    if not isinstance(alternativas, list):
        return motivos

    recomendadas = [alt for alt in alternativas if isinstance(alt, dict) and alt.get("recomendada") is True]
    if len(recomendadas) > 1:
        motivos.append("No puede existir más de una alternativa marcada como recomendada (RF-35).")

    for alt in alternativas:
        if isinstance(alt, dict) and alt.get("recomendada") is True:
            veredicto = alt.get("veredicto")
            cumple = veredicto.get("cumple") if isinstance(veredicto, dict) else False
            validacion = alt.get("validacion")
            estado = validacion.get("estado") if isinstance(validacion, dict) else None

            if not cumple or estado != "conserva":
                alt_id = alt.get("id", "desconocida")
                motivos.append(
                    f"La alternativa '{alt_id}' está marcada como recomendada pero no cumple las revisiones "
                    f"(cumple={cumple}) o no conserva el comportamiento (estado='{estado}'). "
                    f"Solo se recomienda si cumple y conserva (RF-24, RF-35)."
                )
    return motivos


def motivos_rechazo_alternativas(datos: Any) -> list[str]:
    """Lista de motivos por los que las alternativas no cumplen el esquema o reglas de negocio; vacía si cumple."""
    if not isinstance(datos, dict):
        return ["La respuesta de alternativas debe ser un objeto JSON."]

    errores = sorted(
        _VALIDADOR_ALTERNATIVAS.iter_errors(datos),
        key=lambda e: [str(p) for p in e.absolute_path],
    )
    motivos = [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'alternativas'}: {e.message}"
        for e in errores
    ]
    motivos.extend(motivos_reglas_recomendacion(datos))
    return motivos


def validar_alternativas(datos: Any) -> dict[str, Any]:
    """Valida que los datos cumplan el esquema de alternativas y las reglas de negocio."""
    motivos = motivos_rechazo_alternativas(datos)
    if motivos:
        raise AlternativasInvalida(motivos)
    return datos
