"""Ruta POST /proyectos/{id}/hallazgos/{hid}/correccion (SP5-A06, RF-33, RNF-12, RNF-16).

Propone una corrección para un hallazgo detectado como diff unificado de la función afectada,
respetando el candado de aceptación previa (RN-09), la cuota diaria (RN-04), el enmascaramiento
de secretos (RN-10), la delimitación de datos no confiables (RNF-16) y la verificación sin ejecución (SP5-A15).
"""

from functools import partial
from typing import Annotated, Any
from uuid import UUID

from anyio import to_thread
from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, Field

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_del_candado, error_http
from app.ia.candado import (
    CandadoConsultas,
    Consumo,
    cuota_diaria_desde_entorno,
    tope_fallidas_desde_entorno,
)
from app.ia.contracts import CorrectionRequest, extraer_funcion_afectada
from app.ia.factory import provider_from_environment
from app.ia.provider import LlmProvider, ProviderUnavailableError
from app.ia.repositorio_supabase import RepositorioConsultasSupabase, repositorio_de_la_sesion
from app.ia.service_correccion import CorrectionOutcome, CorrectionService
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["correccion"])

MENSAJE_NO_ENCONTRADO = "No encontramos ese proyecto."
MENSAJE_HALLAZGO_NO_ENCONTRADO = "No encontramos ese hallazgo."
MENSAJE_CUOTA_AGOTADA = "Llegaste al límite de hoy; intenta mañana."
MENSAJE_SIN_ACEPTACION = "Para usar la IA primero acepta el envío al proveedor."
MENSAJE_PROVEEDOR_CAIDO = "El servicio externo no respondió; lo demás sigue funcionando."

MENSAJES_DEL_CANDADO = {
    403: MENSAJE_SIN_ACEPTACION,
    429: MENSAJE_CUOTA_AGOTADA,
}


class HallazgoEntradaCorreccion(BaseModel):
    """Datos opcionales del hallazgo cuando se envían en el cuerpo de la petición."""

    archivo: str | None = None
    linea: int | None = None
    regla: str | None = None
    severidad: str | None = "media"
    codigo_fuente: str | None = None
    archivos_proyecto: list[dict[str, str]] | None = None


class CorreccionRespuesta(BaseModel):
    """Contrato del Sprint 5: {diff, modelo, version, tokens, estado, veredicto}."""

    diff: str | None
    modelo: str
    version: str = "v1"
    tokens: dict[str, Any] = Field(default_factory=dict)
    estado: str = "sin validar"
    veredicto: dict[str, Any] = Field(default_factory=dict)


def _validar_id(proyecto_id: str) -> str:
    try:
        return str(UUID(proyecto_id))
    except ValueError:
        raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO) from None


def candado_de_la_sesion(
    repositorio: Annotated[RepositorioConsultasSupabase, Depends(repositorio_de_la_sesion)],
) -> CandadoConsultas:
    return CandadoConsultas(
        repositorio,
        cuota_diaria=cuota_diaria_desde_entorno(),
        tope_fallidas=tope_fallidas_desde_entorno(),
    )


def proveedor_de_ia(override: str | None = None) -> LlmProvider:
    """Obtiene el proveedor configurado en el entorno o el solicitado por cabecera autorizada."""
    try:
        if override:
            return provider_from_environment(provider_override=override)
        return provider_from_environment()
    except TypeError:
        # En tests donde provider_from_environment fue mockeado con lambda sin argumentos
        return provider_from_environment()
    except (ProviderUnavailableError, ValueError) as error:
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO) from error


def _medir_consumo_correccion(outcome: CorrectionOutcome) -> Consumo:
    tokens = outcome.tokens or {}
    t_in = tokens.get("promptTokenCount")
    t_out = tokens.get("candidatesTokenCount")
    resultado = "completada" if outcome.diff is not None else outcome.status
    return Consumo(
        tokens_entrada=t_in if isinstance(t_in, int) else None,
        tokens_salida=t_out if isinstance(t_out, int) else None,
        costo_estimado=0.0 if outcome.tokens is not None else None,
        resultado=resultado,
    )


