"""Menú interactivo del proyecto de renta de bicicletas."""

from bicicletas import SistemaBicicletas, describir_cargo


def crear_sistema_inicial() -> SistemaBicicletas:
    """Crea las estaciones y bicicletas disponibles al abrir el programa."""

    sistema = SistemaBicicletas()
    sistema.registrar_estacion("CENTRO", "Estación Centro", capacidad=3)
    sistema.registrar_estacion("NORTE", "Estación Norte", capacidad=3)
    sistema.registrar_estacion("PARQUE", "Estación Parque", capacidad=2)

    sistema.registrar_bicicleta("B001", "CENTRO")
    sistema.registrar_bicicleta("B002", "CENTRO")
    sistema.registrar_bicicleta("B003", "NORTE")
    sistema.registrar_bicicleta("B004", "PARQUE")
    return sistema


def mostrar_menu() -> None:
    print("\n=== Renta de bicicletas ===")
    print("1. Ver estaciones")
    print("2. Iniciar una renta")
    print("3. Finalizar una renta")
    print("4. Ver rentas activas")
    print("5. Salir")


def mostrar_estaciones(sistema: SistemaBicicletas) -> None:
    print("\nEstaciones disponibles:")
    for estacion in sistema.consultar_estaciones():
        print(
            f"- {estacion['codigo']} | {estacion['nombre']}: "
            f"{estacion['bicicletas']} bicicleta(s) y "
            f"{estacion['lugares']} lugar(es) libre(s)"
        )


def iniciar_renta(sistema: SistemaBicicletas) -> None:
    mostrar_estaciones(sistema)
    usuario = input("\nNombre de la persona: ").strip()
    estacion = input("Código de la estación de origen: ").strip()

    renta = sistema.iniciar_renta(usuario, estacion)
    print(
        f"Renta {renta.numero} iniciada correctamente. "
        f"Se asignó la bicicleta {renta.bicicleta}."
    )
    print("Conserva el número de renta para realizar la devolución.")


def finalizar_renta(sistema: SistemaBicicletas) -> None:
    rentas = sistema.consultar_rentas_activas()
    if not rentas:
        print("\nNo hay rentas activas para finalizar.")
        return

    mostrar_rentas_activas(sistema)
    texto_numero = input("\nNúmero de la renta: ").strip()
    try:
        numero_renta = int(texto_numero)
    except ValueError:
        print("El número de renta debe ser un número entero.")
        return

    mostrar_estaciones(sistema)
    estacion = input("\nCódigo de la estación de destino: ").strip()
    renta = sistema.finalizar_renta(numero_renta, estacion)

    print("\nRenta finalizada correctamente.")
    print(f"Tiempo registrado: {renta.minutos} minuto(s).")
    print("Detalle del cargo:")
    for concepto in describir_cargo(renta.minutos or 0):
        print(f"- {concepto}")
    print(f"Total a pagar: ${renta.cargo:.2f}")


def mostrar_rentas_activas(sistema: SistemaBicicletas) -> None:
    rentas = sistema.consultar_rentas_activas()
    print("\nRentas activas:")
    if not rentas:
        print("- No hay rentas activas.")
        return

    for renta in rentas:
        fecha = renta.inicio.strftime("%d/%m/%Y %H:%M")
        print(
            f"- Renta {renta.numero}: {renta.usuario}, "
            f"bicicleta {renta.bicicleta}, inicio {fecha}"
        )


def ejecutar_menu() -> None:
    sistema = crear_sistema_inicial()
    print("Sistema iniciado con tres estaciones y cuatro bicicletas.")

    while True:
        mostrar_menu()
        opcion = input("Elige una opción: ").strip()

        try:
            if opcion == "1":
                mostrar_estaciones(sistema)
            elif opcion == "2":
                iniciar_renta(sistema)
            elif opcion == "3":
                finalizar_renta(sistema)
            elif opcion == "4":
                mostrar_rentas_activas(sistema)
            elif opcion == "5":
                print("Gracias por usar el sistema.")
                break
            else:
                print("Opción no válida. Escribe un número del 1 al 5.")
        except ValueError as error:
            print(f"No se pudo completar la operación: {error}")


if __name__ == "__main__":
    try:
        ejecutar_menu()
    except (EOFError, KeyboardInterrupt):
        print("\nPrograma cerrado.")

