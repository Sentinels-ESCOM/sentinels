"""POST /proyectos/{id}/analisis y GET /proyectos/{id}/analisis/ultimo (SP4-A19.3)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.analisis_repo import RepositorioAnalisis, get_repositorio_analisis
from app.auth import Sesion, sesion_actual
from app.deps import proyecto_propio
from app.modelos_analisis import AnalisisUltimo, ResumenAnalisis
from app.servicio_analisis import Motor, ejecutar_analisis, get_motor

router = APIRouter(prefix="/proyectos", tags=["analisis"])

MENSAJE_SIN_ARCHIVOS = "Este proyecto no tiene archivos para analizar."
MENSAJE_SIN_ANALISIS = "Este proyecto todavía no se ha analizado."


def _resumen(fila: dict) -> dict:
    return {
        "analisis_id": str(fila["id"]),
        "total": fila["total"],
        "por_severidad": fila["por_severidad"],
        "por_regla": fila["por_regla"],
        "reglas_evaluadas": fila["reglas_evaluadas"],
        "version_motor": fila["version_motor"],
        "creado_en": str(fila["created_at"]),
    }


@router.post("/{id}/analisis", status_code=201, response_model=ResumenAnalisis)
def lanzar_analisis(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    repo: Annotated[RepositorioAnalisis, Depends(get_repositorio_analisis)],
    motor: Annotated[Motor, Depends(get_motor)],
) -> ResumenAnalisis:
    """Analiza los archivos .py guardados del proyecto y guarda el resultado."""
    archivos = repo.archivos_analizables(sesion.token, proyecto_id)
    if not archivos:
        raise HTTPException(422, MENSAJE_SIN_ARCHIVOS)
    resultado = ejecutar_analisis(motor, archivos)
    fila = repo.guardar_analisis(sesion.token, sesion.usuario_id, proyecto_id, resultado)
    return ResumenAnalisis(**_resumen(dict(resultado, **fila)))


@router.get("/{id}/analisis/ultimo", response_model=AnalisisUltimo)
def ultimo_analisis(
    proyecto_id: Annotated[str, Depends(proyecto_propio)],
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    repo: Annotated[RepositorioAnalisis, Depends(get_repositorio_analisis)],
) -> AnalisisUltimo:
    fila = repo.ultimo_analisis(sesion.token, proyecto_id)
    if fila is None:
        raise HTTPException(404, MENSAJE_SIN_ANALISIS)
    return AnalisisUltimo(**_resumen(fila), hallazgos=fila["hallazgos"])
