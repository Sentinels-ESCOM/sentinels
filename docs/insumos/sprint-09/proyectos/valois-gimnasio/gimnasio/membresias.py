"""Socios, planes y membresías del gimnasio.

Aquí viven las altas de socios, la renovación de la membresía y su vencimiento.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta

EDAD_MINIMA = 15
CUOTA_INSCRIPCION = 300
DIAS_SIN_RECARGO_PARA_RENOVAR = 30

MESES_POR_PLAN = {"mensual": 1, "trimestral": 3, "anual": 12}
PRECIO_MENSUAL = {"basico": 450, "total": 650}
DIAS_POR_MES = 30


class OperacionRechazada(Exception):
    """El gimnasio no permite la operación pedida por una regla del negocio."""


@dataclass
class Congelamiento:
    """Un periodo en el que la membresía queda en pausa."""

    inicio: date
    dias: int

    @property
    def fin(self) -> date:
        """Primer día en que la membresía vuelve a estar activa."""
        return self.inicio + timedelta(days=self.dias)

    def cubre(self, dia: date) -> bool:
        """Dice si el día cae dentro del congelamiento."""
        return self.inicio <= dia < self.fin


@dataclass
class Membresia:
    """La membresía de un socio: su plan, su tipo de acceso y sus fechas."""

    plan: str
    acceso: str
    inicio: date
    vencimiento: date
    congelamientos: list[Congelamiento] = field(default_factory=list)

    def vigente_en(self, dia: date) -> bool:
        """La membresía cubre el día (sin contar si está congelada)."""
        return self.inicio <= dia <= self.vencimiento

    def congelada_en(self, dia: date) -> bool:
        """Algún congelamiento cubre el día."""
        return any(c.cubre(dia) for c in self.congelamientos)


@dataclass
class Socio:
    """Una persona inscrita en el gimnasio."""

    socio_id: str
    nombre: str
    fecha_nacimiento: date
    membresia: Membresia | None = None
    pagos: list[int] = field(default_factory=list)

    def edad_en(self, dia: date) -> int:
        """Años cumplidos en el día indicado."""
        nacimiento = self.fecha_nacimiento
        cumplio = (dia.month, dia.day) >= (nacimiento.month, nacimiento.day)
        return dia.year - nacimiento.year - (0 if cumplio else 1)


def precio_del_plan(plan: str, acceso: str) -> int:
    """Precio del plan completo según su duración y su tipo de acceso."""
    if plan not in MESES_POR_PLAN:
        raise OperacionRechazada(f"Plan desconocido: {plan}.")
    if acceso not in PRECIO_MENSUAL:
        raise OperacionRechazada(f"Tipo de acceso desconocido: {acceso}.")
    return MESES_POR_PLAN[plan] * PRECIO_MENSUAL[acceso]


def _nueva_membresia(plan: str, acceso: str, inicio: date) -> Membresia:
    """Arma una membresía que empieza en `inicio` y dura lo que dice el plan."""
    dias = MESES_POR_PLAN[plan] * DIAS_POR_MES
    return Membresia(plan, acceso, inicio, inicio + timedelta(days=dias - 1))


class Gimnasio:
    """El registro de socios del gimnasio, en memoria."""

    def __init__(self) -> None:
        self.socios: dict[str, Socio] = {}

    def buscar(self, socio_id: str) -> Socio:
        """Devuelve el socio o rechaza si no existe."""
        if socio_id not in self.socios:
            raise OperacionRechazada(f"No existe el socio {socio_id}.")
        return self.socios[socio_id]

    def inscribir(
        self, socio_id: str, nombre: str, nacimiento: date, plan: str, acceso: str, hoy: date
    ) -> int:
        """Da de alta a un socio nuevo y devuelve lo que se le cobra."""
        if socio_id in self.socios:
            raise OperacionRechazada(f"El socio {socio_id} ya está inscrito.")
        socio = Socio(socio_id, nombre, nacimiento)
        if socio.edad_en(hoy) < EDAD_MINIMA:
            raise OperacionRechazada(f"No se inscribe a menores de {EDAD_MINIMA} años.")
        total = precio_del_plan(plan, acceso) + CUOTA_INSCRIPCION
        socio.membresia = _nueva_membresia(plan, acceso, hoy)
        socio.pagos.append(total)
        self.socios[socio_id] = socio
        return total

    def renovar(self, socio_id: str, plan: str, acceso: str, hoy: date) -> int:
        """Renueva la membresía y devuelve lo que se cobra.

        Si todavía está vigente, el periodo nuevo empieza al día siguiente del vencimiento.
        Si ya venció, empieza hoy; y si pasaron más de 30 días, se cobra otra vez la inscripción.
        """
        socio = self.buscar(socio_id)
        anterior = socio.membresia
        total = precio_del_plan(plan, acceso)
        if anterior is not None and hoy <= anterior.vencimiento:
            inicio = anterior.vencimiento + timedelta(days=1)
        else:
            inicio = hoy
            dias_vencida = None if anterior is None else (hoy - anterior.vencimiento).days
            if dias_vencida is None or dias_vencida > DIAS_SIN_RECARGO_PARA_RENOVAR:
                total += CUOTA_INSCRIPCION
        socio.membresia = _nueva_membresia(plan, acceso, inicio)
        socio.pagos.append(total)
        return total
