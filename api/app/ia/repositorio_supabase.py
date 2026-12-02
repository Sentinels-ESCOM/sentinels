"""Repositorio del candado sobre Supabase (SP3-A08.3).

Cumple el Protocol `RepositorioConsultas` de candado.py hablando con Supabase con el token del
usuario (la RLS decide qué filas ve). Una instancia por petición: recibe el token de la sesión.
El cliente de Supabase es síncrono (httpx.Client); cada llamada corre en un hilo de anyio para no
bloquear el ciclo de eventos de FastAPI mientras espera la red.
"""

from datetime import datetime
from functools import partial
from typing import Annotated

from anyio import to_thread
from fastapi import Depends

from app.auth import Sesion, sesion_actual
from app.ia.candado import (
    Aceptacion,
    IntentosFallidosAgotados,
    RegistroConsulta,
    proveedor_configurado,
)
from app.ia.respaldo import proveedores_de_aceptacion
from app.supabase import ClienteSupabase, ReservaNegadaPorFallidas, get_supabase


def fecha(valor: str | None) -> datetime | None:
    """Convierte la fecha ISO de PostgREST; acepta la «Z» final."""
    if valor is None:
        return None
    return datetime.fromisoformat(valor.replace("Z", "+00:00"))


def aceptacion_que_vale(
    fila: dict | None, usuario_id: str, proveedor: str
) -> Aceptacion | None:
    """La aceptación solo vale si es del usuario, no está revocada e incluye al proveedor vigente.

    RN-09 y CU-09 alterno C: si el proveedor configurado cambió, lo que se aceptó ya no aplica.
    S043-P1: una aceptación compuesta («claude+gemini») vale para cualquiera de los dos; una
    sencilla («claude») vale solo para ese. Qué proveedores puede usar la llamada lo decide el
    candado con `proveedores_de_aceptacion` (app/ia/respaldo.py), no esta función.
    """
    if fila is None or fila.get("revocada_en") is not None:
        return None
    if str(fila.get("owner_id")) != usuario_id:
        return None
    if proveedor not in proveedores_de_aceptacion(fila.get("proveedor")):
        return None
    return Aceptacion(
        proyecto_id=str(fila["proyecto_id"]),
        owner_id=str(fila["owner_id"]),
        proveedor=fila["proveedor"],
        uso_de_datos=fila["uso_de_datos"],
        otorgada_en=fecha(fila["otorgada_en"]),
        revocada_en=None,
    )


class RepositorioConsultasSupabase:
    def __init__(self, cliente: ClienteSupabase, token: str, proveedor: str) -> None:
        self.cliente = cliente
        self.token = token
        self.proveedor = proveedor

    async def aceptacion_vigente(self, usuario_id: str, proyecto_id: str) -> Aceptacion | None:
        fila = await to_thread.run_sync(
            partial(self.cliente.aceptacion_vigente, self.token, proyecto_id)
        )
        return aceptacion_que_vale(fila, usuario_id, self.proveedor)

    async def contar_consultas(self, usuario_id: str, desde: datetime, hasta: datetime) -> int:
        # La RLS ya limita el conteo a las filas del dueño del token (= usuario_id).
        return await to_thread.run_sync(
            partial(self.cliente.contar_consultas, self.token, desde, hasta)
        )

    async def contar_fallidas(self, usuario_id: str, desde: datetime, hasta: datetime) -> int:
        return await to_thread.run_sync(
            partial(self.cliente.contar_fallidas, self.token, desde, hasta)
        )

    async def reservar_consulta(
        self,
        reserva: RegistroConsulta,
        limite: int,
        desde: datetime,
        hasta: datetime,
        tope_fallidas: int | None = None,
    ) -> str | None:
        # La atomicidad la da la función reservar_consulta_ia de la base (candado por usuario); el
        # tope de fallidas se decide bajo el mismo candado (S033-P2).
        try:
            return await to_thread.run_sync(
                partial(
                    self.cliente.reservar_consulta, self.token, reserva, limite, desde, hasta,
                    tope_fallidas,
                )
            )
        except ReservaNegadaPorFallidas:
            raise IntentosFallidosAgotados() from None

    async def cerrar_consulta(
        self,
        reserva_id: str,
        *,
        tokens_entrada: int | None,
        tokens_salida: int | None,
        costo_estimado: float | None,
        duracion_ms: int,
        resultado: str,
    ) -> bool:
        return await to_thread.run_sync(
            partial(
                self.cliente.cerrar_consulta,
                self.token,
                reserva_id,
                tokens_entrada=tokens_entrada,
                tokens_salida=tokens_salida,
                costo_estimado=costo_estimado,
                duracion_ms=duracion_ms,
                resultado=resultado,
            )
        )

    async def registrar_consulta(self, registro: RegistroConsulta) -> None:
        await to_thread.run_sync(partial(self.cliente.registrar_consulta, self.token, registro))


def repositorio_de_la_sesion(
    sesion: Annotated[Sesion, Depends(sesion_actual)],
    supabase: Annotated[ClienteSupabase, Depends(get_supabase)],
) -> RepositorioConsultasSupabase:
    """Dependencia de FastAPI para las rutas que usen el candado (A07, A09)."""
    return RepositorioConsultasSupabase(supabase, sesion.token, proveedor_configurado())
