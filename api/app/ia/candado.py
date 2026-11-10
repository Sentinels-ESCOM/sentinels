"""Candado de consultas al modelo: aceptación por proyecto (RN-09) y cuota diaria (RN-04).

Antes de enviar código al proveedor se verifica que el usuario aceptó el envío para ese
proyecto y se reserva una consulta de su cuota del día (SP5-A09): la reserva cuenta y registra
en una sola operación de la base, así que dos consultas simultáneas no pueden pasar las dos si
solo queda una. Cada consulta reservada queda registrada y se cierra con sus tokens, duración y
resultado (también si falla: el proveedor pudo haber cobrado). El tope de tokens por análisis
(RNF-05) sigue en service.py; aquí no se duplica.
"""

import asyncio
import logging
import os
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from datetime import time as hora_del_dia
from typing import Generic, Protocol, TypeVar
from zoneinfo import ZoneInfo

ZONA_HORARIA_CUOTA = ZoneInfo("America/Mexico_City")
VARIABLE_CUOTA = "LLM_CUOTA_DIARIA_POR_USUARIO"
CUOTA_DIARIA_POR_DEFECTO = 20

MOTIVO_SIN_ACEPTACION = "sin_aceptacion"
MOTIVO_CUOTA_AGOTADA = "cuota_agotada"

# Resultado de una consulta reservada que todavía no se cierra. Sigue contando para la cuota
# aunque nunca se cierre (la API se cayó a la mitad): mejor gastar una consulta que regalarla.
RESULTADO_EN_CURSO = "en_curso"

registro_log = logging.getLogger(__name__)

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
    "claude": (
        "Anthropic Claude, capa comercial: según los términos de uso de la API comercial de Anthropic, "
        "los datos de entrada y salida no se utilizan para entrenar modelos. "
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

    async def reservar_consulta(
        self, reserva: RegistroConsulta, limite: int, desde: datetime, hasta: datetime
    ) -> str | None:
        """Cuenta y registra en UNA operación atómica por usuario (SP5-A09).

        Si el dueño de `reserva` ya tiene `limite` consultas con desde <= creada_en < hasta,
        devuelve None y no registra nada; si no, registra `reserva` (resultado «en_curso») y
        devuelve su id. Dos reservas simultáneas del mismo usuario no pueden ver el mismo conteo.
        """
        ...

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
        """Anota el consumo de una reserva propia que sigue en curso; False si no había cuál."""
        ...

    async def registrar_consulta(self, registro: RegistroConsulta) -> None:
        """Registro directo, sin cuota. `ejecutar_con_candado` ya no lo usa (reserva y cierra)."""
        ...


@dataclass
class RepositorioConsultasEnMemoria:
    """Implementación para pruebas, con la misma garantía de reserva que la función de la base."""

    aceptaciones: list[Aceptacion] = field(default_factory=list)
    consultas: list[RegistroConsulta] = field(default_factory=list)
    # Internos: id de reserva -> índice en `consultas`, y el cerrojo que hace atómica la reserva.
    _reservas: dict[str, int] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )
    _cerrojo: asyncio.Lock = field(
        default_factory=asyncio.Lock, init=False, repr=False, compare=False
    )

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

    async def reservar_consulta(
        self, reserva: RegistroConsulta, limite: int, desde: datetime, hasta: datetime
    ) -> str | None:
        # Mismo papel que pg_advisory_xact_lock en reservar_consulta_ia: contar e insertar sin que
        # otra reserva se meta en medio.
        async with self._cerrojo:
            usadas = await self.contar_consultas(reserva.owner_id, desde, hasta)
            # El viaje a la base. Sin el cerrojo, otra reserva del mismo usuario contaría aquí lo
            # mismo y pasarían las dos (es lo que prueba test_dos_consultas_simultaneas_...).
            await asyncio.sleep(0)
            if usadas >= limite:
                return None
            reserva_id = str(uuid.uuid4())
            self._reservas[reserva_id] = len(self.consultas)
            self.consultas.append(reserva)
            return reserva_id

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
        if resultado == RESULTADO_EN_CURSO:
            raise ValueError("Una consulta no se puede cerrar como «en_curso»")
        indice = self._reservas.get(reserva_id)
        if indice is None or self.consultas[indice].resultado != RESULTADO_EN_CURSO:
            return False
        self.consultas[indice] = replace(
            self.consultas[indice],
            tokens_entrada=tokens_entrada,
            tokens_salida=tokens_salida,
            costo_estimado=costo_estimado,
            duracion_ms=duracion_ms,
            resultado=resultado,
        )
        return True

    async def registrar_consulta(self, registro: RegistroConsulta) -> None:
        self.consultas.append(registro)


_PERMITIDO = VerificacionConsulta(
    permitido=True, motivo=None, mensaje="Consulta al modelo permitida.", codigo_http=200
)

_SIN_ACEPTACION = VerificacionConsulta(
    permitido=False,
    motivo=MOTIVO_SIN_ACEPTACION,
    mensaje=(
        "No se consultó al modelo: el envío de código al proveedor no está aceptado "
        "para este proyecto. Se muestra solo el resultado estático."
    ),
    codigo_http=403,
)


