"""Validación del formato de propuesta de corrección (SP5-A36.3, RF-33, RN-03).

Toda corrección que el servicio de IA produzca o la API devuelva debe pasar por `validar_correccion`.
El esquema vive en api/app/motor/correccion.schema.json.
"""

import json
from pathlib import Path

from jsonschema import Draft202012Validator

RUTA_ESQUEMA_CORRECCION = Path(__file__).resolve().parent / "motor" / "correccion.schema.json"


class CorreccionInvalida(ValueError):
    """La propuesta de corrección no cumple el esquema; `motivos` dice qué falla."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


def _validador() -> Draft202012Validator:
    esquema = json.loads(RUTA_ESQUEMA_CORRECCION.read_text(encoding="utf-8"))
    return Draft202012Validator(esquema)


_VALIDADOR = _validador()


def motivos_de_rechazo(correccion: object) -> list[str]:
    """Lista de motivos por los que la corrección no cumple el esquema; vacía si cumple."""
    errores = sorted(
        _VALIDADOR.iter_errors(correccion), key=lambda e: [str(p) for p in e.absolute_path]
    )
    return [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'correccion'}: {e.message}"
        for e in errores
    ]


def validar_correccion(correccion: object) -> object:
    """Devuelve la corrección si cumple el esquema; si no, levanta CorreccionInvalida."""
    motivos = motivos_de_rechazo(correccion)
    if motivos:
        raise CorreccionInvalida(motivos)
    return correccion
