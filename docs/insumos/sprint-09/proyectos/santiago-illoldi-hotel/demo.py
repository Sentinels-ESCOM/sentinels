"""Demostración del hotel: reserva, rechazos y cancelaciones con fechas fijas."""
from datetime import date, datetime

from hotel.modelos import Habitacion, ReservacionRechazada
from hotel.reservas import Hotel


def intentar(descripcion, accion):
    """Ejecuta una acción e imprime si se aceptó o por qué se rechazó."""
    try:
        resultado = accion()
        print(f"[OK]       {descripcion} -> {resultado}")
        return resultado
    except ReservacionRechazada as error:
        print(f"[RECHAZO]  {descripcion} -> {error}")
        return None


def main():
    hotel = Hotel([Habitacion(101, "sencilla"), Habitacion(201, "doble"), Habitacion(301, "suite")])

    print("== Reservaciones fuera de temporada alta ==")
    r1 = intentar(
        "Ana Torres, doble 201, 3 al 6 de marzo, 2 personas",
        lambda: hotel.reservar("Ana Torres", 201, date(2027, 3, 3), date(2027, 3, 6), 2),
    )
    intentar(
        "Beto Ríos, doble 201, 5 al 8 de marzo (se traslapa)",
        lambda: hotel.reservar("Beto Ríos", 201, date(2027, 3, 5), date(2027, 3, 8), 2),
    )
    intentar(
        "Carla Soto, sencilla 101, 3 personas (no caben)",
        lambda: hotel.reservar("Carla Soto", 101, date(2027, 3, 3), date(2027, 3, 5), 3),
    )
    intentar(
        "Dani Luna, suite 301, 20 noches",
        lambda: hotel.reservar("Dani Luna", 301, date(2027, 3, 1), date(2027, 3, 21), 2),
    )

    print("\n== Estancia larga (7 noches o más con 10 % de descuento) ==")
    intentar(
        "Elena Vega, sencilla 101, 7 noches",
        lambda: hotel.reservar("Elena Vega", 101, date(2027, 4, 1), date(2027, 4, 8), 1),
    )

    print("\n== Temporada alta (recargo de 30 % y mínimo de 3 noches) ==")
    intentar(
        "Félix Mora, suite 301, 1 noche en diciembre",
        lambda: hotel.reservar("Félix Mora", 301, date(2026, 12, 20), date(2026, 12, 21), 2),
    )
    intentar(
        "Félix Mora, suite 301, 3 noches en diciembre",
        lambda: hotel.reservar("Félix Mora", 301, date(2026, 12, 20), date(2026, 12, 23), 2),
    )

    print("\n== Límite de reservaciones activas por huésped ==")
    intentar("Gaby Pina, 1.ª", lambda: hotel.reservar("Gaby Pina", 101, date(2027, 5, 1), date(2027, 5, 3), 1))
    intentar("Gaby Pina, 2.ª", lambda: hotel.reservar("Gaby Pina", 101, date(2027, 6, 1), date(2027, 6, 3), 1))
    intentar("Gaby Pina, 3.ª", lambda: hotel.reservar("Gaby Pina", 101, date(2027, 9, 1), date(2027, 9, 3), 1))

    print("\n== Cancelaciones ==")
    if r1:
        intentar(
            "Cancelar folio de Ana con 5 días de anticipación",
            lambda: hotel.cancelar(r1.folio, datetime(2027, 2, 26, 10, 0)),
        )
    r2 = intentar(
        "Hugo Ibarra, doble 201, 10 al 12 de abril",
        lambda: hotel.reservar("Hugo Ibarra", 201, date(2027, 4, 10), date(2027, 4, 12), 2),
    )
    if r2:
        intentar(
            "Cancelar folio de Hugo un día antes de llegar",
            lambda: hotel.cancelar(r2.folio, datetime(2027, 4, 9, 12, 0)),
        )


if __name__ == "__main__":
    main()