def _cuota_agotada(cuota_diaria: int) -> VerificacionConsulta:
    return VerificacionConsulta(
        permitido=False,
        motivo=MOTIVO_CUOTA_AGOTADA,
        mensaje=(
            f"No se consultó al modelo: se agotó la cuota diaria de {cuota_diaria} "
            "consultas. Se muestra solo el resultado estático."
        ),
        codigo_http=429,
    )


class CandadoConsultas:
    """Verifica la aceptación, reserva una consulta de la cuota, ejecuta la llamada y la cierra.

    Qué se garantiza (SP5-A09): con N consultas simultáneas del mismo usuario y R consultas
    restantes, pasan como máximo R; las demás reciben 429 sin llamar al proveedor. Lo impone la
    base, no la API: `reservar_consulta` del repositorio de Supabase llama a la función
    reservar_consulta_ia (supabase/migrations/20261021150000_sp5_a09_cuota_atomica.sql), que
    cuenta e inserta bajo un candado por usuario. Varias instancias de la API o varios
    procesos no cambian eso.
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
        """Revisión previa, sin reservar: sirve para negar pronto (403/429) sin preparar nada.

        No decide si se llama al proveedor: entre esta revisión y la llamada otra petición puede
        gastar la última consulta. Lo que decide es la reserva de `ejecutar_con_candado`.
        """
        if await self.repositorio.aceptacion_vigente(usuario_id, proyecto_id) is None:
            return _SIN_ACEPTACION
        desde, hasta = limites_del_dia(self.reloj())
        usadas = await self.repositorio.contar_consultas(usuario_id, desde, hasta)
        if usadas >= self.cuota_diaria:
            return _cuota_agotada(self.cuota_diaria)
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
        """Ejecuta `llamada()` solo si hay aceptación y se pudo reservar una consulta.

        `llamada` es una función sin argumentos que devuelve la corrutina (p. ej.
        `lambda: servicio.explain(solicitud)`), para que no se cree nada si se niega.
        La reserva se hace ANTES de llamar al proveedor; después se cierra con el consumo. Si la
        llamada lanza una excepción, la reserva se cierra como error y la excepción sigue.
        """
        if await self.repositorio.aceptacion_vigente(usuario_id, proyecto_id) is None:
            return ResultadoCandado(verificacion=_SIN_ACEPTACION)

        instante = self.reloj()
        desde, hasta = limites_del_dia(instante)
        reserva = RegistroConsulta(
            owner_id=usuario_id,
            proyecto_id=proyecto_id,
            proveedor=proveedor,
            modelo=modelo,
            tokens_entrada=0,
            tokens_salida=0,
            costo_estimado=0.0,
            duracion_ms=0,
            resultado=RESULTADO_EN_CURSO,
            creada_en=instante,
        )
        reserva_id = await self.repositorio.reservar_consulta(
            reserva, self.cuota_diaria, desde, hasta
        )
        if reserva_id is None:
            return ResultadoCandado(verificacion=_cuota_agotada(self.cuota_diaria))

        inicio = self.cronometro()
        try:
            valor = await llamada()
        except BaseException as error:
            resultado = (
                "cancelada" if isinstance(error, asyncio.CancelledError)
                else f"error: {type(error).__name__}"
            )
            await self._cerrar(
                reserva_id, reserva, tokens_entrada=None, tokens_salida=None,
                costo_estimado=None, duracion_ms=self._milisegundos_desde(inicio),
                resultado=resultado,
            )
            raise
        duracion_ms = self._milisegundos_desde(inicio)
        try:
            consumo = medir_consumo(valor) if medir_consumo is not None else Consumo()
        except Exception as error:
            # La consulta sí se hizo: se cierra aunque no se pueda medir su consumo.
            await self._cerrar(
                reserva_id, reserva, tokens_entrada=None, tokens_salida=None,
                costo_estimado=None, duracion_ms=duracion_ms,
                resultado=f"completada; consumo no medido: {type(error).__name__}",
            )
            raise
        registro = await self._cerrar(
            reserva_id, reserva, tokens_entrada=consumo.tokens_entrada,
            tokens_salida=consumo.tokens_salida, costo_estimado=consumo.costo_estimado,
            duracion_ms=duracion_ms, resultado=consumo.resultado,
        )
        return ResultadoCandado(verificacion=_PERMITIDO, valor=valor, registro=registro)

    async def _cerrar(
        self,
        reserva_id: str,
        reserva: RegistroConsulta,
        *,
        tokens_entrada: int | None,
        tokens_salida: int | None,
        costo_estimado: float | None,
        duracion_ms: int,
        resultado: str,
    ) -> RegistroConsulta:
        cerrada = await self.repositorio.cerrar_consulta(
            reserva_id,
            tokens_entrada=tokens_entrada,
            tokens_salida=tokens_salida,
            costo_estimado=costo_estimado,
            duracion_ms=duracion_ms,
            resultado=resultado,
        )
        if not cerrada:
            # La fila sigue «en_curso» y sigue contando; solo se pierde el consumo medido.
            registro_log.warning("No se pudo cerrar la consulta reservada %s", reserva_id)
        return replace(
            reserva,
            tokens_entrada=tokens_entrada,
            tokens_salida=tokens_salida,
            costo_estimado=costo_estimado,
            duracion_ms=duracion_ms,
            resultado=resultado,
        )

    def _milisegundos_desde(self, inicio: float) -> int:
        return max(0, round((self.cronometro() - inicio) * 1000))
