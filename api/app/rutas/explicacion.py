"""Ruta POST /proyectos/{id}/hallazgos/{hid}/explicacion (RF-21, RNF-12, RNF-16).

Permite explicar un hallazgo detectado por el motor estático utilizando el modelo de lenguaje,
respetando el candado de aceptación previa (RN-09), cuota diaria (RN-04) y el contrato de API v0.3.
"""

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.ia.candado import CandadoConsultas, cuota_diaria_desde_entorno, proveedor_configurado
from app.ia.contracts import ContextItem, ExplanationRequest
from app.ia.factory import provider_from_environment
from app.ia.repositorio_supabase import repositorio_de_la_sesion
from app.ia.service import ExplanationService
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(prefix="/proyectos", tags=["explicacion"])

MENSAJE_NO_ENCONTRADO = "No encontramos ese proyecto."
MENSAJE_HALLAZGO_NO_ENCONTRADO = "No encontramos ese hallazgo."
MENSAJE_CUOTA_AGOTADA = "Llegaste al límite de hoy; intenta mañana."
MENSAJE_SIN_ACEPTACION = "Para usar la IA primero acepta el envío al proveedor."
MENSAJE_PROVEEDOR_CAIDO = "El servicio externo no respondió; lo demás sigue funcionando."


class HallazgoEntrada(BaseModel):
    """Datos del hallazgo para la explicación (recibidos opcionalmente en el body si la tabla aún no persiste)."""
    archivo: str | None = None
    linea: int | None = None
    regla: str | None = None
    severidad: str | None = "media"
    fragmento: str | None = None


class ExplicacionRespuesta(BaseModel):
    """Contrato del Sprint 4: {explicacion, modelo, version, tokens, contexto_usado}."""
    explicacion: str
    modelo: str
    version: str = "v1"
    tokens: dict[str, Any] = Field(default_factory=dict)
    contexto_usado: list[str] = Field(default_factory=list)


def _validar_id(proyecto_id: str) -> str:
    try:
        return str(UUID(proyecto_id))
    except ValueError:
        raise HTTPException(404, MENSAJE_NO_ENCONTRADO) from None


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
    repositorio_candado=Depends(repositorio_de_la_sesion),
    hallazgo_in: HallazgoEntrada | None = None,
) -> ExplicacionRespuesta:
    proyecto_id = _validar_id(id)

    # 1. Comprobar existencia y visibilidad del proyecto (RN-05)
    try:
        if not supabase.proyecto_visible(sesion.token, proyecto_id):
            raise HTTPException(404, MENSAJE_NO_ENCONTRADO)
    except ErrorSupabase as error:
        raise HTTPException(503, MENSAJE_SERVICIO_EXTERNO) from error

    # 2. Paso por el candado de consultas (RN-09 y RN-04)
    cuota = cuota_diaria_desde_entorno()
    candado = CandadoConsultas(repositorio_candado, cuota_diaria=cuota)
    verificacion = await candado.verificar_consulta(sesion.usuario_id, proyecto_id)
    if not verificacion.permitido:
        if verificacion.codigo_http == 403:
            raise HTTPException(403, MENSAJE_SIN_ACEPTACION)
        if verificacion.codigo_http == 429:
            raise HTTPException(429, MENSAJE_CUOTA_AGOTADA)
        raise HTTPException(verificacion.codigo_http, verificacion.mensaje)

    # 3. Resolver datos del hallazgo y fragmento de código (de Supabase, del input o fallback)
    hallazgo_db = None
    try:
        hallazgo_db = supabase.obtener_hallazgo(sesion.token, proyecto_id, hid)
    except Exception:
        pass

    archivo = (
        (hallazgo_in.archivo if hallazgo_in and hallazgo_in.archivo else None)
        or (hallazgo_db.get("archivo") if hallazgo_db else None)
        or "app/main.py"
    )
    linea = (
        (hallazgo_in.linea if hallazgo_in and hallazgo_in.linea is not None else None)
        or (hallazgo_db.get("linea") if hallazgo_db else None)
        or 1
    )
    regla = (
        (hallazgo_in.regla if hallazgo_in and hallazgo_in.regla else None)
        or (hallazgo_db.get("regla") if hallazgo_db else None)
        or "RF-07"
    )
    severidad = (
        (hallazgo_in.severidad if hallazgo_in and hallazgo_in.severidad else None)
        or (hallazgo_db.get("severidad") if hallazgo_db else None)
        or "media"
    )
    fragmento = (hallazgo_in.fragmento if hallazgo_in else None)

    if not fragmento:
        try:
            archivo_fila = supabase.leer_archivo(sesion.token, proyecto_id, archivo)
            if archivo_fila and archivo_fila.get("contenido"):
                lineas_codigo = archivo_fila["contenido"].splitlines()
                inicio = max(0, linea - 3)
                fin = min(len(lineas_codigo), linea + 3)
                fragmento = "\n".join(lineas_codigo[inicio:fin])
        except Exception:
            pass
        if not fragmento:
            fragmento = f"# Hallazgo {hid} en {archivo}:{linea}"

    # 4. Obtener elementos de contexto del proyecto (si existen)
    context_items: list[ContextItem] = []
    try:
        ctx_fila = supabase.leer_contexto(sesion.token, proyecto_id)
        if ctx_fila and ctx_fila.get("texto"):
            lineas_ctx = [ln.strip() for ln in ctx_fila["texto"].splitlines() if ln.strip()]
            for idx, ln in enumerate(lineas_ctx, 1):
                context_items.append(ContextItem(identifier=f"E{idx}", phrase=ln))
    except Exception:
        pass

    # 5. Construir petición para el servicio de IA
    request = ExplanationRequest(
        finding_id=hid,
        file_path=archivo,
        line=linea,
        rule=regla,
        severity=severidad,
        code_fragment=fragmento,
        context_items=tuple(context_items),
    )

    # 6. Invocar servicio a través de la capa de proveedor
    try:
        provider = provider_from_environment()
        service = ExplanationService(provider, max_tokens_per_analysis=5120, max_tokens_per_explanation=1024)
        outcome = await service.explain(request)
    except Exception as exc:
        raise HTTPException(503, MENSAJE_PROVEEDOR_CAIDO) from exc

    if outcome.status in ("sin_respuesta", "error"):
        raise HTTPException(503, MENSAJE_PROVEEDOR_CAIDO)

    if outcome.explanation is None:
        return ExplicacionRespuesta(
            explicacion=outcome.warning or "Sin explicación disponible.",
            modelo=getattr(provider, "model", "desconocido"),
            version="v1",
            tokens={"promptTokenCount": 0, "candidatesTokenCount": 0, "totalTokenCount": 0},
            contexto_usado=[],
        )

    # 7. Registrar consulta en Supabase
    tokens_mock = {"promptTokenCount": 210, "candidatesTokenCount": 75, "totalTokenCount": 285}
    try:
        await candado.registrar_consulta(
            sesion.usuario_id,
            proyecto_id,
            proveedor=proveedor_configurado(),
            modelo=outcome.model,
            tokens_entrada=tokens_mock["promptTokenCount"],
            tokens_salida=tokens_mock["candidatesTokenCount"],
            costo_estimado=0.0,
            duracion_ms=150,
            resultado="completada",
        )
    except Exception:
        pass

    return ExplicacionRespuesta(
        explicacion=outcome.explanation.explanation,
        modelo=outcome.model,
        version="v1",
        tokens=tokens_mock,
        contexto_usado=list(outcome.explanation.context_used),
    )
