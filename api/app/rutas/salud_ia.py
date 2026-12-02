"""GET /health/ia (S043-P1): ¿contesta de verdad cada proveedor de IA configurado?

`/health` no toca al modelo (Render lo usa y no cambia). Esta ruta sí hace una llamada real
mínima (8 tokens de salida, el texto «ping», nada de código de usuarios) a cada proveedor con
llave, y dice por proveedor `ok`, `falla` (con su http_status y el tipo de error del proveedor) o
`no_configurado`, con la latencia. Sirve para saber ANTES de la clase si la llave de Claude o la de
Gemini sirve, y para ver qué falló sin abrir el log de Render.

- Solo para administradores: la misma dependencia que /admin (`administrador_actual`, la base
  decide quién lo es). Sin sesión → 401; sesión sin permiso → 403 `sin_permiso`.
- No pasa por el candado: no reserva ni consume cuota de ningún usuario.
- Caché de 5 minutos para que recargar la página no gaste llamadas al proveedor.
- Nunca devuelve una llave ni el mensaje crudo del proveedor: solo estado, http_status y tipo.
"""

import asyncio
import time
from datetime import datetime, timezone
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app import configuracion
from app.auth import Sesion
from app.ia.factory import (
    construir_proveedor,
    modelo_de_proveedor,
    proveedor_base,
    proveedor_respaldo_configurado,
    tiene_llave,
)
from app.ia.provider import ProviderUnavailableError
from app.rutas.admin import administrador_actual

router = APIRouter(tags=["salud"])

CACHE_SEGUNDOS = 300.0
TIEMPO_SONDA_SEGUNDOS = 10.0


class EstadoProveedor(BaseModel):
    proveedor: str
    modelo: str
    estado: Literal["ok", "falla", "no_configurado"]
    http_status: int | None = None
    tipo: str | None = None
    latencia_ms: int | None = None


class SaludIa(BaseModel):
    principal: str
    respaldo: str | None
    proveedores: list[EstadoProveedor]
    medido_en: str
    en_cache: bool


# Reloj y caché del módulo (un proceso de uvicorn = una caché). Las pruebas cambian `reloj`.
reloj = time.monotonic
_cache: dict[str, object] = {"instante": None, "valor": None}


def vaciar_cache() -> None:
    _cache["instante"] = None
    _cache["valor"] = None


async def _sondear(nombre: str) -> EstadoProveedor:
    modelo = modelo_de_proveedor(nombre)
    if not tiene_llave(nombre):
        return EstadoProveedor(proveedor=nombre, modelo=modelo, estado="no_configurado")
    try:
        proveedor = construir_proveedor(nombre)
    except (ProviderUnavailableError, ValueError):
        return EstadoProveedor(proveedor=nombre, modelo=modelo, estado="no_configurado")
    inicio = time.monotonic()
    try:
        await proveedor.probar_conexion(TIEMPO_SONDA_SEGUNDOS)
    except ProviderUnavailableError as error:
        return EstadoProveedor(
            proveedor=nombre, modelo=modelo, estado="falla",
            http_status=error.http_status, tipo=error.tipo,
            latencia_ms=round((time.monotonic() - inicio) * 1000),
        )
    return EstadoProveedor(
        proveedor=nombre, modelo=modelo, estado="ok",
        latencia_ms=round((time.monotonic() - inicio) * 1000),
    )


@router.get(
    "/health/ia",
    response_model=SaludIa,
    responses={
        401: {"description": "Sin sesión"},
        403: {"description": "La sesión no es de un administrador"},
    },
)
async def salud_ia(sesion: Annotated[Sesion, Depends(administrador_actual)]) -> SaludIa:
    instante = _cache["instante"]
    if instante is not None and reloj() - instante < CACHE_SEGUNDOS:  # type: ignore[operator]
        return _cache["valor"].model_copy(update={"en_cache": True})  # type: ignore[union-attr]
    estados = list(
        await asyncio.gather(*(_sondear(n) for n in configuracion.PROVEEDORES_ELEGIBLES))
    )
    principal = proveedor_base()
    valor = SaludIa(
        principal=principal,
        respaldo=proveedor_respaldo_configurado(principal),
        proveedores=estados,
        medido_en=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        en_cache=False,
    )
    _cache["instante"] = reloj()
    _cache["valor"] = valor
    return valor
