"""POST /proyectos/{id}/contexto/procesar (SP3-A07.3, RF-32).

Lee el contexto guardado del proyecto, pasa por el candado de consultas (RN-09 sin aceptación → 403;
RN-04 sin cuota → 429), consulta al modelo por la capa de proveedor, valida la respuesta contra
contexto.schema.json y descarta los elementos cuya frase de origen no está en el texto.
Si el proveedor no responde → 503 y el resto del servicio sigue funcionando (RNF-12).

Antes del modelo (SP5-A07, PA-019.3): al proveedor va una copia del contexto con los secretos
enmascarados (`detector_por_omision`); el contexto guardado no cambia. Las frases de origen se
comprueban contra esa copia, que es lo que el modelo leyó. Si el detector falla → 503, sin consultar
al modelo ni gastar cuota.
"""

from functools import partial
from typing import Annotated
from uuid import UUID

from anyio import to_thread
from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_del_candado, error_http
from app.ia.candado import (
    CandadoConsultas,
    cuota_diaria_desde_entorno,
    tope_fallidas_desde_entorno,
)
from app.ia.contexto import (
    MAX_CARACTERES_CONTEXTO,
    depurar_por_frase_origen,
    procesar_contexto,
)
from app.ia.contracts import ResponseValidationError
from app.ia.enmascarar import EnmascaradoFallo, detector_por_omision, enmascarar
from app.ia.factory import provider_from_environment
from app.ia.provider import LlmProvider, ProviderUnavailableError
from app.ia.repositorio_supabase import RepositorioConsultasSupabase, repositorio_de_la_sesion
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["ia"])

MENSAJE_NO_ENCONTRADO = "No encontramos ese proyecto."
MENSAJE_SIN_ACEPTACION = "Para usar la IA primero acepta el envío al proveedor."
MENSAJE_CUOTA_AGOTADA = "Llegaste al límite de hoy; intenta mañana."
MENSAJE_SIN_CONTEXTO = "Primero guarda el contexto del proyecto."
MENSAJE_CONTEXTO_LARGO = (
    f"El contexto supera los {MAX_CARACTERES_CONTEXTO:,} caracteres permitidos.".replace(",", " ")
)
MENSAJE_RESPUESTA_NO_UTIL = (
    "El modelo devolvió una respuesta que no se pudo usar; intenta de nuevo más tarde."
)
MENSAJE_SIN_REVISAR = (
    "No se pudo revisar el contexto en busca de secretos; no se envió nada al modelo."
)

MENSAJES_DEL_CANDADO = {403: MENSAJE_SIN_ACEPTACION, 429: MENSAJE_CUOTA_AGOTADA}


class ElementoContextoSalida(BaseModel):
    id: str
    tipo: str
    texto: str
    frase_origen: str


class ContextoProcesado(BaseModel):
    elementos: list[ElementoContextoSalida]
    advertencias: list[str]


def _validar_id(proyecto_id: str) -> str:
    try:
        return str(UUID(proyecto_id))
    except ValueError:
        raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO) from None


def proveedor_de_ia(
    x_modelo_preferido: Annotated[str | None, Header(alias="X-Modelo-Preferido")] = None,
) -> LlmProvider:
    """El proveedor configurado en el servidor (LLM_PROVEEDOR) o el solicitado por cabecera. Sin llave o inválido → 503."""
    try:
        if x_modelo_preferido:
            return provider_from_environment(provider_override=x_modelo_preferido)
        return provider_from_environment()
    except TypeError:
        return provider_from_environment()
    except (ProviderUnavailableError, ValueError) as error:
        raise error_http(503, "ia_no_responde", MENSAJE_SERVICIO_EXTERNO) from error


def candado_de_la_sesion(
    repositorio: Annotated[RepositorioConsultasSupabase, Depends(repositorio_de_la_sesion)],
) -> CandadoConsultas:
    return CandadoConsultas(
        repositorio, cuota_diaria_desde_entorno(), tope_fallidas=tope_fallidas_desde_entorno()
    )


@router.post(
    "/{proyecto_id}/contexto/procesar",
    response_model=ContextoProcesado,
    responses={
        403: {"description": "El usuario no aceptó el envío al proveedor (RN-09)."},
        404: {"description": "El proyecto no existe o es de otro usuario."},
        422: {"description": "El proyecto no tiene contexto guardado o es demasiado largo."},
        429: {"description": "Se agotó la cuota diaria de consultas (RN-04)."},
        503: {"description": "El proveedor del modelo no respondió (RNF-12)."},
    },
)
async def procesar_contexto_del_proyecto(
    proyecto_id: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    candado: Annotated[CandadoConsultas, Depends(candado_de_la_sesion)],
    proveedor: Annotated[LlmProvider, Depends(proveedor_de_ia)],
) -> ContextoProcesado:
    proyecto_id = _validar_id(proyecto_id)
    try:
        visible = await to_thread.run_sync(
            partial(supabase.proyecto_visible, sesion.token, proyecto_id)
        )
        if not visible:
            raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO)
        contexto = await to_thread.run_sync(
            partial(supabase.contexto_guardado, sesion.token, proyecto_id)
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error

    if contexto is None or not contexto.strip():
        raise error_http(422, "entrada_invalida", MENSAJE_SIN_CONTEXTO)
    if len(contexto) > MAX_CARACTERES_CONTEXTO:
        raise error_http(422, "entrada_invalida", MENSAJE_CONTEXTO_LARGO)

    try:
        enviado, _ = enmascarar(contexto, detector_por_omision)
    except EnmascaradoFallo as error:
        raise error_http(503, "error_interno", MENSAJE_SIN_REVISAR) from error

    try:
        resultado = await candado.ejecutar_con_candado(
            sesion.usuario_id,
            proyecto_id,
            lambda: procesar_contexto(proveedor, enviado),
            proveedor=proveedor.name,
            modelo=proveedor.model,
        )
    except ProviderUnavailableError as error:
        raise error_http(503, "ia_no_responde", MENSAJE_SERVICIO_EXTERNO) from error
    except ResponseValidationError as error:
        raise error_http(503, "ia_no_responde", MENSAJE_RESPUESTA_NO_UTIL) from error
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error

    if not resultado.permitido:
        raise error_del_candado(resultado.verificacion, MENSAJES_DEL_CANDADO)

    depurado = depurar_por_frase_origen(resultado.valor, enviado)
    return ContextoProcesado(
        elementos=[ElementoContextoSalida(**e.to_mapping()) for e in depurado.elementos],
        advertencias=list(depurado.advertencias),
    )
