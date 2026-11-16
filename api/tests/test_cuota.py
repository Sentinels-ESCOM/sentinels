"""GET /cuota (SP5-A09.2): {usadas, limite, restantes} del usuario de la sesión, con dos cuentas."""

from datetime import datetime, timezone

import pytest

from app.ia.candado import RegistroConsulta
from app.rutas.cuota import reloj_de_la_cuota
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
PROYECTO_BETO = "22222222-2222-4222-8222-222222222222"
ANA = con_token("token-ana")
BETO = con_token("token-beto")

# 2026-10-21 18:00 UTC = 12:00 en la Ciudad de México.
MEDIODIA = datetime(2026, 10, 21, 18, 0, tzinfo=timezone.utc)
# 2026-10-21 05:30 UTC = 23:30 del 20-oct en México: es de ayer.
AYER_EN_MEXICO = datetime(2026, 10, 21, 5, 30, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def entorno(monkeypatch, cliente, falso):
    monkeypatch.delenv("LLM_CUOTA_DIARIA_POR_USUARIO", raising=False)

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    cliente.app.dependency_overrides[reloj_de_la_cuota] = lambda: MEDIODIA
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.agregar_proyecto("beto-id", PROYECTO_BETO)


def consulta(owner_id, proyecto_id, creada_en=MEDIODIA, resultado="completada"):
    return RegistroConsulta(
        owner_id=owner_id, proyecto_id=proyecto_id, proveedor="simulado",
        modelo="determinista-v1", tokens_entrada=10, tokens_salida=5, costo_estimado=0.0,
        duracion_ms=12, resultado=resultado, creada_en=creada_en,
    )


def test_dos_completadas_y_tres_fallidas_dan_usadas_2(cliente, falso):
    """S033-P2 (PA-032.2): las consultas cerradas como «error: …» no se cuentan como usadas."""
    falso.consultas += [
        consulta("ana-id", PROYECTO_ANA),
        consulta("ana-id", PROYECTO_ANA, resultado="error: ProviderUnavailableError"),
        consulta("ana-id", PROYECTO_ANA),
        consulta("ana-id", PROYECTO_ANA, resultado="error: TimeoutError"),
        consulta("ana-id", PROYECTO_ANA, resultado="error: sin_respuesta"),
    ]

    r = cliente.get("/cuota", headers=ANA)

    assert r.status_code == 200
    assert r.json() == {"usadas": 2, "limite": 20, "restantes": 18}


def test_una_cancelada_si_se_cuenta_como_usada(cliente, falso):
    falso.consultas += [consulta("ana-id", PROYECTO_ANA, resultado="cancelada")]

    assert cliente.get("/cuota", headers=ANA).json() == {"usadas": 1, "limite": 20, "restantes": 19}


def test_ana_con_dos_consultas_y_limite_20_ve_2_20_18(cliente, falso):
    falso.consultas += [consulta("ana-id", PROYECTO_ANA), consulta("ana-id", PROYECTO_ANA)]

    r = cliente.get("/cuota", headers=ANA)

    assert r.status_code == 200
    assert r.json() == {"usadas": 2, "limite": 20, "restantes": 18}


def test_dos_cuentas_beto_ve_lo_suyo_y_no_lo_de_ana(cliente, falso):
    falso.consultas += [
        consulta("ana-id", PROYECTO_ANA),
        consulta("ana-id", PROYECTO_ANA),
        consulta("ana-id", PROYECTO_ANA),
        consulta("beto-id", PROYECTO_BETO),
    ]

    ana = cliente.get("/cuota", headers=ANA)
    beto = cliente.get("/cuota", headers=BETO)

    assert ana.json() == {"usadas": 3, "limite": 20, "restantes": 17}
    assert beto.json() == {"usadas": 1, "limite": 20, "restantes": 19}


def test_beto_sin_consultas_ve_cero_aunque_ana_haya_usado(cliente, falso):
    falso.consultas += [consulta("ana-id", PROYECTO_ANA)]

    assert cliente.get("/cuota", headers=BETO).json() == {"usadas": 0, "limite": 20, "restantes": 20}


def test_la_consulta_de_ayer_en_hora_de_mexico_no_cuenta(cliente, falso):
    falso.consultas += [
        consulta("ana-id", PROYECTO_ANA, creada_en=AYER_EN_MEXICO),
        consulta("ana-id", PROYECTO_ANA),
    ]

    assert cliente.get("/cuota", headers=ANA).json() == {"usadas": 1, "limite": 20, "restantes": 19}


def test_una_reserva_en_curso_cuenta(cliente, falso):
    falso.consultas += [consulta("ana-id", PROYECTO_ANA, resultado="en_curso")]

    assert cliente.get("/cuota", headers=ANA).json() == {"usadas": 1, "limite": 20, "restantes": 19}


def test_el_limite_sale_del_entorno(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "5")
    falso.consultas += [consulta("ana-id", PROYECTO_ANA)]

    assert cliente.get("/cuota", headers=ANA).json() == {"usadas": 1, "limite": 5, "restantes": 4}


def test_si_se_bajo_el_limite_usadas_no_pasa_del_limite(cliente, falso, monkeypatch):
    # Ana usó 3 y después se bajó el límite a 2: la web exige usadas <= limite.
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "2")
    falso.consultas += [consulta("ana-id", PROYECTO_ANA) for _ in range(3)]

    assert cliente.get("/cuota", headers=ANA).json() == {"usadas": 2, "limite": 2, "restantes": 0}


def test_con_limite_cero_todo_es_cero(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "0")
    falso.consultas += [consulta("ana-id", PROYECTO_ANA)]

    assert cliente.get("/cuota", headers=ANA).json() == {"usadas": 0, "limite": 0, "restantes": 0}


def test_una_reserva_hecha_por_el_candado_se_ve_en_la_cuota(cliente, falso):
    desde = datetime(2026, 10, 21, 6, 0, tzinfo=timezone.utc)
    hasta = datetime(2026, 10, 22, 6, 0, tzinfo=timezone.utc)
    reserva = consulta("ana-id", PROYECTO_ANA, resultado="en_curso")
    assert falso.reservar_consulta("token-ana", reserva, 20, desde, hasta) is not None

    assert cliente.get("/cuota", headers=ANA).json() == {"usadas": 1, "limite": 20, "restantes": 19}


def test_sin_token_da_401(cliente):
    r = cliente.get("/cuota")
    assert r.status_code == 401
    assert r.json() == {"codigo": "sin_sesion", "mensaje": "Inicia sesión para continuar."}


def test_token_invalido_da_401(cliente):
    assert cliente.get("/cuota", headers=con_token("token-falso")).status_code == 401


def test_si_supabase_no_responde_da_503_sin_el_texto_crudo(cliente, falso):
    falso.datos_caidos = True

    r = cliente.get("/cuota", headers=ANA)

    assert r.status_code == 503
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }
    assert "42501" not in r.text
    assert "permission denied" not in r.text
