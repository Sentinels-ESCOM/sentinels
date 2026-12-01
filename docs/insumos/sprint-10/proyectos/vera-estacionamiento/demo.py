from __future__ import annotations

from datetime import datetime, timedelta

from parking import ParkingLot


def run_demo() -> None:
    lot = ParkingLot()
    base = datetime(2026, 12, 1, 8, 0, 0)

    print("=== DEMO ESTACIONAMIENTO ===")

    # 1. Entrada normal y duplicada
    print(lot.enter("ABC-123", base).message)
    print(lot.enter("ABC-123", base + timedelta(minutes=5)).message)

    # 2. Estancia dentro de 15 min gratis
    lot.enter("GRT-001", base)
    res_free = lot.exit("GRT-001", base + timedelta(minutes=15))
    print(f"{res_free.message} (fee={res_free.fee})")

    # 3. Estancia con fracción de hora (ej. 65 min -> 2 horas -> $40)
    lot.enter("FRK-002", base)
    res_frac = lot.exit("FRK-002", base + timedelta(minutes=65))
    print(f"{res_frac.message} (fee={res_frac.fee})")

    # 4. Tope diario ($200)
    lot.enter("TOP-999", base)
    res_cap = lot.exit("TOP-999", base + timedelta(hours=12))
    print(f"{res_cap.message} (fee={res_cap.fee})")

    # 5. Llenar capacidad restante (1 ya dentro + 9 nuevos = 10)
    for i in range(1, 10):
        lot.enter(f"CAR-{i:02d}", base + timedelta(minutes=i))
    print("Ocupados:", lot.occupied_count)
    print(lot.enter("FULL-11", base + timedelta(minutes=20)).message)

    # 6. Salida de vehículo no registrado
    print(lot.exit("NOE-404", base + timedelta(minutes=30)).message)


if __name__ == "__main__":
    run_demo()