"""Candado de consultas al modelo: aceptación por proyecto (RN-09) y cuota diaria (RN-04).

Antes de enviar código al proveedor se verifica que el usuario aceptó el envío para ese
proyecto y se reserva una consulta de su cuota del día (SP5-A09): la reserva cuenta y registra
en una sola operación de la base, así que dos consultas simultáneas no pueden pasar las dos si
solo queda una. Cada consulta reservada queda registrada y se cierra con sus tokens, duración y
resultado (también si falla: sirve para medir). El tope de tokens por análisis (RNF-05) sigue en
service.py; aquí no se duplica.

Qué cuenta contra la cuota (S033-P2, PA-032.2, ADR-0012): toda consulta del día salvo las que
cerraron como «error: …» (proveedor caído, tiempo agotado, error interno, respuesta inválida). Sí
cuentan «en_curso» (incluida una reserva huérfana), «cancelada» y toda «completada…». Para que
fallar a propósito no sea gratis, con CUOTA_TOPE_FALLIDAS (20) fallidas en el día ya no se reserva.
La misma regla vive en la base (consulta_ia_cuenta y reservar_consulta_ia, migración
20261111190000_sp8_pa032_cuota_fallida.sql) y en el conteo de PostgREST (supabase.py).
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

from .respaldo import con_proveedores_aceptados, proveedores_de_aceptacion

ZONA_HORARIA_CUOTA = ZoneInfo("America/Mexico_City")
VARIABLE_CUOTA = "LLM_CUOTA_DIARIA_POR_USUARIO"
CUOTA_DIARIA_POR_DEFECTO = 20

VARIABLE_TOPE_FALLIDAS = "CUOTA_TOPE_FALLIDAS"
TOPE_FALLIDAS_POR_DEFECTO = 20

MOTIVO_SIN_ACEPTACION = "sin_aceptacion"
MOTIVO_CUOTA_AGOTADA = "cuota_agotada"
# Mismo nombre que el código que se propone para el contrato v0.8 (SP8-A14, Jessica).
MOTIVO_INTENTOS_AGOTADOS = "ia_intentos_agotados"
MENSAJE_INTENTOS_AGOTADOS = (
    "Hoy hubo demasiados intentos fallidos con la IA. Vuelve a intentarlo mañana."
)

# Resultado de una consulta reservada que todavía no se cierra. Sigue contando para la cuota
# aunque nunca se cierre (la API se cayó a la mitad): mejor gastar una consulta que regalarla.
RESULTADO_EN_CURSO = "en_curso"

# Prefijo de los cierres que NO cuentan contra la cuota. Única definición en Python; la base usa
# `like 'error:%'` (consulta_ia_cuenta) y PostgREST `like.error:*`.
PREFIJO_FALLIDA = "error:"


def consulta_cuenta(resultado: str) -> bool:
    """True si una consulta con este `resultado` cuenta contra la cuota diaria (ADR-0012)."""
    return not resultado.startswith(PREFIJO_FALLIDA)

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

# S043-P1 (ADR-0014): cuando hay proveedor de respaldo, la aceptación nombra a los dos y dice qué
# hace cada uno con los datos. Gemini en capa gratuita puede usar el código para mejorar sus modelos.
DESCRIPCION_PARA_ACEPTACION_COMPUESTA = {
    "claude": (
        "Anthropic Claude",
        "capa comercial: según los términos de uso de la API comercial de Anthropic, los datos de "
        "entrada y salida no se utilizan para entrenar modelos",
    ),
    "gemini": (
        "Google Gemini",
        "capa gratuita: según los términos de Google para servicios sin pago, el código enviado "
        "puede usarse para mejorar sus productos y sus modelos, y puede ser revisado por personas",
    ),
}


def uso_de_datos_de(clave: str) -> str | None:
    """El texto que el usuario ve al aceptar «claude» o «claude+gemini»; None si no hay texto.

    Un proveedor sin texto no se puede aceptar (SP3-A08.3), tampoco dentro de una compuesta.
    """
    if clave in USO_DE_DATOS_POR_PROVEEDOR:
        return USO_DE_DATOS_POR_PROVEEDOR[clave]
    from .respaldo import SEPARADOR_ACEPTACION

    partes = [p.strip().lower() for p in clave.split(SEPARADOR_ACEPTACION)]
    if len(partes) != 2 or partes[0] == partes[1]:
        return None
    principal = DESCRIPCION_PARA_ACEPTACION_COMPUESTA.get(partes[0])
    respaldo = DESCRIPCION_PARA_ACEPTACION_COMPUESTA.get(partes[1])
    if principal is None or respaldo is None:
        return None
    return (
        f"Principal: {principal[0]}, {principal[1]}. "
        f"Respaldo: si {principal[0]} no responde, la misma consulta se envía una sola vez a "
        f"{respaldo[0]}, {respaldo[1]}. "
        "No envíes datos personales ni secretos."
    )


def proveedor_de_aceptacion() -> str:
    """Lo que hoy se ofrece aceptar: el principal, o «principal+respaldo» si hay respaldo."""
    from .factory import proveedor_base, proveedor_respaldo_configurado
    from .respaldo import clave_de_aceptacion

    principal = proveedor_base()
    return clave_de_aceptacion(principal, proveedor_respaldo_configurado(principal))


T = TypeVar("T")


def proveedor_configurado() -> str:
    """El proveedor vigente, con la misma regla que factory.py: el que eligió un administrador
    (SP9-A04) o, si no hay, LLM_PROVEEDOR (simulado por defecto)."""
    from .factory import proveedor_base

    return proveedor_base()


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


def cuota_diaria_vigente() -> int:
    """La cuota diaria que aplica ahora: la que fijó un administrador (SP9-A04) o la del entorno."""
    from app import configuracion

    fijada = configuracion.vigente().consultas_ia_por_dia
    return fijada if fijada is not None else cuota_diaria_desde_entorno()


def tope_fallidas_desde_entorno() -> int:
    """Cuántas consultas fallidas por día se toleran; vacía o ausente = 20. Mínimo 1."""
    valor = os.getenv(VARIABLE_TOPE_FALLIDAS)
    if valor is None or not valor.strip():
        return TOPE_FALLIDAS_POR_DEFECTO
    try:
        tope = int(valor.strip())
    except ValueError:
        raise ConfiguracionInvalidaError(
            f"{VARIABLE_TOPE_FALLIDAS} debe ser un número entero mayor o igual a 1; se recibió {valor!r}."
        ) from None
    if tope < 1:
        # Con 0 ninguna consulta pasaría nunca (0 fallidas ya alcanzan el tope).
        raise ConfiguracionInvalidaError(
            f"{VARIABLE_TOPE_FALLIDAS} debe ser mayor o igual a 1; se recibió {tope}."
        )
    return tope


class IntentosFallidosAgotados(Exception):
    """La reserva se negó: el usuario ya tiene el tope de consultas fallidas en el día."""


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
        """Consultas que cuentan (`consulta_cuenta`) del usuario, en todos sus proyectos, con
        desde <= creada_en < hasta."""
        ...

    async def contar_fallidas(self, usuario_id: str, desde: datetime, hasta: datetime) -> int:
        """Consultas del usuario cerradas como «error: …» con desde <= creada_en < hasta."""
        ...

    async def reservar_consulta(
        self,
        reserva: RegistroConsulta,
        limite: int,
        desde: datetime,
        hasta: datetime,
        tope_fallidas: int | None = None,
    ) -> str | None:
        """Cuenta y registra en UNA operación atómica por usuario (SP5-A09, S033-P2).

        Si el dueño de `reserva` ya tiene `limite` consultas que cuentan con desde <= creada_en <
        hasta, devuelve None y no registra nada. Si tiene `tope_fallidas` fallidas en esa ventana,
        levanta IntentosFallidosAgotados y no registra nada. Si no, registra `reserva`
        («en_curso») y devuelve su id. Dos reservas simultáneas del mismo usuario no pueden ver el
        mismo conteo.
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

    def _del_dia(self, usuario_id: str, desde: datetime, hasta: datetime) -> list[RegistroConsulta]:
        return [
            consulta
            for consulta in self.consultas
            if consulta.owner_id == usuario_id and desde <= consulta.creada_en < hasta
        ]

    async def contar_consultas(self, usuario_id: str, desde: datetime, hasta: datetime) -> int:
        return sum(1 for c in self._del_dia(usuario_id, desde, hasta) if consulta_cuenta(c.resultado))

    async def contar_fallidas(self, usuario_id: str, desde: datetime, hasta: datetime) -> int:
        return sum(
            1 for c in self._del_dia(usuario_id, desde, hasta) if not consulta_cuenta(c.resultado)
        )

    async def reservar_consulta(
        self,
        reserva: RegistroConsulta,
        limite: int,
        desde: datetime,
        hasta: datetime,
        tope_fallidas: int | None = None,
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
            if (
                tope_fallidas is not None
                and await self.contar_fallidas(reserva.owner_id, desde, hasta) >= tope_fallidas
            ):
                raise IntentosFallidosAgotados()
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


_INTENTOS_AGOTADOS = VerificacionConsulta(
    permitido=False,
    motivo=MOTIVO_INTENTOS_AGOTADOS,
    mensaje=MENSAJE_INTENTOS_AGOTADOS,
    codigo_http=429,
)


def mensaje_de_negacion(
    verificacion: VerificacionConsulta, mensajes_por_codigo: dict[int, str]
) -> str:
    """El texto para el usuario de una negación del candado.

    Las rutas tienen su texto por código HTTP (403 y 429). El tope de fallidas también es 429, pero
    con su propio mensaje: el código no basta para distinguirlo de la cuota agotada.
    """
    if verificacion.motivo == MOTIVO_INTENTOS_AGOTADOS:
        return verificacion.mensaje
    return mensajes_por_codigo.get(verificacion.codigo_http, verificacion.mensaje)


class CandadoConsultas:
    """Verifica la aceptación, reserva una consulta de la cuota, ejecuta la llamada y la cierra.

    Qué se garantiza (SP5-A09): con N consultas simultáneas del mismo usuario y R consultas
    restantes, pasan como máximo R; las demás reciben 429 sin llamar al proveedor. Lo impone la
    base, no la API: `reservar_consulta` del repositorio de Supabase llama a la función
    reservar_consulta_ia (supabase/migrations/20261021150000_sp5_a09_cuota_atomica.sql), que
    cuenta e inserta bajo un candado por usuario. Varias instancias de la API o varios
    procesos no cambian eso.

    S033-P2: las consultas que cierran como «error: …» no cuentan contra la cuota; con
    `tope_fallidas` fallidas en el día la reserva se niega (429 propio) sin llamar al proveedor.
    """

    def __init__(
        self,
        repositorio: RepositorioConsultas,
        cuota_diaria: int,
        reloj: Callable[[], datetime] = ahora_utc,
        cronometro: Callable[[], float] = time.perf_counter,
        tope_fallidas: int | None = None,
    ) -> None:
        if cuota_diaria < 0:
            raise ValueError("La cuota diaria no puede ser negativa")
        if tope_fallidas is None:
            tope_fallidas = tope_fallidas_desde_entorno()
        if tope_fallidas < 1:
            raise ValueError("El tope de consultas fallidas debe ser mayor o igual a 1")
        self.repositorio = repositorio
        self.cuota_diaria = cuota_diaria
        self.tope_fallidas = tope_fallidas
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
        fallidas = await self.repositorio.contar_fallidas(usuario_id, desde, hasta)
        if fallidas >= self.tope_fallidas:
            return _INTENTOS_AGOTADOS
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
        llamada lanza una excepción, la reserva se cierra como «error: <Tipo>» (no cuenta contra la
        cuota) o «cancelada» (sí cuenta) y la excepción sigue.
        """
        aceptacion = await self.repositorio.aceptacion_vigente(usuario_id, proyecto_id)
        if aceptacion is None:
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
        try:
            reserva_id = await self.repositorio.reservar_consulta(
                reserva, self.cuota_diaria, desde, hasta, self.tope_fallidas
            )
        except IntentosFallidosAgotados:
            return ResultadoCandado(verificacion=_INTENTOS_AGOTADOS)
        if reserva_id is None:
            return ResultadoCandado(verificacion=_cuota_agotada(self.cuota_diaria))

        inicio = self.cronometro()
        try:
            # S043-P1: el envoltorio de respaldo solo usa los proveedores que esta aceptación incluye.
            with con_proveedores_aceptados(proveedores_de_aceptacion(aceptacion.proveedor)):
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
