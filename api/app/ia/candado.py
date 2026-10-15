"""Candado de consultas al modelo: aceptación por proyecto (RN-09) y cuota diaria (RN-04).

Antes de enviar código al proveedor se verifica que el usuario aceptó el envío para ese
proyecto y que no agotó su cuota de consultas del día. Cada consulta ejecutada queda
registrada (también si falla: el proveedor pudo haber cobrado). El tope de tokens por
análisis (RNF-05) sigue en service.py; aquí no se duplica.
"""

import asyncio
import os
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from datetime import time as hora_del_dia
from typing import Generic, Protocol, TypeVar
from zoneinfo import ZoneInfo

ZONA_HORARIA_CUOTA = ZoneInfo("America/Mexico_City")
VARIABLE_CUOTA = "LLM_CUOTA_DIARIA_POR_USUARIO"
CUOTA_DIARIA_POR_DEFECTO = 20

MOTIVO_SIN_ACEPTACION = "sin_aceptacion"
MOTIVO_CUOTA_AGOTADA = "cuota_agotada"

# Lo que el usuario ve antes de aceptar el envío (RN-09: «después de ver qué proveedor se usa y si
# puede usar los datos»). Un proveedor sin texto aquí no se puede aceptar (SP3-A08.3).
USO_DE_DATOS_POR_PROVEEDOR = {
    "simulado": (
        "Proveedor simulado: el código no sale del servidor de Sentinels ni se envía a ningún tercero."
    ),
    "gemini": (
        "Google Gemini, capa gratuita: según los términos de Google para servicios sin pago, el "
        "contenido enviado puede usarse para mejorar sus productos y puede ser revisado por personas. "
        "No envíes datos personales ni secretos."
    ),
}

T = TypeVar("T")


def proveedor_configurado() -> str:
    """El proveedor vigente, con la misma regla que factory.py (LLM_PROVEEDOR; simulado por defecto)."""
    from .factory import environment_setting

    return environment_setting("LLM_PROVEEDOR", "LLM_PROVIDER", "simulado").strip().lower()


class ConfiguracionInvalidaError(ValueError):
    """Una variable de entorno del candado tiene un valor que no se puede usar."""


def cuota_diaria_desde_entorno() -> int:
    """Lee la cuota diaria; vacía o ausente = 20. Se llama al arrancar la API."""
    valor = os.getenv(VARIABLE_CUOTA)
    if valor is None or not valor.strip():
        return CUOTA_DIARIA_POR_DEFECTO
    try:
        cuota = int(valor.strip())
    except ValueError:
        raise ConfiguracionInvalidaError(
            f"{VARIABLE_CUOTA} debe ser un número entero mayor o igual a 0; se recibió {valor!r}."
        ) from None
    if cuota < 0:
        raise ConfiguracionInvalidaError(
            f"{VARIABLE_CUOTA} no puede ser negativa; se recibió {cuota}. Usa 0 para no permitir consultas."
        )
    return cuota


def ahora_utc() -> datetime:
    return datetime.now(timezone.utc)


def limites_del_dia(instante: datetime) -> tuple[datetime, datetime]:
    """Inicio (incluido) y fin (excluido) del día de México que contiene al instante."""
    if instante.tzinfo is None:
        raise ValueError("El reloj del candado debe devolver fechas con zona horaria")
    dia = instante.astimezone(ZONA_HORARIA_CUOTA).date()
    inicio = datetime.combine(dia, hora_del_dia.min, tzinfo=ZONA_HORARIA_CUOTA)
    fin = datetime.combine(dia + timedelta(days=1), hora_del_dia.min, tzinfo=ZONA_HORARIA_CUOTA)
    return inicio, fin


@dataclass(frozen=True)
class Aceptacion:
    proyecto_id: str
    owner_id: str
    proveedor: str
    uso_de_datos: str
    otorgada_en: datetime
    revocada_en: datetime | None = None


@dataclass(frozen=True)
class RegistroConsulta:
    owner_id: str
    proyecto_id: str
    proveedor: str
    modelo: str
    tokens_entrada: int | None
    tokens_salida: int | None
    costo_estimado: float | None
    duracion_ms: int
    resultado: str
    creada_en: datetime


@dataclass(frozen=True)
class VerificacionConsulta:
    permitido: bool
    motivo: str | None
    mensaje: str
    codigo_http: int


@dataclass(frozen=True)
class Consumo:
    """Lo que la llamada reporta para el registro; None = no medido."""

    tokens_entrada: int | None = None
    tokens_salida: int | None = None
    costo_estimado: float | None = None
    resultado: str = "completada"


@dataclass(frozen=True)
class ResultadoCandado(Generic[T]):
    verificacion: VerificacionConsulta
    valor: T | None = None
    registro: RegistroConsulta | None = None

    @property
    def permitido(self) -> bool:
        return self.verificacion.permitido


class RepositorioConsultas(Protocol):
    async def aceptacion_vigente(self, usuario_id: str, proyecto_id: str) -> Aceptacion | None:
        """La aceptación sin revocar que el usuario otorgó para ese proyecto, si existe."""
        ...

    async def contar_consultas(self, usuario_id: str, desde: datetime, hasta: datetime) -> int:
        """Consultas del usuario (en todos sus proyectos) con desde <= creada_en < hasta."""
        ...

    async def registrar_consulta(self, registro: RegistroConsulta) -> None:
        ...


