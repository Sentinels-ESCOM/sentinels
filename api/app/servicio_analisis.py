"""Orquesta un análisis: manda el código al motor como texto y valida lo que devuelve (SP4-A19).

Regla que no se negocia: el código del usuario se trata solo como texto. Aquí no se importa, no se
evalúa y no se ejecuta; el motor (Sergio) lo lee con ast.parse y ruff.
"""

import dataclasses
import importlib
import logging
import os
from collections import Counter
from collections.abc import Callable, Mapping
from typing import Protocol

from fastapi import HTTPException

from app import motor_provisional
from app.hallazgos import SEVERIDADES, HallazgoInvalido, validar_hallazgo

registro = logging.getLogger(__name__)

MENSAJE_MOTOR_NO_DISPONIBLE = "El motor de análisis no está disponible."
MENSAJE_HALLAZGO_INVALIDO = "El motor produjo un hallazgo con formato inválido."


class Motor(Protocol):
    """Lo que la API necesita del motor de análisis."""

    version: str

    def analizar(self, archivos: list[dict]) -> list[dict]:
        """Recibe [{ruta, contenido}] y devuelve hallazgos con el formato de ADR-0004."""

    def reglas_evaluadas(self) -> list[str]:
        """Las reglas que el motor evalúa (RN-06)."""


def _como_dict(hallazgo: object) -> dict:
    if isinstance(hallazgo, Mapping):
        return dict(hallazgo)
    if hasattr(hallazgo, "model_dump"):
        return hallazgo.model_dump()
    if dataclasses.is_dataclass(hallazgo) and not isinstance(hallazgo, type):
        return dataclasses.asdict(hallazgo)
    nombre = type(hallazgo).__name__
    raise TypeError(f"El motor devolvió algo que no es un hallazgo: {nombre}")


class MotorReal:
    """Adapta el módulo app.motor de Sergio a la interfaz Motor."""

    def __init__(
        self,
        analizar: Callable[[list[dict]], list],
        reglas_evaluadas: Callable[[], list[str]],
        version: str,
    ):
        self._analizar = analizar
        self._reglas = reglas_evaluadas
        self.version = version

    def analizar(self, archivos: list[dict]) -> list[dict]:
        return [_como_dict(h) for h in self._analizar(archivos)]

    def reglas_evaluadas(self) -> list[str]:
        return list(self._reglas())


def construir_motor(modulo: object) -> MotorReal:
    """Necesita analizar(archivos), reglas_evaluadas() y VERSION_MOTOR en el módulo."""
    return MotorReal(modulo.analizar, modulo.reglas_evaluadas, modulo.VERSION_MOTOR)


def get_motor() -> Motor:
    """Dependencia de FastAPI. Si el motor no está, 503: nunca se inventan hallazgos.

    Con SENTINELS_MOTOR=provisional se usa el motor provisional (solo desarrollo local).
    """
    if os.environ.get("SENTINELS_MOTOR") == "provisional":
        registro.warning("Se usa el motor provisional; no es el motor de producción")
        return construir_motor(motor_provisional)
    try:
        return construir_motor(importlib.import_module("app.motor"))
    except (ImportError, AttributeError) as error:
        registro.error("No se pudo cargar el motor: %s", type(error).__name__)
        raise HTTPException(503, MENSAJE_MOTOR_NO_DISPONIBLE) from error


def ejecutar_analisis(motor: Motor, archivos: list[dict]) -> dict:
    """Corre el motor y devuelve los hallazgos validados con sus conteos.

    Los ids se asignan aquí (h-1, h-2…), en orden de archivo, línea y regla, para que sean únicos
    dentro del análisis y estables entre corridas.
    """
    entrada = [{"ruta": a["ruta"], "contenido": a["contenido"]} for a in archivos]
    crudos = motor.analizar(entrada)
    ordenados = sorted(
        crudos,
        key=lambda h: (
            str(h.get("archivo")),
            h.get("linea") if isinstance(h.get("linea"), int) else 0,
            str(h.get("regla")),
        ),
    )
    hallazgos = []
    for numero, crudo in enumerate(ordenados, start=1):
        hallazgo = dict(crudo, id=f"h-{numero}")
        try:
            validar_hallazgo(hallazgo)
        except HallazgoInvalido as error:
            registro.error("Hallazgo inválido del motor: %s", error.motivos[:3])
            raise HTTPException(500, MENSAJE_HALLAZGO_INVALIDO) from error
        hallazgos.append(hallazgo)

    por_severidad = dict.fromkeys(SEVERIDADES, 0)
    for hallazgo in hallazgos:
        por_severidad[hallazgo["severidad"]] += 1
    por_regla = dict(sorted(Counter(h["regla"] for h in hallazgos).items()))
    return {
        "version_motor": motor.version,
        "total": len(hallazgos),
        "por_severidad": por_severidad,
        "por_regla": por_regla,
        "reglas_evaluadas": sorted(set(motor.reglas_evaluadas())),
        "hallazgos": hallazgos,
    }