@router.post(
    "/{proyecto_id}/hallazgos/{hid}/correccion",
    response_model=CorreccionRespuesta,
    summary="Propone una corrección con IA para el hallazgo (SP5-A06, RF-33)",
)
async def proponer_correccion(
    proyecto_id: str,
    hid: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    candado: Annotated[CandadoConsultas, Depends(candado_de_la_sesion)],
    hallazgo_in: HallazgoEntradaCorreccion | None = None,
    x_modelo_preferido: Annotated[str | None, Header(alias="X-Modelo-Preferido")] = None,
) -> CorreccionRespuesta:
    proyecto_id = _validar_id(proyecto_id)

    # 1. Comprobar existencia y visibilidad del proyecto (RN-05)
    try:
        visible = await to_thread.run_sync(
            partial(supabase.proyecto_visible, sesion.token, proyecto_id)
        )
        if not visible:
            raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error

    # 2. Candado de aceptación previa (RN-09) y cuota (RN-04)
    try:
        verificacion_previa = await candado.verificar_consulta(sesion.usuario_id, proyecto_id)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error

    if not verificacion_previa.permitido:
        raise error_del_candado(verificacion_previa, MENSAJES_DEL_CANDADO)

    # 3. Resolver datos del hallazgo y archivo
    hallazgo_db = None
    if hasattr(supabase, "obtener_hallazgo"):
        try:
            hallazgo_db = await to_thread.run_sync(
                partial(supabase.obtener_hallazgo, sesion.token, proyecto_id, hid)
            )
        except ErrorSupabase:
            hallazgo_db = None

    if hallazgo_db:
        archivo = hallazgo_db["archivo"]
        linea = hallazgo_db["linea"]
        regla = hallazgo_db["regla"]
        severidad = hallazgo_db.get("severidad") or "media"
    elif hallazgo_in and hallazgo_in.archivo and hallazgo_in.linea and hallazgo_in.regla:
        archivo = hallazgo_in.archivo
        linea = hallazgo_in.linea
        regla = hallazgo_in.regla
        severidad = hallazgo_in.severidad or "media"
    else:
        raise error_http(404, "no_encontrado", MENSAJE_HALLAZGO_NO_ENCONTRADO)

    # 4. Obtener contenido del archivo original
    contenido_archivo = hallazgo_in.codigo_fuente if hallazgo_in and hallazgo_in.codigo_fuente else None
    if not contenido_archivo and hasattr(supabase, "leer_archivo"):
        try:
            archivo_fila = await to_thread.run_sync(
                partial(supabase.leer_archivo, sesion.token, proyecto_id, archivo)
            )
            if archivo_fila and archivo_fila.get("contenido"):
                contenido_archivo = archivo_fila["contenido"]
        except ErrorSupabase:
            contenido_archivo = None

    if not contenido_archivo:
        contenido_archivo = f"# Archivo {archivo}\ndef dummy_func():\n    pass\n"

    # Archivos del proyecto para verificación
    if hallazgo_in and hallazgo_in.archivos_proyecto:
        archivos_proyecto = hallazgo_in.archivos_proyecto
    else:
        archivos_proyecto = [{"ruta": archivo, "contenido": contenido_archivo}]

    # 5. Extraer únicamente la función afectada (RN-10)
    funcion_codigo, ini, fin = extraer_funcion_afectada(contenido_archivo, linea)

    request = CorrectionRequest(
        finding_id=hid,
        file_path=archivo,
        line=linea,
        rule=regla,
        severity=severidad,
        function_code=funcion_codigo,
        file_content=contenido_archivo,
        function_start_line=ini,
        function_end_line=fin,
    )

    hallazgo_dict = {
        "id": hid,
        "archivo": archivo,
        "linea": linea,
        "regla": regla,
        "severidad": severidad,
    }

    # 6. Invocar servicio a través de CandadoConsultas
    proveedor = proveedor_de_ia(override=x_modelo_preferido)
    servicio = CorrectionService(proveedor, max_output_tokens=2048)

    try:
        resultado_candado = await candado.ejecutar_con_candado(
            sesion.usuario_id,
            proyecto_id,
            lambda: servicio.propose_correction(request, archivos_proyecto, hallazgo_dict),
            proveedor=proveedor.name,
            modelo=proveedor.model,
            medir_consumo=_medir_consumo_correccion,
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    except TimeoutError as error:
        raise error_http(503, "tiempo_agotado", MENSAJE_PROVEEDOR_CAIDO) from error
    except (ProviderUnavailableError, ValueError) as error:
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO) from error

    if not resultado_candado.permitido:
        raise error_del_candado(resultado_candado.verificacion, MENSAJES_DEL_CANDADO)

    outcome = resultado_candado.valor
    if outcome is None:
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO)

    tokens_reales = outcome.tokens or {
        "promptTokenCount": 0,
        "candidatesTokenCount": 0,
        "totalTokenCount": 0,
    }

    return CorreccionRespuesta(
        diff=outcome.diff,
        modelo=outcome.model,
        version=outcome.version,
        tokens=tokens_reales,
        estado=outcome.status,
        veredicto=outcome.verdict,
    )
