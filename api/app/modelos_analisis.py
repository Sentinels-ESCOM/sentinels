"""Modelos de salida del análisis (coinciden con toribio-api-v0-3.yaml, SP4-A19)."""

from pydantic import BaseModel


class Instrumento(BaseModel):
    nombre: str
    version: str


class HallazgoSalida(BaseModel):
    """Un hallazgo con el formato único de api/app/motor/hallazgo.schema.json (ADR-0004)."""

    id: str
    archivo: str
    linea: int
    regla: str
    rf: str
    severidad: str
    mensaje: str
    instrumento: Instrumento
    estado: str
    version_motor: str


class ResumenAnalisis(BaseModel):
    analisis_id: str
    total: int
    por_severidad: dict[str, int]
    por_regla: dict[str, int]
    reglas_evaluadas: list[str]
    version_motor: str
    creado_en: str


class AnalisisUltimo(ResumenAnalisis):
    hallazgos: list[HallazgoSalida]
