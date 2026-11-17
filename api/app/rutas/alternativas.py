"""Ruta POST /proyectos/{id}/hallazgos/{hid}/alternativas (SP7-A11, RF-35, contrato v0.7).

Propone hasta 3 alternativas de corrección para un hallazgo guardado. Orden fijo: id válido →
proyecto visible y hallazgo existente (404) → contenido del archivo (422, sin llamar al modelo ni
gastar cuota) → candado de aceptación (403) y cuota (429) → una sola llamada al proveedor dentro
de `ejecutar_con_candado` → respuesta validada con `validar_alternativas`. A diferencia de RF-33,
sin contenido del archivo no se inventa código para pedir la propuesta.
"""

import logging
from functools import partial
from typing import Annotated, Any

from anyio import to_thread
from fastapi import APIRouter, Depends, Header

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_del_candado, error_http
from app.esquemas_s7 import AlternativasInvalida
from app.ia.candado import CandadoConsultas, Consumo, proveedor_configurado
from app.ia.contracts import CorrectionRequest, extraer_funcion_afectada
from app.ia.provider import LlmProvider
from app.ia.service_alternativas import AlternativasOutcome, AlternativesService
from app.rutas.correccion import (
    MENSAJE_HALLAZGO_NO_ENCONTRADO,
    MENSAJE_NO_ENCONTRADO,
    MENSAJE_PROVEEDOR_CAIDO,
    MENSAJES_DEL_CANDADO,
    _validar_id,
    candado_de_la_sesion,
    proveedor_de_ia,
)
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["alternativas"])

registro_log = logging.getLogger(__name__)

MENSAJE_SIN_CONTENIDO = (
    "No encontramos el código del archivo de este hallazgo; vuelve a subir el proyecto."
)
MENSAJE_RESPUESTA_INVALIDA = (
    "El servicio externo respondió algo que no pudimos usar; lo demás sigue funcionando."
)


def _medir_consumo(outcome: AlternativasOutcome) -> Consumo:
    t_in = outcome.tokens.get("promptTokenCount")
    t_out = outcome.tokens.get("candidatesTokenCount")
    return Consumo(
        tokens_entrada=t_in if isinstance(t_in, int) else None,
        tokens_salida=t_out if isinstance(t_out, int) else None,
        costo_estimado=0.0,
        resultado="completada",
    )


