"""Congelamiento de membresías: pausar la membresía unos días sin perderlos."""

from datetime import date, timedelta

from gimnasio.membresias import Congelamiento, Gimnasio, Membresia, OperacionRechazada

DIAS_MINIMOS = 7
DIAS_MAXIMOS = 30
CONGELAMIENTOS_POR_ANIO = 2
DIAS_POR_ANIO_DE_MEMBRESIA = 365


def anio_de_membresia(membresia: Membresia, dia: date) -> int:
    """Número de año de la membresía en que cae el día (0 = el primero)."""
    return (dia - membresia.inicio).days // DIAS_POR_ANIO_DE_MEMBRESIA


def congelamientos_del_anio(membresia: Membresia, dia: date) -> int:
    """Cuántos congelamientos empezaron en el mismo año de membresía que el día."""
    anio = anio_de_membresia(membresia, dia)
    inicios = [c.inicio for c in membresia.congelamientos]
    return sum(1 for inicio in inicios if anio_de_membresia(membresia, inicio) == anio)


def congelar(gimnasio: Gimnasio, socio_id: str, inicio: date, dias: int) -> Congelamiento:
    """Congela la membresía del socio y recorre su vencimiento los mismos días."""
    socio = gimnasio.buscar(socio_id)
    membresia = socio.membresia
    if membresia is None or not membresia.vigente_en(inicio):
        raise OperacionRechazada("Solo se congela una membresía vigente.")
    if dias < DIAS_MINIMOS or dias > DIAS_MAXIMOS:
        raise OperacionRechazada(
            f"Un congelamiento dura entre {DIAS_MINIMOS} y {DIAS_MAXIMOS} días."
        )
    if congelamientos_del_anio(membresia, inicio) >= CONGELAMIENTOS_POR_ANIO:
        raise OperacionRechazada(
            f"Máximo {CONGELAMIENTOS_POR_ANIO} congelamientos por año de membresía."
        )
    nuevo = Congelamiento(inicio, dias)
    for previo in membresia.congelamientos:
        if nuevo.inicio < previo.fin and previo.inicio < nuevo.fin:
            raise OperacionRechazada("El congelamiento se encima con otro.")
    membresia.congelamientos.append(nuevo)
    membresia.vencimiento += timedelta(days=dias)
    return nuevo


def dias_congelados(membresia: Membresia) -> int:
    """Total de días congelados de la membresía."""
    return sum(c.dias for c in membresia.congelamientos)
