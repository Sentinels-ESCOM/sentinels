"""Ruta POST /proyectos/{id}/reglas/probar (SP6-A25, contrato v0.5).

«Probar una regla ahora»: el usuario escribe una regla de negocio y el modelo señala líneas que
coinciden. Mismo orden que rutas/resumen.py (SP6-A06): 422 por el texto antes que nada → proyecto
visible → candado (403/429) → preparar (enmascarar) → un `ejecutar_con_candado`. Las coincidencias
no se guardan como hallazgos ni cambian los conteos del tablero: esta ruta no escribe en la base
(salvo la consulta de la cuota, que la registra el candado).
"""

import logging
from functools import partial
from typing import Annotated, Any

from anyio import to_thread
from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_del_candado, error_http
from app.ia.candado import CandadoConsultas, Consumo, proveedor_configurado
from app.ia.enmascarar import EnmascaradoFallo
from app.ia.provider import ProviderUnavailableError
from app.ia.regla_ahora import (
    ReglaRechazada,
    ResultadoRegla,
    motivo_regla_invalida,
    motivo_sin_archivos,
    preparar,
    presupuesto_entrada_desde_entorno,
    probar_regla,
)
from app.rutas.explicacion import (
    MENSAJE_NO_ENCONTRADO,
    MENSAJE_PROVEEDOR_CAIDO,
    MENSAJES_DEL_CANDADO,
    _validar_id,
    candado_de_la_sesion,
    proveedor_de_ia,
)
from app.rutas.resumen import MENSAJE_ENMASCARADO
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

registro_log = logging.getLogger(__name__)

router = APIRouter(prefix="/proyectos", tags=["reglas"])

MENSAJE_RESPUESTA_RECHAZADA = (
    "La IA devolvió una respuesta que no se pudo validar y se descartó; los hallazgos del análisis no cambian."
)


class ReglaEntrada(BaseModel):
    regla: str


class Coincidencia(BaseModel):
    archivo: str
    linea: int
    razon: str


class ReglaRespuesta(BaseModel):
    """Contrato v0.6 (regla-ahora.schema.json). La marca [IA] la pinta la pantalla, no es un campo.

    `archivos_revisados`: archivos analizables que se mandaron al modelo. `archivos_omitidos`: los
    analizables que no se mandaron (no cupieron en REGLA_MAX_TOKENS_ENTRADA o su numeración de líneas
    no se podía conservar al enmascarar). Así la pantalla puede decir «se revisaron N de M».
    """

    coincidencias: list[Coincidencia]
    modelo: str
    version: str
    tokens: dict[str, Any]
    archivos_revisados: int
    archivos_omitidos: int


def _medir_consumo(resultado: ResultadoRegla) -> Consumo:
    tokens = resultado.respuesta["tokens"]
    return Consumo(
        tokens_entrada=tokens.get("promptTokenCount"),
        tokens_salida=tokens.get("candidatesTokenCount"),
        costo_estimado=0.0,
        resultado="completada",
    )


@router.post(
    "/{id}/reglas/probar",
    response_model=ReglaRespuesta,
    responses={
        403: {"description": "Sin aceptación de envío al proveedor (RN-09)"},
        404: {"description": "Proyecto no encontrado (RN-05)"},
        422: {"description": "Regla vacía o de más de 300 caracteres, o ningún archivo que revisar"},
        429: {"description": "Cuota diaria agotada (RN-04)"},
        503: {"description": "Proveedor caído o respuesta inválida (RNF-12)"},
    },
)
async def probar_regla_ahora(
    id: str,
    entrada: ReglaEntrada,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    candado: Annotated[CandadoConsultas, Depends(candado_de_la_sesion)],
    x_modelo_preferido: Annotated[str | None, Header(alias="X-Modelo-Preferido")] = None,
) -> ReglaRespuesta:
    proyecto_id = _validar_id(id)

    # 0. El texto, antes del candado: 0 consultas y 0 llamadas.
    motivo = motivo_regla_invalida(entrada.regla)
    if motivo is not None:
        raise error_http(422, "entrada_invalida", motivo)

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

    # 3. Archivos analizables, enmascarados y dentro del presupuesto.
    try:
        archivos = await to_thread.run_sync(
            partial(supabase.archivos_analizables, sesion.token, proyecto_id)
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    try:
        preparada = preparar(entrada.regla, archivos, presupuesto_entrada_desde_entorno())
    except EnmascaradoFallo as error:
        raise error_http(503, "error_interno", MENSAJE_ENMASCARADO) from error
    if preparada.omitidos:
        registro_log.info(
            "Probar una regla: sin revisar por presupuesto de entrada: %s", ", ".join(preparada.omitidos)
        )

    # 3.1 Sin archivos que revisar no se llama al modelo ni se gasta cuota (P3.1): 422.
    motivo_archivos = motivo_sin_archivos(preparada)
    if motivo_archivos is not None:
        raise error_http(422, "entrada_invalida", motivo_archivos)

    try:
        proveedor = proveedor_de_ia(override=x_modelo_preferido)
    except TypeError:
        proveedor = proveedor_de_ia()

    # 4. Una sola consulta del candado.
    try:
        resultado = await candado.ejecutar_con_candado(
            sesion.usuario_id,
            proyecto_id,
            lambda: probar_regla(proveedor, preparada),
            proveedor=getattr(proveedor, "name", None) or proveedor_configurado(),
            modelo=proveedor.model,
            medir_consumo=_medir_consumo,
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    except ReglaRechazada as error:
        registro_log.warning("Probar una regla: respuesta rechazada (%s)", error.motivo)
        raise error_http(503, "ia_no_responde", MENSAJE_RESPUESTA_RECHAZADA) from error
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
        "Probar una regla: %d archivos enviados, %d sin revisar por presupuesto, %d coincidencias descartadas",
        valor.enviados, len(valor.omitidos), valor.descartadas,
    )
    return ReglaRespuesta(
        **valor.respuesta,
        archivos_revisados=valor.enviados,
        archivos_omitidos=len(valor.omitidos),
    )
