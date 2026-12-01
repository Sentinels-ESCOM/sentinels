"""Validación del formato único de hallazgo (SP4-A03, RNF-03, ADR-0004).

Todo hallazgo que el motor produce o la API guarda debe pasar por `validar_hallazgo`. El esquema
vive en un solo archivo, api/app/motor/hallazgo.schema.json.
"""

import json
from pathlib import Path

from jsonschema import Draft202012Validator

RUTA_ESQUEMA = Path(__file__).resolve().parent / "motor" / "hallazgo.schema.json"
SEVERIDADES = ("crítica", "alta", "media", "baja")


class HallazgoInvalido(ValueError):
    """El hallazgo no cumple el esquema; `motivos` dice qué campo falla y por qué."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


def _validador() -> Draft202012Validator:
    esquema = json.loads(RUTA_ESQUEMA.read_text(encoding="utf-8"))
    return Draft202012Validator(esquema)


_VALIDADOR = _validador()


def motivos_de_rechazo(hallazgo: object) -> list[str]:
    """Lista de motivos por los que el hallazgo no cumple el esquema; vacía si cumple."""
    errores = sorted(
        _VALIDADOR.iter_errors(hallazgo), key=lambda e: [str(p) for p in e.absolute_path]
    )
    return [
        f"{'.'.join(str(p) for p in e.absolute_path) or 'hallazgo'}: {e.message}"
        for e in errores
    ]


def validar_hallazgo(hallazgo: object) -> object:
    """Devuelve el hallazgo si cumple el esquema; si no, levanta HallazgoInvalido."""
    motivos = motivos_de_rechazo(hallazgo)
    if motivos:
        raise HallazgoInvalido(motivos)
    return hallazgo
