"""Ruta POST /proyectos/{id}/analisis/{aid}/resumen (SP6-A06, RF-34, contrato v0.5).

Resume el diagnóstico y prioriza hasta 5 hallazgos con un agente de solo lectura (app/ia/agente.py).
Sigue el patrón de rutas/explicacion.py: proyecto visible → candado (403/429) antes de preparar
nada → armar → un solo `ejecutar_con_candado` para todo el recorrido del agente (una petición de
resumen = una consulta de la cuota; los pasos internos no reservan más). Nada se guarda en la base.
"""

import logging
from functools import partial
from typing import Annotated, Any
from uuid import UUID

from anyio import to_thread
from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_del_candado, error_http
from app.ia.agente import (
    AgenteDiagnostico,
    AgenteSinResumen,
    ResultadoAgente,
    ResumenRechazado,
    max_pasos_desde_entorno,
)
from app.ia.candado import CandadoConsultas, Consumo, proveedor_configurado
from app.ia.contracts import ContextItem
from app.ia.enmascarar import EnmascaradoFallo
from app.ia.factory import environment_setting
from app.ia.provider import ProviderUnavailableError
from app.rutas.explicacion import (
    MENSAJE_NO_ENCONTRADO,
    MENSAJE_PROVEEDOR_CAIDO,
    MENSAJES_DEL_CANDADO,
    _extraer_elementos_de_texto,
    _validar_id,
    candado_de_la_sesion,
    proveedor_de_ia,
)
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

registro_log = logging.getLogger(__name__)

router = APIRouter(prefix="/proyectos", tags=["resumen"])

MENSAJE_ANALISIS_NO_ENCONTRADO = "No encontramos ese análisis."
MENSAJE_SIN_RESUMEN = (
    "La IA no terminó el resumen dentro del límite de pasos; el diagnóstico estático sigue disponible."
)
MENSAJE_RESUMEN_RECHAZADO = (
    "La IA devolvió un resumen que no se pudo validar y se descartó; el diagnóstico estático sigue disponible."
)
MENSAJE_ENMASCARADO = (
    "No se pudo revisar el código en busca de secretos; no se envió nada al proveedor."
)


class Prioridad(BaseModel):
    hallazgo_id: str
    razon: str


class ResumenRespuesta(BaseModel):
    """Contrato v0.5 (resumen.schema.json): exactamente estos cinco campos."""

    resumen: str
    prioridad: list[Prioridad]
    modelo: str
    version: str
    tokens: dict[str, Any]


def _medir_consumo(resultado: ResultadoAgente) -> Consumo:
    return Consumo(
        tokens_entrada=resultado.tokens.get("promptTokenCount"),
        tokens_salida=resultado.tokens.get("candidatesTokenCount"),
        costo_estimado=0.0,
        resultado="completada",
    )


