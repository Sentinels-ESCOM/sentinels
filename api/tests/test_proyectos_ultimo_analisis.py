"""S043-P5: GET /proyectos trae el último análisis de cada proyecto en UNA consulta.

Antes la web pedía `…/analisis/ultimo` por cada proyecto (1 + N peticiones). Ahora la lista ya lo trae.
Los esperados (conteos de consultas, totales, fechas) están escritos a mano.
"""

import httpx
import pytest

from app.supabase import ClienteSupabase, ErrorSupabase
from tests.conftest import con_token

ANA = con_token("token-ana")
BETO = con_token("token-beto")


def _proyecto(falso, dueno, proyecto_id, nombre):
    """El ayudante compartido pone siempre el nombre «P»; aquí cada proyecto lleva el suyo."""
    falso.agregar_proyecto(dueno, proyecto_id)
    falso.filas[-1]["nombre"] = nombre
    return falso.filas[-1]


def _analizar(falso, token, dueno, proyecto_id, total):
    return falso.guardar_analisis(token, dueno, proyecto_id, {"total": total, "por_severidad": {}}, [])


@pytest.fixture
def proyectos_de_ana(falso):
    """Tres proyectos de Ana: A con dos análisis, B con uno, C sin ninguno."""
    a = _proyecto(falso, "ana-id", "11111111-1111-4111-8111-111111111111", "A")
    b = _proyecto(falso, "ana-id", "22222222-2222-4222-8222-222222222222", "B")
    c = _proyecto(falso, "ana-id", "33333333-3333-4333-8333-333333333333", "C")
    _analizar(falso, "token-ana", "ana-id", a["id"], 5)  # el viejo de A
    _analizar(falso, "token-ana", "ana-id", b["id"], 7)
    _analizar(falso, "token-ana", "ana-id", a["id"], 3)  # el reciente de A
    return a, b, c


def test_la_lista_trae_el_ultimo_analisis_de_cada_proyecto(cliente, proyectos_de_ana):
    r = cliente.get("/proyectos", headers=ANA)

    assert r.status_code == 200
    por_nombre = {p["nombre"]: p for p in r.json()["proyectos"]}
    assert por_nombre["A"]["ultimo_analisis"] == {"total": 3, "creado_en": "2026-10-18T06:00:03Z"}
    assert por_nombre["B"]["ultimo_analisis"] == {"total": 7, "creado_en": "2026-10-18T06:00:02Z"}
    # Sin análisis: la clave está y vale null (distinto de «no se pudo saber», que es ausente).
    assert "ultimo_analisis" in por_nombre["C"]
    assert por_nombre["C"]["ultimo_analisis"] is None


def test_una_sola_consulta_a_supabase_para_n_proyectos(cliente, falso):
    for i in range(1, 33):
        _proyecto(falso, "ana-id", f"00000000-0000-4000-8000-{i:012d}", f"Proyecto {i}")

    r = cliente.get("/proyectos", headers=ANA)

    assert r.status_code == 200
    assert len(r.json()["proyectos"]) == 32
    assert falso.consultas_lista_con_ultimo == 1  # 1 consulta, no 1 + 32


def test_negativa_dos_usuarios_beto_no_ve_el_analisis_de_ana(cliente, falso, proyectos_de_ana):
    beto = _proyecto(falso, "beto-id", "44444444-4444-4444-8444-444444444444", "De Beto")

    r = cliente.get("/proyectos", headers=BETO)

    proyectos = r.json()["proyectos"]
    assert [p["nombre"] for p in proyectos] == ["De Beto"]  # ni A, B ni C de Ana
    assert proyectos[0]["id"] == beto["id"]
    assert proyectos[0]["ultimo_analisis"] is None  # los 3 análisis de Ana no le cuentan
    assert "total" not in str(proyectos)
    # Y Ana sigue viendo los suyos: la lista de uno no se contamina con la del otro.
    de_ana = cliente.get("/proyectos", headers=ANA).json()["proyectos"]
    assert sorted(p["nombre"] for p in de_ana) == ["A", "B", "C"]


