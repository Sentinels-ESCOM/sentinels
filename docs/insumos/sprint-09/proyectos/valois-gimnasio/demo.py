"""Recorrido de demostración del gimnasio. Uso: python demo.py"""

from datetime import date, datetime

from gimnasio.accesos import Torniquete
from gimnasio.congelamientos import congelar, dias_congelados
from gimnasio.membresias import Gimnasio, OperacionRechazada


def titulo(texto: str) -> None:
    """Imprime un encabezado de sección."""
    print()
    print(f"== {texto} ==")


def intentar_entrada(torniquete: Torniquete, socio_id: str, momento: datetime) -> None:
    """Intenta una entrada e imprime el resultado."""
    acceso = torniquete.registrar_entrada(socio_id, momento)
    estado = "ENTRA" if acceso.permitido else "NO ENTRA"
    print(f"  {momento:%Y-%m-%d %H:%M}  {socio_id}  {estado}  ({acceso.motivo})")


def intentar(descripcion: str, operacion) -> None:
    """Corre una operación e imprime si se aceptó o por qué se rechazó."""
    try:
        resultado = operacion()
    except OperacionRechazada as error:
        print(f"  {descripcion}: RECHAZADO ({error})")
    else:
        print(f"  {descripcion}: OK ({resultado})")


def main() -> None:
    """Corre el recorrido completo con fechas fijas para que la salida sea siempre igual."""
    gym = Gimnasio()
    torniquete = Torniquete(gym)
    hoy = date(2026, 1, 5)

    titulo("1. Inscripciones")
    altas = [
        ("S001", "Ramiro Tejeda", date(1998, 3, 14), "mensual", "basico"),
        ("S002", "Lucía Andrade", date(2001, 7, 2), "trimestral", "total"),
        ("S003", "Emilio Rangel", date(2012, 9, 30), "mensual", "basico"),
    ]
    for socio_id, nombre, nacimiento, plan, acceso in altas:
        try:
            total = gym.inscribir(socio_id, nombre, nacimiento, plan, acceso, hoy)
        except OperacionRechazada as error:
            print(f"  {nombre}, {plan} {acceso}: RECHAZADO ({error})")
        else:
            print(f"  {nombre}, {plan} {acceso}: OK (cobro ${total})")

    titulo("2. Entradas por horario")
    intentar_entrada(torniquete, "S001", datetime(2026, 1, 6, 7, 30))
    intentar_entrada(torniquete, "S001", datetime(2026, 1, 6, 19, 0))
    intentar_entrada(torniquete, "S002", datetime(2026, 1, 6, 19, 0))
    intentar_entrada(torniquete, "S999", datetime(2026, 1, 6, 9, 0))

    titulo("3. Congelamientos")
    intentar("S002 congela 3 días", lambda: congelar(gym, "S002", date(2026, 1, 10), 3))
    intentar("S002 congela 45 días", lambda: congelar(gym, "S002", date(2026, 1, 10), 45))
    intentar("S002 congela 10 días", lambda: congelar(gym, "S002", date(2026, 1, 10), 10).fin)
    intentar_entrada(torniquete, "S002", datetime(2026, 1, 12, 8, 0))
    intentar("S002 congela 7 días más", lambda: congelar(gym, "S002", date(2026, 2, 1), 7).fin)
    intentar("S002 tercer congelamiento", lambda: congelar(gym, "S002", date(2026, 3, 1), 7))
    membresia = gym.buscar("S002").membresia
    print(f"  S002: {dias_congelados(membresia)} días congelados, vence {membresia.vencimiento}")

    titulo("4. Vencimiento y renovación")
    vence = gym.buscar("S001").membresia.vencimiento
    print(f"  S001 vence el {vence}")
    intentar_entrada(torniquete, "S001", datetime(2026, 2, 10, 8, 0))
    intentar(
        "S001 renueva 10 días después de vencer",
        lambda: f"cobro ${gym.renovar('S001', 'mensual', 'basico', date(2026, 2, 13))}",
    )
    intentar_entrada(torniquete, "S001", datetime(2026, 2, 14, 8, 0))
    intentar(
        "S001 renueva 40 días después de vencer",
        lambda: f"cobro ${gym.renovar('S001', 'mensual', 'basico', date(2026, 4, 23))}",
    )

    titulo("5. Resumen")
    entradas = torniquete.entradas_del_dia(date(2026, 1, 6))
    print(f"  Entradas permitidas el 2026-01-06: {len(entradas)}")
    print(f"  Intentos rechazados en total: {len(torniquete.rechazos())}")


if __name__ == "__main__":
    main()