@router.post(
    "/{id}/analisis/{aid}/resumen",
    response_model=ResumenRespuesta,
    responses={
        403: {"description": "Sin aceptación de envío al proveedor (RN-09)"},
        404: {"description": "Proyecto o análisis no encontrado (RN-05)"},
        429: {"description": "Cuota diaria agotada (RN-04)"},
        503: {"description": "Proveedor caído, tope del agente o resumen inválido (RNF-05, RNF-12)"},
    },
)
async def resumir_analisis(
    id: str,
    aid: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    candado: Annotated[CandadoConsultas, Depends(candado_de_la_sesion)],
    x_modelo_preferido: Annotated[str | None, Header(alias="X-Modelo-Preferido")] = None,
) -> ResumenRespuesta:
    proyecto_id = _validar_id(id)
    try:
        analisis_id = str(UUID(aid))
    except ValueError:
        raise error_http(404, "no_encontrado", MENSAJE_ANALISIS_NO_ENCONTRADO) from None

    # 1. Proyecto visible para la sesión (RN-05)
    try:
        visible = await to_thread.run_sync(
            partial(supabase.proyecto_visible, sesion.token, proyecto_id)
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    if not visible:
        raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO)

    # 2. Candado antes de preparar nada (RN-09, RN-04)
    try:
        verificacion = await candado.verificar_consulta(sesion.usuario_id, proyecto_id)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    if not verificacion.permitido:
        raise error_del_candado(verificacion, MENSAJES_DEL_CANDADO)

    # 3. Lo que las herramientas pueden leer: hallazgos del análisis {aid} de ESTE proyecto y el
    #    contexto aceptado. Los archivos se leen bajo demanda (leer_fragmento).
    try:
        hallazgos = await to_thread.run_sync(
            partial(supabase.hallazgos_de_analisis, sesion.token, proyecto_id, analisis_id)
        )
        if hallazgos is None:
            raise error_http(404, "no_encontrado", MENSAJE_ANALISIS_NO_ENCONTRADO)
        ctx_fila = await to_thread.run_sync(
            partial(supabase.leer_contexto, sesion.token, proyecto_id)
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    contexto: list[ContextItem] = (
        _extraer_elementos_de_texto(ctx_fila["texto"]) if ctx_fila and ctx_fila.get("texto") else []
    )

    async def leer_archivo(ruta: str) -> str | None:
        fila = await to_thread.run_sync(
            partial(supabase.leer_archivo, sesion.token, proyecto_id, ruta)
        )
        contenido = fila.get("contenido") if fila else None
        return contenido if isinstance(contenido, str) else None

    try:
        proveedor = proveedor_de_ia(override=x_modelo_preferido)
    except TypeError:
        proveedor = proveedor_de_ia()
    try:
        max_tokens = int(
            environment_setting("LLM_MAX_TOKENS_POR_ANALISIS", "LLM_MAX_TOKENS_PER_ANALYSIS", "5120")
        )
    except ValueError:
        max_tokens = 5120

    try:
        agente = AgenteDiagnostico(
            proveedor=proveedor,
            analisis_id=analisis_id,
            proyecto_id=proyecto_id,
            hallazgos=hallazgos,
            contexto=contexto,
            leer_archivo=leer_archivo,
            max_pasos=max_pasos_desde_entorno(),
            max_tokens=max(0, max_tokens),
        )
    except EnmascaradoFallo as error:
        raise error_http(503, "error_interno", MENSAJE_ENMASCARADO) from error

    # 4. Todo el recorrido dentro de UNA consulta del candado.
    try:
        resultado = await candado.ejecutar_con_candado(
            sesion.usuario_id,
            proyecto_id,
            agente.ejecutar,
            proveedor=getattr(proveedor, "name", None) or proveedor_configurado(),
            modelo=proveedor.model,
            medir_consumo=_medir_consumo,
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    except EnmascaradoFallo as error:
        raise error_http(503, "error_interno", MENSAJE_ENMASCARADO) from error
    except AgenteSinResumen as error:
        registro_log.warning(
            "Agente de diagnóstico sin resumen (%s) tras %d pasos; herramientas rechazadas: %d",
            error.motivo, error.pasos, len(agente.herramientas_rechazadas),
        )
        raise error_http(503, "ia_no_responde", MENSAJE_SIN_RESUMEN) from error
    except ResumenRechazado as error:
        registro_log.warning("Agente de diagnóstico: resumen rechazado (%s)", error.motivo)
        raise error_http(503, "ia_no_responde", MENSAJE_RESUMEN_RECHAZADO) from error
    except TimeoutError as error:
        raise error_http(503, "tiempo_agotado", MENSAJE_PROVEEDOR_CAIDO) from error
    except (ProviderUnavailableError, ValueError) as error:
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO) from error

    if not resultado.permitido:
        raise error_del_candado(resultado.verificacion, MENSAJES_DEL_CANDADO)

    valor = resultado.valor
    if valor is None:
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO)
    registro_log.info(
        "Agente de diagnóstico: %d pasos, %d herramientas rechazadas",
        valor.pasos, len(valor.herramientas_rechazadas),
    )
    return ResumenRespuesta(**valor.respuesta)