@router.post(
    "/{proyecto_id}/hallazgos/{hid}/alternativas",
    summary="Propone hasta 3 alternativas de corrección para el hallazgo (SP7-A11, RF-35)",
)
async def proponer_alternativas(
    proyecto_id: str,
    hid: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    candado: Annotated[CandadoConsultas, Depends(candado_de_la_sesion)],
    x_modelo_preferido: Annotated[str | None, Header(alias="X-Modelo-Preferido")] = None,
) -> dict[str, Any]:
    proyecto_id = _validar_id(proyecto_id)

    # 1. Proyecto visible (RN-05) y hallazgo guardado; el contrato v0.7 no lleva cuerpo.
    try:
        visible = await to_thread.run_sync(
            partial(supabase.proyecto_visible, sesion.token, proyecto_id)
        )
        if not visible:
            raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO)
        hallazgo = await to_thread.run_sync(
            partial(supabase.obtener_hallazgo, sesion.token, proyecto_id, hid)
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    if not hallazgo:
        raise error_http(404, "no_encontrado", MENSAJE_HALLAZGO_NO_ENCONTRADO)

    archivo = hallazgo["archivo"]
    linea = hallazgo["linea"]

    # 2. Contenido del archivo: sin él no hay a qué proponerle nada (422, 0 llamadas, 0 cuota).
    try:
        fila = await to_thread.run_sync(
            partial(supabase.leer_archivo, sesion.token, proyecto_id, archivo)
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    contenido = fila.get("contenido") if fila else None
    if not isinstance(contenido, str) or not contenido.strip():
        raise error_http(422, "entrada_invalida", MENSAJE_SIN_CONTENIDO)

    # 3. Revisión previa del candado (RN-09) y la cuota (RN-04): niega pronto, sin reservar.
    try:
        previa = await candado.verificar_consulta(sesion.usuario_id, proyecto_id)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    if not previa.permitido:
        raise error_del_candado(previa, MENSAJES_DEL_CANDADO)

    # Si el cliente solicita Claude pero Claude aún no implementa alternativas (SP7-A11 de Mariana/Luis),
    # hacemos fallback transparente al proveedor soportado (Gemini) en lugar de abortar con 503.
    try:
        proveedor_candidato: LlmProvider = proveedor_de_ia(override=x_modelo_preferido)
    except TypeError:
        proveedor_candidato = proveedor_de_ia()
    if callable(getattr(proveedor_candidato, "generate_alternatives", None)):
        proveedor = proveedor_candidato
    else:
        try:
            proveedor = proveedor_de_ia()
        except TypeError:
            proveedor = proveedor_candidato
    if not callable(getattr(proveedor, "generate_alternatives", None)):
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO)

    # Las revisiones (RF-33) miran todo el proyecto; si no se puede leer, basta el archivo.
    try:
        archivos_proyecto = await to_thread.run_sync(
            partial(supabase.archivos_analizables, sesion.token, proyecto_id)
        )
    except ErrorSupabase:
        archivos_proyecto = []
    if not any(a.get("ruta") == archivo for a in archivos_proyecto):
        archivos_proyecto = [*archivos_proyecto, {"ruta": archivo, "contenido": contenido}]

    # 4. Solo la función afectada viaja al modelo (RN-10).
    funcion, inicio, fin = extraer_funcion_afectada(contenido, linea)
    severidad = hallazgo.get("severidad") or "media"
    solicitud = CorrectionRequest(
        finding_id=hid,
        file_path=archivo,
        line=linea,
        rule=hallazgo["regla"],
        severity=severidad,
        function_code=funcion,
        file_content=contenido,
        function_start_line=inicio,
        function_end_line=fin,
    )
    hallazgo_motor = {
        "id": hid,
        "archivo": archivo,
        "linea": linea,
        "regla": hallazgo["regla"],
        "severidad": severidad,
        "rf": hallazgo.get("rf"),
    }
    servicio = AlternativesService(proveedor)

    # 5. Una sola llamada, con reserva de cuota. Si el proveedor falla o su respuesta no cumple el
    # contrato, la consulta cuenta igual (la reserva se cierra como error, igual que RF-33) y el
    # cliente recibe un 503 en español, sin el texto del proveedor (§5.0).
    try:
        resultado = await candado.ejecutar_con_candado(
            sesion.usuario_id,
            proyecto_id,
            lambda: servicio.propose_alternatives(solicitud, archivos_proyecto, hallazgo_motor),
            proveedor=getattr(proveedor, "name", None) or proveedor_configurado(),
            modelo=proveedor.model,
            medir_consumo=_medir_consumo,
        )
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    except AlternativasInvalida as error:
        registro_log.warning(
            "Alternativas: respuesta del proveedor fuera del contrato (%d motivos)",
            len(error.motivos),
        )
        raise error_http(503, "ia_no_responde", MENSAJE_RESPUESTA_INVALIDA) from None
    except TimeoutError:
        registro_log.warning("Alternativas: tiempo agotado en la llamada al proveedor")
        raise error_http(503, "tiempo_agotado", MENSAJE_PROVEEDOR_CAIDO) from None
    except Exception as error:  # cualquier falla: ningún texto del proveedor llega al cliente
        registro_log.warning("Alternativas: el proveedor falló (%s)", type(error).__name__)
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO) from None

    if not resultado.permitido:
        raise error_del_candado(resultado.verificacion, MENSAJES_DEL_CANDADO)
    if resultado.valor is None:
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO)
    return resultado.valor.respuesta