@dataclass
class RepositorioConsultasEnMemoria:
    """Implementación para pruebas; la de Supabase llega en P2."""

    aceptaciones: list[Aceptacion] = field(default_factory=list)
    consultas: list[RegistroConsulta] = field(default_factory=list)

    async def aceptacion_vigente(self, usuario_id: str, proyecto_id: str) -> Aceptacion | None:
        for aceptacion in self.aceptaciones:
            if (
                aceptacion.proyecto_id == proyecto_id
                and aceptacion.owner_id == usuario_id
                and aceptacion.revocada_en is None
            ):
                return aceptacion
        return None

    async def contar_consultas(self, usuario_id: str, desde: datetime, hasta: datetime) -> int:
        return sum(
            1
            for consulta in self.consultas
            if consulta.owner_id == usuario_id and desde <= consulta.creada_en < hasta
        )

    async def registrar_consulta(self, registro: RegistroConsulta) -> None:
        self.consultas.append(registro)


_PERMITIDO = VerificacionConsulta(
    permitido=True, motivo=None, mensaje="Consulta al modelo permitida.", codigo_http=200
)


class CandadoConsultas:
    """Verifica aceptación y cuota, ejecuta la llamada y la registra.

    Límite conocido: la verificación y el registro no son atómicos; dos consultas
    simultáneas del mismo usuario pueden rebasar la cuota por una.
    """

    def __init__(
        self,
        repositorio: RepositorioConsultas,
        cuota_diaria: int,
        reloj: Callable[[], datetime] = ahora_utc,
        cronometro: Callable[[], float] = time.perf_counter,
    ) -> None:
        if cuota_diaria < 0:
            raise ValueError("La cuota diaria no puede ser negativa")
        self.repositorio = repositorio
        self.cuota_diaria = cuota_diaria
        self.reloj = reloj
        self.cronometro = cronometro

    async def verificar_consulta(self, usuario_id: str, proyecto_id: str) -> VerificacionConsulta:
        if await self.repositorio.aceptacion_vigente(usuario_id, proyecto_id) is None:
            return VerificacionConsulta(
                permitido=False,
                motivo=MOTIVO_SIN_ACEPTACION,
                mensaje=(
                    "No se consultó al modelo: el envío de código al proveedor no está aceptado "
                    "para este proyecto. Se muestra solo el resultado estático."
                ),
                codigo_http=403,
            )
        desde, hasta = limites_del_dia(self.reloj())
        usadas = await self.repositorio.contar_consultas(usuario_id, desde, hasta)
        if usadas >= self.cuota_diaria:
            return VerificacionConsulta(
                permitido=False,
                motivo=MOTIVO_CUOTA_AGOTADA,
                mensaje=(
                    f"No se consultó al modelo: se agotó la cuota diaria de {self.cuota_diaria} "
                    "consultas. Se muestra solo el resultado estático."
                ),
                codigo_http=429,
            )
        return _PERMITIDO

    async def registrar_consulta(
        self,
        usuario_id: str,
        proyecto_id: str,
        *,
        proveedor: str,
        modelo: str,
        tokens_entrada: int | None,
        tokens_salida: int | None,
        costo_estimado: float | None,
        duracion_ms: int,
        resultado: str,
    ) -> RegistroConsulta:
        registro = RegistroConsulta(
            owner_id=usuario_id,
            proyecto_id=proyecto_id,
            proveedor=proveedor,
            modelo=modelo,
            tokens_entrada=tokens_entrada,
            tokens_salida=tokens_salida,
            costo_estimado=costo_estimado,
            duracion_ms=duracion_ms,
            resultado=resultado,
            creada_en=self.reloj(),
        )
        await self.repositorio.registrar_consulta(registro)
        return registro

    async def ejecutar_con_candado(
        self,
        usuario_id: str,
        proyecto_id: str,
        llamada: Callable[[], Awaitable[T]],
        *,
        proveedor: str,
        modelo: str,
        medir_consumo: Callable[[T], Consumo] | None = None,
    ) -> ResultadoCandado[T]:
        """Ejecuta `llamada()` solo si la verificación lo permite.

        `llamada` es una función sin argumentos que devuelve la corrutina (p. ej.
        `lambda: servicio.explain(solicitud)`), para que no se cree nada si se niega.
        Si la llamada lanza una excepción, se registra y se vuelve a lanzar.
        """
        verificacion = await self.verificar_consulta(usuario_id, proyecto_id)
        if not verificacion.permitido:
            return ResultadoCandado(verificacion=verificacion)

        inicio = self.cronometro()
        try:
            valor = await llamada()
        except BaseException as error:
            resultado = (
                "cancelada" if isinstance(error, asyncio.CancelledError)
                else f"error: {type(error).__name__}"
            )
            await self.registrar_consulta(
                usuario_id, proyecto_id, proveedor=proveedor, modelo=modelo,
                tokens_entrada=None, tokens_salida=None, costo_estimado=None,
                duracion_ms=self._milisegundos_desde(inicio), resultado=resultado,
            )
            raise
        duracion_ms = self._milisegundos_desde(inicio)
        try:
            consumo = medir_consumo(valor) if medir_consumo is not None else Consumo()
        except Exception as error:
            # La consulta sí se hizo: se registra aunque no se pueda medir su consumo.
            await self.registrar_consulta(
                usuario_id, proyecto_id, proveedor=proveedor, modelo=modelo,
                tokens_entrada=None, tokens_salida=None, costo_estimado=None,
                duracion_ms=duracion_ms,
                resultado=f"completada; consumo no medido: {type(error).__name__}",
            )
            raise
        registro = await self.registrar_consulta(
            usuario_id, proyecto_id, proveedor=proveedor, modelo=modelo,
            tokens_entrada=consumo.tokens_entrada, tokens_salida=consumo.tokens_salida,
            costo_estimado=consumo.costo_estimado, duracion_ms=duracion_ms,
            resultado=consumo.resultado,
        )
        return ResultadoCandado(verificacion=verificacion, valor=valor, registro=registro)

    def _milisegundos_desde(self, inicio: float) -> int:
        return max(0, round((self.cronometro() - inicio) * 1000))
