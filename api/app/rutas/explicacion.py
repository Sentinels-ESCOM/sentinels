"""Ruta POST /proyectos/{id}/hallazgos/{hid}/explicacion (SP4-A07, RF-21, RNF-12, RNF-16).

Explica un hallazgo detectado por el motor estático utilizando el modelo de lenguaje a través de la
capa de proveedor, respetando el candado de aceptación previa (RN-09), la cuota diaria (RN-04), la
delimitación de datos no confiables (RNF-16) y la validación del esquema y citas (A07.2, A36.2).
"""

import json
import re
from functools import partial
from typing import Annotated, Any
from uuid import UUID

from anyio import to_thread
from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, Field

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_del_candado, error_http
from app.ia.candado import (
    PREFIJO_FALLIDA,
    CandadoConsultas,
    Consumo,
    cuota_diaria_desde_entorno,
    tope_fallidas_desde_entorno,
)
from app.ia.contracts import ContextItem, ExplanationRequest
from app.ia.factory import environment_setting, provider_from_environment
from app.ia.provider import LlmProvider, ProviderUnavailableError
from app.ia.repositorio_supabase import RepositorioConsultasSupabase, repositorio_de_la_sesion
from app.ia.service import ExplanationOutcome, ExplanationService
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["explicacion"])

MENSAJE_NO_ENCONTRADO = "No encontramos ese proyecto."
MENSAJE_HALLAZGO_NO_ENCONTRADO = "No encontramos ese hallazgo."
MENSAJE_CUOTA_AGOTADA = "Llegaste al límite de hoy; intenta mañana."
MENSAJE_SIN_ACEPTACION = "Para usar la IA primero acepta el envío al proveedor."
MENSAJE_PROVEEDOR_CAIDO = "El servicio externo no respondió; lo demás sigue funcionando."

MENSAJES_DEL_CANDADO = {
    403: MENSAJE_SIN_ACEPTACION,
    429: MENSAJE_CUOTA_AGOTADA,
}


class HallazgoEntrada(BaseModel):
    """Datos opcionales del hallazgo cuando se envían en el cuerpo de la petición."""

    archivo: str | None = None
    linea: int | None = None
    regla: str | None = None
    severidad: str | None = "media"
    fragmento: str | None = None


class ExplicacionRespuesta(BaseModel):
    """Contrato del Sprint 4: {explicacion, modelo, version, tokens, contexto_usado}."""

    explicacion: str | None
    modelo: str
    version: str = "v1"
    tokens: dict[str, Any] = Field(default_factory=dict)
    contexto_usado: list[str] = Field(default_factory=list)
    estado: str = "sin validar"
    advertencias: list[str] = Field(default_factory=list)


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


_VINETA = re.compile(r"^(?:[-*•]|\d+[.)])\s+")
# E<n>, los de antes (`\w+-\d+`) y los de reglas y requisitos con prefijo de letras: RN-T01, RF-34.
_LINEA_CON_ID = re.compile(
    r"^(?:Regla\s+)?(E\d+|\w+-\d+|[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*-[A-Za-z]*\d+)\s*:\s*(.+)$",
    re.IGNORECASE,
)