def test_la_respuesta_no_expone_el_dueno_ni_campos_de_mas(cliente, proyectos_de_ana):
    p = cliente.get("/proyectos", headers=ANA).json()["proyectos"][0]

    assert set(p) == {"id", "nombre", "descripcion", "creado_en", "ultimo_analisis"}
    assert set(p["ultimo_analisis"] or {"total": 0, "creado_en": ""}) == {"total", "creado_en"}


def test_crear_y_leer_un_proyecto_no_llevan_el_campo_nuevo(cliente, falso):
    creado = cliente.post("/proyectos", json={"nombre": "Nuevo"}, headers=ANA)
    leido = cliente.get(f"/proyectos/{creado.json()['id']}", headers=ANA)

    assert "ultimo_analisis" not in creado.json()
    assert "ultimo_analisis" not in leido.json()


def test_si_supabase_no_puede_dar_el_analisis_el_campo_va_ausente_no_null(cliente, falso, monkeypatch):
    """API de datos vieja o sin la relación: filas sin la clave. Ausente = «lo pide aparte», no «sin análisis»."""
    _proyecto(falso, "ana-id", "11111111-1111-4111-8111-111111111111", "A")
    monkeypatch.setattr(falso, "listar_proyectos_con_ultimo", falso.listar_proyectos)

    p = cliente.get("/proyectos", headers=ANA).json()["proyectos"][0]

    assert "ultimo_analisis" not in p
    assert p["nombre"] == "A"


def test_supabase_caido_sigue_dando_503(cliente, falso):
    falso.caido = True

    assert cliente.get("/proyectos", headers=ANA).status_code == 503


# --- El cliente HTTP real de Supabase, con transporte simulado ---------------------------------


def _cliente_con(handler) -> ClienteSupabase:
    return ClienteSupabase("https://ejemplo.supabase.co", "llave-anon", transporte=httpx.MockTransport(handler))


def test_el_cliente_hace_una_peticion_con_el_incrustado_y_el_token_del_usuario():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=[
            {"id": "1", "nombre": "viejo", "created_at": "2026-10-01T00:00:00Z", "analisis": []},
            {"id": "2", "nombre": "nuevo", "created_at": "2026-10-02T00:00:00Z",
             "analisis": [{"total": 9, "created_at": "2026-10-03T10:00:00Z"}]},
        ])

    filas = _cliente_con(handler).listar_proyectos_con_ultimo("tok-ana")

    assert len(vistas) == 1  # UNA petición para todos los proyectos
    peticion = vistas[0]
    assert peticion.url.path == "/rest/v1/proyectos"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"  # la RLS del usuario, no service_role
    assert peticion.headers["apikey"] == "llave-anon"
    params = dict(peticion.url.params)
    assert params["select"] == "*,analisis(total,created_at)"
    assert params["analisis.order"] == "created_at.desc"
    assert params["analisis.limit"] == "1"
    assert [f["nombre"] for f in filas] == ["nuevo", "viejo"]
    assert filas[0]["ultimo_analisis"] == {"total": 9, "creado_en": "2026-10-03T10:00:00Z"}
    assert filas[1]["ultimo_analisis"] is None
    assert "analisis" not in filas[0]  # el incrustado crudo no sale de la capa de datos


@pytest.mark.parametrize("estado", [400, 404, 406])
def test_si_postgrest_rechaza_el_incrustado_cae_a_la_lista_simple_sin_el_campo(estado):
    peticiones = []

    def handler(request):
        peticiones.append(dict(request.url.params))
        if "analisis.limit" in request.url.params:
            return httpx.Response(estado, json={"message": "relación no encontrada"})
        return httpx.Response(200, json=[{"id": "1", "nombre": "A", "created_at": "2026-10-01T00:00:00Z"}])

    filas = _cliente_con(handler).listar_proyectos_con_ultimo("tok")

    assert len(peticiones) == 2
    assert filas == [{"id": "1", "nombre": "A", "created_at": "2026-10-01T00:00:00Z"}]  # sin la clave


def test_un_error_de_supabase_que_no_es_del_incrustado_no_se_disfraza():
    def handler(request):
        return httpx.Response(500, json={"message": "boom"})

    with pytest.raises(ErrorSupabase):
        _cliente_con(handler).listar_proyectos_con_ultimo("tok")
