"""Análisis de buenas prácticas y su último resultado (SP4-A19.3, RF-07…RF-12, RF-25, RN-06).

Escrito en la S016 sobre el contrato v0.3 de Jess (`docs/insumos/sprint-04/toribio-api-v0-3.yaml`).
El motor LEE el código como texto (`ast.parse` y `ruff` por stdin): nada del proyecto analizado
se importa, evalúa ni ejecuta en este proceso (RNF-01).
"""

from collections import Counter
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app import configuracion
from app.auth import Sesion, sesion_actual
from app.deps import proyecto_propio
from app.errores import error_http
from app.esquemas_s9 import validar_reporte
from app.hallazgos import HallazgoInvalido, validar_hallazgo
from app.motor import REGLAS_EVALUADAS, VERSION_MOTOR, MotorNoDisponible, analizar
from app.supabase import ClienteSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["analisis"])

SEVERIDADES = ("crítica", "alta", "media", "baja")
MENSAJE_SIN_ANALIZABLES = "El proyecto no tiene archivos de Python para analizar."
MENSAJE_SIN_ANALISIS = "Este proyecto todavía no se ha analizado."
MENSAJE_MOTOR_NO_DISPONIBLE = "El motor de análisis no está disponible."


class ResumenAnalisis(BaseModel):
    analisis_id: str
    total: int
    por_severidad: dict[str, int]
    por_regla: dict[str, int]
    reglas_evaluadas: list[str]
    version_motor: str
    creado_en: str


class HallazgoGuardado(BaseModel):
    id: str
    archivo: str
    linea: int
    regla: str
    rf: str
    severidad: str
    mensaje: str
    instrumento: dict
    estado: str
    version_motor: str


class AnalisisUltimo(ResumenAnalisis):
    hallazgos: list[HallazgoGuardado]


def resumir(hallazgos: list[dict], reglas_evaluadas: list[str] | None = None) -> dict:
    """Conteos por severidad y por regla; los dos suman el total (criterio de RF-25)."""
    por_severidad = {s: 0 for s in SEVERIDADES}
    por_severidad.update(Counter(h["severidad"] for h in hallazgos))
    por_regla = dict(Counter(h["regla"] for h in hallazgos))
    return {
        "version_motor": VERSION_MOTOR,
        "total": len(hallazgos),
        "por_severidad": por_severidad,
        "por_regla": por_regla,
        "reglas_evaluadas": list(REGLAS_EVALUADAS if reglas_evaluadas is None else reglas_evaluadas),
    }


def quitar_reglas_apagadas(
    hallazgos: list[dict], apagadas: tuple[str, ...]
) -> tuple[list[dict], list[str]]:
    """SP9-A04 (RF-28): sin las reglas que apagó un administrador, ni en la lista ni en las evaluadas.

    RN-06: lo que no está en reglas_evaluadas no se evaluó; una regla apagada no se evaluó.
    """
    if not apagadas:
        return hallazgos, list(REGLAS_EVALUADAS)
    fuera = set(apagadas)
    return (
        [h for h in hallazgos if h["regla"] not in fuera],
        [r for r in REGLAS_EVALUADAS if r not in fuera],
    )


def _resumen(fila: dict) -> dict:
    return {
        "analisis_id": str(fila["id"]),
        "total": fila["total"],
        "por_severidad": fila["por_severidad"],
        "por_regla": fila["por_regla"],
        "reglas_evaluadas": fila["reglas_evaluadas"],
        "version_motor": fila["version_motor"],
        "creado_en": str(fila.get("created_at") or ""),
    }


@router.post("/{id}/analisis", response_model=ResumenAnalisis, status_code=201)
def lanzar_analisis(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ResumenAnalisis:
    archivos = supabase.archivos_analizables(sesion.token, proyecto_id)
    if not archivos:
        raise error_http(422, "entrada_invalida", MENSAJE_SIN_ANALIZABLES)
    try:
        hallazgos = analizar([{"ruta": a["ruta"], "contenido": a["contenido"]} for a in archivos])
    except MotorNoDisponible as error:
        raise error_http(503, "error_interno", MENSAJE_MOTOR_NO_DISPONIBLE) from error
    try:
        for h in hallazgos:
            validar_hallazgo(h)
    except HallazgoInvalido as error:
        raise error_http(503, "error_interno", MENSAJE_MOTOR_NO_DISPONIBLE) from error
    hallazgos, evaluadas = quitar_reglas_apagadas(
        hallazgos, configuracion.vigente().reglas_apagadas
    )
    resumen = resumir(hallazgos, evaluadas)
    fila = supabase.guardar_analisis(
        sesion.token, sesion.usuario_id, proyecto_id, resumen, hallazgos
    )
    return ResumenAnalisis(**_resumen({**resumen, **fila}))


@router.get("/{id}/analisis/ultimo", response_model=AnalisisUltimo)
def ultimo_analisis(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> AnalisisUltimo:
    fila = supabase.ultimo_analisis(sesion.token, proyecto_id)
    if fila is None:
        raise error_http(404, "no_encontrado", MENSAJE_SIN_ANALISIS)
    hallazgos = [dict(h, id=str(h["id"])) for h in fila.get("hallazgos", [])]
    return AnalisisUltimo(**_resumen(fila), hallazgos=hallazgos)


class ProyectoReporte(BaseModel):
    id: str
    nombre: str
    descripcion: str | None = None


class SeveridadConteos(BaseModel):
    crítica: int = 0
    alta: int = 0
    media: int = 0
    baja: int = 0


class ConteosReporte(BaseModel):
    total: int
    por_severidad: SeveridadConteos
    por_regla: dict[str, int] = {}


class ReporteRespuesta(BaseModel):
    analisis_id: str
    proyecto: ProyectoReporte
    fecha: str
    version_motor: str
    reglas_evaluadas: list[str]
    conteos: ConteosReporte
    hallazgos: list[HallazgoGuardado]


@router.get("/{id}/analisis/{aid}/reporte", response_model=ReporteRespuesta)
def obtener_reporte_analisis(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    aid: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> ReporteRespuesta:
    """Devuelve el reporte estructurado de un análisis en JSON cumpliendo reporte.schema.json (SP9-A02, RF-26)."""
    datos = supabase.obtener_analisis_reporte(sesion.token, proyecto_id, aid)
    if datos is None:
        raise error_http(404, "no_encontrado", "Análisis no encontrado.")
    validar_reporte(datos)
    return ReporteRespuesta(**datos)