def _extraer_elementos_de_texto(texto: str) -> list[ContextItem]:
    """Convierte el texto o JSON de contexto guardado en una lista de ContextItem delimitados."""
    texto_limpio = texto.strip()
    if not texto_limpio:
        return []

    if texto_limpio.startswith(("[", "{")):
        try:
            parsed = json.loads(texto_limpio)
            lista = parsed.get("elementos", []) if isinstance(parsed, dict) else parsed
            if isinstance(lista, list):
                items: list[ContextItem] = []
                for idx, item in enumerate(lista, 1):
                    if isinstance(item, dict):
                        cid = str(item.get("id") or f"E{idx}").strip()
                        frase = str(item.get("texto") or item.get("frase") or "").strip()
                        if frase:
                            items.append(ContextItem(identifier=cid, phrase=frase))
                if items:
                    return items
        except json.JSONDecodeError:
            pass

    # SP7-A09.1: una regla con identificador propio (`RN-T01: …`, también en viñeta `- RN-T01: …`)
    # conserva su identificador y su texto completo, aunque siga en las líneas de abajo; así el
    # modelo puede citarla. Las líneas sin identificador quedan como antes (`E<n>`, una por línea).
    elementos: list[ContextItem] = []
    abierto = False  # el último elemento tiene identificador propio y puede continuar abajo
    idx = 0
    for crudo in texto_limpio.splitlines():
        ln = crudo.strip()
        if not ln:
            abierto = False
            continue
        idx += 1
        sin_vineta = _VINETA.sub("", ln, count=1)
        coincidencia = _LINEA_CON_ID.match(sin_vineta)
        if coincidencia:
            elementos.append(ContextItem(
                identifier=coincidencia.group(1).strip(), phrase=coincidencia.group(2).strip()
            ))
            abierto = True
        elif abierto and sin_vineta == ln and not ln.startswith("#"):
            previo = elementos[-1]
            elementos[-1] = ContextItem(
                identifier=previo.identifier, phrase=f"{previo.phrase} {ln}"
            )
        else:
            elementos.append(ContextItem(identifier=f"E{idx}", phrase=ln))
            abierto = False
    return elementos


# Estados de ExplanationService (app/ia/service.py) que son una falla, no una respuesta usable:
# «sin_respuesta» = proveedor caído, tiempo agotado o detector de secretos caído; «descartada» =
# la respuesta del modelo no cumplió el esquema o citó algo inexistente. «sin_presupuesto» no
# está: no es una falla del proveedor sino el tope de tokens (RNF-05) y sigue contando.
ESTADOS_FALLIDOS_EXPLICACION = ("sin_respuesta", "descartada")


def _medir_consumo_explicacion(outcome: ExplanationOutcome) -> Consumo:
    """Extrae los tokens reales devueltos por el proveedor para registrarlos en consultas_llm."""
    tokens = outcome.tokens or {}
    t_in = tokens.get("promptTokenCount")
    t_out = tokens.get("candidatesTokenCount")
    if outcome.explanation is not None:
        resultado = "completada"
    elif outcome.status in ESTADOS_FALLIDOS_EXPLICACION:
        # S033-P2 (PA-032.2): ExplanationService atrapa la caída, el tiempo agotado y la respuesta
        # inválida y devuelve un estado en vez de una excepción. Se cierran con el prefijo «error:»
        # para que no cuenten contra la cuota, igual que en las rutas donde la excepción sale.
        resultado = f"{PREFIJO_FALLIDA} {outcome.status}"
    else:
        resultado = outcome.status
    return Consumo(
        tokens_entrada=t_in if isinstance(t_in, int) else None,
        tokens_salida=t_out if isinstance(t_out, int) else None,
        costo_estimado=0.0 if outcome.tokens is not None else None,
        resultado=resultado,
    )


