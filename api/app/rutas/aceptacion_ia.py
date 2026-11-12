"""GET, POST y DELETE /proyectos/{id}/aceptacion-ia (SP3-A08.3, RN-09).

El usuario acepta, por proyecto, que su código se envíe al proveedor del modelo después de ver
cuál es y qué hace con los datos. Proyecto ajeno o inexistente → 404 (no se confirma que exista).
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_http
from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR, proveedor_configurado
from app.ia.repositorio_supabase import aceptacion_que_vale
from app.supabase import AceptacionDuplicadaError, ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["ia"])

MENSAJE_NO_ENCONTRADO = "No encontramos ese proyecto."
MENSAJE_PROVEEDOR_SIN_TEXTO = (
    "El proveedor del modelo configurado en el servidor no está disponible; "
    "no se registró la aceptación."
)


class AceptacionIa(BaseModel):
    """Esquema AceptacionIa de toribio-api-v0-2.yaml."""

    vigente: bool
    proveedor: str | None = None
    uso_de_datos: str | None = None
    otorgada_en: str | None = None


def _validar_id(proyecto_id: str) -> str:
    # Los proyectos usan uuid; con otro formato PostgREST responde 400 y se vería como 503.
    try:
        return str(UUID(proyecto_id))
    except ValueError:
        raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO) from None


def _sin_aceptacion(proveedor: str) -> AceptacionIa:
    """Lo que se mostraría al aceptar: el proveedor vigente y su uso de datos."""
    return AceptacionIa(
        vigente=False,
        proveedor=proveedor,
        uso_de_datos=USO_DE_DATOS_POR_PROVEEDOR.get(proveedor),
        otorgada_en=None,
    )


def _desde_fila(fila: dict) -> AceptacionIa:
    return AceptacionIa(
        vigente=True,
        proveedor=fila["proveedor"],
        uso_de_datos=fila["uso_de_datos"],
        otorgada_en=fila["otorgada_en"],
    )


@router.get("/{proyecto_id}/aceptacion-ia", response_model=AceptacionIa)
def ver_aceptacion_ia(
    proyecto_id: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> AceptacionIa:
    proyecto_id = _validar_id(proyecto_id)
    proveedor = proveedor_configurado()
    try:
        fila = supabase.aceptacion_vigente(sesion.token, proyecto_id)
        if aceptacion_que_vale(fila, sesion.usuario_id, proveedor) is not None:
            return _desde_fila(fila)
        if not supabase.proyecto_visible(sesion.token, proyecto_id):
            raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    return _sin_aceptacion(proveedor)


@router.post(
    "/{proyecto_id}/aceptacion-ia",
    response_model=AceptacionIa,
    status_code=201,
    responses={200: {"description": "Ya había una aceptación vigente; se devuelve la misma."}},
)
def otorgar_aceptacion_ia(
    proyecto_id: str,
    response: Response,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> AceptacionIa:
    proyecto_id = _validar_id(proyecto_id)
    proveedor = proveedor_configurado()
    uso_de_datos = USO_DE_DATOS_POR_PROVEEDOR.get(proveedor)
    if uso_de_datos is None:
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_SIN_TEXTO)
    try:
        fila = supabase.aceptacion_vigente(sesion.token, proyecto_id)
        if aceptacion_que_vale(fila, sesion.usuario_id, proveedor) is not None:
            response.status_code = 200
            return _desde_fila(fila)
        if fila is not None:
            # Vigente pero para otro proveedor (CU-09 C): se cierra antes de crear la nueva,
            # porque la base admite una sola vigente por proyecto.
            supabase.revocar_aceptacion(sesion.token, proyecto_id)
        try:
            nueva = supabase.otorgar_aceptacion(
                sesion.token, sesion.usuario_id, proyecto_id, proveedor, uso_de_datos
            )
        except AceptacionDuplicadaError:
            # Otra petición la creó al mismo tiempo: se devuelve esa.
            otra = supabase.aceptacion_vigente(sesion.token, proyecto_id)
            if aceptacion_que_vale(otra, sesion.usuario_id, proveedor) is None:
                raise
            response.status_code = 200
            return _desde_fila(otra)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    if nueva is None:
        raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO)
    return _desde_fila(nueva)


@router.delete("/{proyecto_id}/aceptacion-ia", status_code=204)
def retirar_aceptacion_ia(
    proyecto_id: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> Response:
    proyecto_id = _validar_id(proyecto_id)
    try:
        revocadas = supabase.revocar_aceptacion(sesion.token, proyecto_id)
        if revocadas == 0 and not supabase.proyecto_visible(sesion.token, proyecto_id):
            raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    return Response(status_code=204)
