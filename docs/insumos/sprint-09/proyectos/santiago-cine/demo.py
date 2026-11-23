"""Demostración interactiva y automatizada del sistema de taquilla de cine.

Ejecutar con:
    python demo.py
"""

from datetime import datetime, timedelta

from cine.asientos import AsientoNoDisponibleError, MapaAsientos
from cine.boletos import (
    ClasificacionEdadError,
    FuncionNoDisponibleError,
    LimiteBoletosExcedidoError,
    vender_boletos,
)
from cine.funciones import Clasificacion, Funcion, Pelicula, Sala, TipoSala


def main() -> None:
    print("=" * 65)
    print("       SISTEMA DE TAQUILLA Y BOLETERÍA - CINE SENTINELS       ")
    print("=" * 65)

    # 1. Configuración de salas y películas
    sala_trad = Sala(numero=1, tipo=TipoSala.TRADICIONAL, filas=4, columnas=6)  # 24 asientos
    sala_vip = Sala(numero=2, tipo=TipoSala.VIP, filas=3, columnas=4)           # 12 asientos

    peli_aventura = Pelicula("PEL-01", "La Aventura Cósmica", 120, Clasificacion.B)
    peli_terror = Pelicula("PEL-02", "Susurros en la Oscuridad", 105, Clasificacion.C)

    # Fecha simulada de prueba: un miércoles a las 17:00
    # 2026-11-18 fue miércoles (weekday == 2)
    momento_actual = datetime(2026, 11, 18, 17, 0, 0)
    print(f"\n[HORA TAQUILLA]: {momento_actual.strftime('%A %Y-%m-%d %H:%M')} (Miércoles de Cine)\n")

    # Funciones disponibles
    f1 = Funcion("FNC-101", peli_aventura, sala_trad, momento_actual + timedelta(hours=2))
    f2 = Funcion("FNC-202", peli_terror, sala_vip, momento_actual + timedelta(hours=3))
    f3_tarde = Funcion("FNC-303", peli_aventura, sala_trad, momento_actual + timedelta(minutes=3))

    mapa_f1 = MapaAsientos(sala_trad.filas, sala_trad.columnas)
    mapa_f1.poner_en_mantenimiento("B3")  # Asiento B3 descompuesto

    print("--- 1. CARTELERA Y FUNCIONES PROGRAMADAS ---")
    print(f" • [F1] '{f1.pelicula.titulo}' ({f1.pelicula.clasificacion.value}) | Sala {f1.sala.numero} ({f1.sala.tipo.value}) | Inicio: {f1.horario.strftime('%H:%M')}")
    print(f" • [F2] '{f2.pelicula.titulo}' ({f2.pelicula.clasificacion.value}) | Sala {f2.sala.numero} ({f2.sala.tipo.value}) | Inicio: {f2.horario.strftime('%H:%M')}")
    print(f" • Asientos disponibles en Sala 1: {mapa_f1.conteo_disponibles()} de {sala_trad.capacidad_total} (B3 en mantenimiento)")

    # 2. Venta exitosa en miércoles con descuento
    print("\n--- 2. COMPRA VÁLIDA CON DESCUENTO DE MIÉRCOLES (RN-04) ---")
    ticket1 = vender_boletos(
        funcion=f1,
        mapa_asientos=mapa_f1,
        codigos_asientos=["A1", "A2"],
        edades_asistentes=[25, 22],
        momento_compra=momento_actual,
        folio_venta="FOL-00101",
    )
    print(f" ¡Venta Exitosa! Folio: {ticket1.folio}")
    print(f" Película: {ticket1.titulo_pelicula} ({ticket1.tipo_sala})")
    print(f" Asientos asignados: {[b.codigo_asiento for b in ticket1.boletos]}")
    print(f" Subtotal base: ${ticket1.subtotal:.2f}")
    print(f" Descuento aplicado (30% Miércoles Tradicional): -${ticket1.descuento_total:.2f}")
    print(f" IVA desglosado (16%): ${ticket1.iva:.2f}")
    print(f" Total a pagar: ${ticket1.total:.2f}")

    # 3. Violación de RN-01: Exceder límite de boletos por compra (máximo 8)
    print("\n--- 3. PRUEBA DE RECHAZO: MÁS DE 8 BOLETOS POR COMPRA (RN-01) ---")
    try:
        asientos_nueve = ["A3", "A4", "A5", "A6", "B1", "B2", "B4", "B5", "B6"]
        edades_nueve = [20] * 9
        vender_boletos(f1, mapa_f1, asientos_nueve, edades_nueve, momento_actual)
    except LimiteBoletosExcedidoError as e:
        print(f" [RECHAZADA CORRECTAMENTE]: {e}")

    # 4. Violación de RN-05: Asiento ya ocupado o en mantenimiento
    print("\n--- 4. PRUEBA DE RECHAZO: ASIENTO YA OCUPADO O EN MANTENIMIENTO (RN-05) ---")
    try:
        # A1 ya fue comprado en el paso 2
        vender_boletos(f1, mapa_f1, ["A1"], [30], momento_actual)
    except AsientoNoDisponibleError as e:
        print(f" [RECHAZADA CORRECTAMENTE]: {e}")

    try:
        # B3 está en mantenimiento
        vender_boletos(f1, mapa_f1, ["B3"], [30], momento_actual)
    except AsientoNoDisponibleError as e:
        print(f" [RECHAZADA CORRECTAMENTE]: {e}")

    # 5. Violación de RN-03: Menor de edad en función clasificación C
    print("\n--- 5. PRUEBA DE RECHAZO: MENOR DE EDAD EN CLASIFICACIÓN C (RN-03) ---")
    mapa_f2 = MapaAsientos(sala_vip.filas, sala_vip.columnas)
    try:
        vender_boletos(
            funcion=f2,
            mapa_asientos=mapa_f2,
            codigos_asientos=["A1", "A2"],
            edades_asistentes=[30, 16],  # 16 años viola Clasificación C
            momento_compra=momento_actual,
        )
    except ClasificacionEdadError as e:
        print(f" [RECHAZADA CORRECTAMENTE]: {e}")

    # 6. Violación de RN-02: Venta a menos de 5 minutos de inicio
    print("\n--- 6. PRUEBA DE RECHAZO: FUNCIÓN CON MENOS DE 5 MINUTOS (RN-02) ---")
    mapa_f3 = MapaAsientos(sala_trad.filas, sala_trad.columnas)
    try:
        vender_boletos(
            funcion=f3_tarde,  # Inicia en 3 minutos
            mapa_asientos=mapa_f3,
            codigos_asientos=["C1"],
            edades_asistentes=[25],
            momento_compra=momento_actual,
        )
    except FuncionNoDisponibleError as e:
        print(f" [RECHAZADA CORRECTAMENTE]: {e}")

    print("\n" + "=" * 65)
    print("      DEMOSTRACIÓN FINALIZADA - TODAS LAS REGLAS VALIDADAS     ")
    print("=" * 65)


if __name__ == "__main__":
    main()