@router.post(
    "/{id}/hallazgos/{hid}/explicacion",
    response_model=ExplicacionRespuesta,
    responses={
        403: {"description": "Sin aceptación de envío al proveedor (RN-09)"},
        404: {"description": "Proyecto o hallazgo no encontrado (RN-05)"},
        429: {"description": "Cuota diaria agotada (RN-04)"},
        503: {"description": "Proveedor no disponible o timeout (RNF-12)"},
    },
)
async def explicar_hallazgo(
    id: str,
    hid: str,
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    candado: Annotated[CandadoConsultas, Depends(candado_de_la_sesion)],
    hallazgo_in: HallazgoEntrada | None = None,
    x_modelo_preferido: Annotated[str | None, Header(alias="X-Modelo-Preferido")] = None,
) -> ExplicacionRespuesta:
    proyecto_id = _validar_id(id)

    # 1. Comprobar existencia y visibilidad del proyecto (RN-05)
    try:
        visible = await to_thread.run_sync(
            partial(supabase.proyecto_visible, sesion.token, proyecto_id)
        )
        if not visible:
            raise error_http(404, "no_encontrado", MENSAJE_NO_ENCONTRADO)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error

    # 2. Verificar candado antes de preparar o ejecutar cualquier llamada al proveedor (RN-09, RN-04)
    try:
        verificacion_previa = await candado.verificar_consulta(sesion.usuario_id, proyecto_id)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error

    if not verificacion_previa.permitido:
        raise error_del_candado(verificacion_previa, MENSAJES_DEL_CANDADO)

    # 3. Resolver datos del hallazgo y fragmento de código
    hallazgo_db = None
    if hasattr(supabase, "obtener_hallazgo"):
        try:
            hallazgo_db = await to_thread.run_sync(
                partial(supabase.obtener_hallazgo, sesion.token, proyecto_id, hid)
            )
        except ErrorSupabase:
            hallazgo_db = None

    # El hallazgo sale de la base; si no existe ahí, solo se acepta uno completo en el cuerpo.
    # Nunca se inventa un hallazgo (S016: antes caía a «app/main.py», línea 1, «RF-07»).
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
    fragmento = hallazgo_in.fragmento if hallazgo_in else None

    if not fragmento:
        if hasattr(supabase, "leer_archivo"):
            try:
                archivo_fila = await to_thread.run_sync(
                    partial(supabase.leer_archivo, sesion.token, proyecto_id, archivo)
                )
                if archivo_fila and archivo_fila.get("contenido"):
                    lineas_codigo = archivo_fila["contenido"].splitlines()
                    inicio = max(0, linea - 3)
                    fin = min(len(lineas_codigo), linea + 3)
                    fragmento = "\n".join(lineas_codigo[inicio:fin])
            except ErrorSupabase:
                fragmento = None
        if not fragmento:
            fragmento = f"# Hallazgo {hid} en {archivo}:{linea}"

    # 4. Obtener elementos de contexto aceptados del proyecto (RNF-16)
    context_items: list[ContextItem] = []
    try:
        ctx_fila = await to_thread.run_sync(
            partial(supabase.leer_contexto, sesion.token, proyecto_id)
        )
        if ctx_fila and ctx_fila.get("texto"):
            context_items = _extraer_elementos_de_texto(ctx_fila["texto"])
    except ErrorSupabase:
        context_items = []

    request = ExplanationRequest(
        finding_id=hid,
        file_path=archivo,
        line=linea,
        rule=regla,
        severity=severidad,
        code_fragment=fragmento,
        context_items=tuple(context_items),
    )

    # 5. Invocar servicio mediante CandadoConsultas y capa de proveedor
    proveedor = proveedor_de_ia(override=x_modelo_preferido)
    max_tokens_raw = environment_setting(
        "LLM_MAX_TOKENS_POR_ANALISIS", "LLM_MAX_TOKENS_PER_ANALYSIS", "5120"
    )
    try:
        max_tokens = int(max_tokens_raw)
    except ValueError:
        max_tokens = 5120

    servicio = ExplanationService(
        proveedor,
        max_tokens_per_analysis=max_tokens,
        max_tokens_per_explanation=1024,
        verify_citations=True,
    )

    try:
        resultado_candado = await candado.ejecutar_con_candado(
            sesion.usuario_id,
            proyecto_id,
            lambda: servicio.explain(request),
            proveedor=proveedor.name,
            modelo=proveedor.model,
            medir_consumo=_medir_consumo_explicacion,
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
    if outcome is None or outcome.status in ("sin_respuesta", "error"):
        raise error_http(503, "ia_no_responde", MENSAJE_PROVEEDOR_CAIDO)

    tokens_reales = outcome.tokens or {
        "promptTokenCount": 0,
        "candidatesTokenCount": 0,
        "totalTokenCount": 0,
    }

    if outcome.explanation is None:
        return ExplicacionRespuesta(
            explicacion=None,
            modelo=outcome.model,
            version=outcome.version,
            tokens=tokens_reales,
            contexto_usado=[],
            estado="sin explicación",
            advertencias=[outcome.warning] if outcome.warning else ["Sin explicación disponible."],
        )

    return ExplicacionRespuesta(
        explicacion=outcome.explanation.explanation,
        modelo=outcome.model,
        version=outcome.version,
        tokens=tokens_reales,
        contexto_usado=list(outcome.explanation.context_used),
        estado="sin validar",
        advertencias=list(outcome.explanation.warnings),
    )
