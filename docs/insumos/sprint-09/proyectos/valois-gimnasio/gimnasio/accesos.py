"""Registro de entradas al gimnasio (el torniquete de la recepción)."""

from dataclasses import dataclass
from datetime import date, datetime, time

from gimnasio.membresias import Gimnasio, OperacionRechazada, Socio

HORARIO_POR_ACCESO = {
    "basico": (time(6, 0), time(16, 0)),
    "total": (time(5, 0), time(23, 0)),
}


@dataclass
class Acceso:
    """Un intento de entrada, permitido o no, con su motivo."""

    socio_id: str
    momento: datetime
    permitido: bool
    motivo: str


def motivo_de_rechazo(socio: Socio, momento: datetime) -> str | None:
    """Devuelve por qué no puede entrar el socio, o None si sí puede."""
    membresia = socio.membresia
    dia = momento.date()
    if membresia is None or not membresia.vigente_en(dia):
        return "membresía vencida"
    if membresia.congelada_en(dia):
        return "membresía congelada"
    abre, cierra = HORARIO_POR_ACCESO[membresia.acceso]
    if not abre <= momento.time() < cierra:
        return f"fuera del horario del plan {membresia.acceso}"
    return None


class Torniquete:
    """Valida cada entrada y guarda la bitácora de intentos."""

    def __init__(self, gimnasio: Gimnasio) -> None:
        self.gimnasio = gimnasio
        self.bitacora: list[Acceso] = []

    def registrar_entrada(self, socio_id: str, momento: datetime) -> Acceso:
        """Registra el intento de entrada y dice si se permitió."""
        try:
            socio = self.gimnasio.buscar(socio_id)
        except OperacionRechazada:
            acceso = Acceso(socio_id, momento, False, "socio no registrado")
        else:
            motivo = motivo_de_rechazo(socio, momento)
            acceso = Acceso(socio_id, momento, motivo is None, motivo or "permitido")
        self.bitacora.append(acceso)
        return acceso

    def entradas_del_dia(self, dia: date) -> list[Acceso]:
        """Las entradas permitidas en un día, en el orden en que pasaron."""
        return [a for a in self.bitacora if a.permitido and a.momento.date() == dia]

    def rechazos(self) -> list[Acceso]:
        """Todos los intentos rechazados."""
        return [a for a in self.bitacora if not a.permitido]
