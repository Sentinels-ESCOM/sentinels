"""GET /cuota (SP5-A09.2, RN-04): las consultas al modelo que lleva hoy el usuario de la sesión.

Cuenta con el token del usuario, así que la RLS de consultas_llm solo deja ver las suyas: la cuenta
B no puede leer la cuota de A. El día es el de la Ciudad de México, igual que el candado; las
consultas reservadas que siguen en curso también cuentan.

La respuesta va acotada para el encabezado de la web (`usadas <= limite`, `restantes >= 0`): si se
bajó el límite durante el día, el usuario ve la cuota agotada, no un número imposible.
"""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth import MENSAJE_SERVICIO_EXTERNO, Sesion, sesion_actual
from app.errores import error_http
from app.ia.candado import ahora_utc, cuota_diaria_desde_entorno, limites_del_dia
from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

router = APIRouter(tags=["ia"])


class CuotaIa(BaseModel):
    """Lo que consume la web (web/src/lib/cuota-ia.ts): tres enteros >= 0."""

    usadas: int
    limite: int
    restantes: int


def reloj_de_la_cuota() -> datetime:
    """Dependencia aparte para que las pruebas fijen el día sin tocar el reloj del sistema."""
    return ahora_utc()


@router.get(
    "/cuota",
    response_model=CuotaIa,
    responses={
        401: {"description": "Sin sesión."},
        503: {"description": "Supabase no respondió."},
    },
)
def ver_cuota(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
    ahora: Annotated[datetime, Depends(reloj_de_la_cuota)],
) -> CuotaIa:
    limite = cuota_diaria_desde_entorno()
    desde, hasta = limites_del_dia(ahora)
    try:
        contadas = supabase.contar_consultas(sesion.token, desde, hasta)
    except ErrorSupabase as error:
        raise error_http(503, "error_interno", MENSAJE_SERVICIO_EXTERNO) from error
    return CuotaIa(
        usadas=min(contadas, limite),
        limite=limite,
        restantes=max(limite - contadas, 0),
    )
