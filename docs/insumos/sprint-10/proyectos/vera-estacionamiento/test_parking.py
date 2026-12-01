from __future__ import annotations

from datetime import datetime, timedelta

from parking import ParkingLot


BASE_TIME = datetime(2026, 12, 1, 9, 0, 0)


def test_rule_1_entry_and_duplicate_rejected() -> None:
    lot = ParkingLot()
    first = lot.enter("XYZ-111", BASE_TIME)
    duplicate = lot.enter("XYZ-111", BASE_TIME + timedelta(minutes=10))

    assert first.ok is True
    assert lot.is_parked("XYZ-111") is True
    assert duplicate.ok is False


def test_rule_2_capacity_limit_of_10() -> None:
    lot = ParkingLot()
    for i in range(10):
        res = lot.enter(f"PLT-{i:02d}", BASE_TIME + timedelta(minutes=i))
        assert res.ok is True

    overflow = lot.enter("PLT-10", BASE_TIME + timedelta(minutes=15))
    assert overflow.ok is False
    assert lot.occupied_count == 10


def test_rule_3_free_first_15_minutes() -> None:
    lot = ParkingLot()
    lot.enter("FRZ-100", BASE_TIME)
    res = lot.exit("FRZ-100", BASE_TIME + timedelta(minutes=15))

    assert res.ok is True
    assert res.fee == 0


def test_rule_4_hourly_rate_and_fraction() -> None:
    lot = ParkingLot()
    lot.enter("HRL-200", BASE_TIME)
    # 16 minutos -> 1 hora o fracción -> $20
    res_16m = lot.exit("HRL-200", BASE_TIME + timedelta(minutes=16))
    assert res_16m.ok is True
    assert res_16m.fee == 20

    lot.enter("HRL-201", BASE_TIME)
    # 61 minutos -> 2 horas o fracción -> $40
    res_61m = lot.exit("HRL-201", BASE_TIME + timedelta(minutes=61))
    assert res_61m.ok is True
    assert res_61m.fee == 40


def test_rule_5_daily_cap_200() -> None:
    lot = ParkingLot()
    lot.enter("CAP-300", BASE_TIME)
    # 15 horas -> 15 * $20 = $300, topado a $200
    res = lot.exit("CAP-300", BASE_TIME + timedelta(hours=15))

    assert res.ok is True
    assert res.fee == 200


def test_rule_6_exit_requires_active_entry() -> None:
    lot = ParkingLot()
    res = lot.exit("GHOST-0", BASE_TIME + timedelta(minutes=30))

    assert res.ok is False
    assert res.fee == 0