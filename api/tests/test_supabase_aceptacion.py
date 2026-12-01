"""Peticiones reales que arma ClienteSupabase para aceptaciones y consultas (sin red, SP3-A08.3)."""

import json
from datetime import datetime, timezone
from urllib.parse import parse_qsl

import httpx
import pytest

from app.ia.candado import RegistroConsulta
from app.supabase import (
    AceptacionDuplicadaError,
    ClienteSupabase,
    ErrorSupabase,
    ReservaNegadaPorFallidas,
)

URL = "https://ejemplo.supabase.co"
PROYECTO = "11111111-1111-4111-8111-111111111111"
CRUDO = '{"code":"XX000","message":"detalle interno de la base que no debe salir"}'


def cliente_con(handler, vistas):
    def guardar(request):
        vistas.append(request)
        return handler(request)

    return ClienteSupabase(URL, "llave-anon", transporte=httpx.MockTransport(guardar))


def cuerpo(peticion):
    return json.loads(peticion.content)


def consulta(proyecto_id=PROYECTO):
    return RegistroConsulta(
        owner_id="ana-id", proyecto_id=proyecto_id, proveedor="simulado", modelo="determinista-v1",
        tokens_entrada=10, tokens_salida=5, costo_estimado=0.0, duracion_ms=12,
        resultado="completada", creada_en=datetime(2026, 10, 10, 18, 0, tzinfo=timezone.utc),
    )


def test_otorgar_manda_solo_las_cuatro_columnas_permitidas_con_el_token_del_usuario():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(201, json=[{"proveedor": "simulado"}]), vistas)
    assert c.otorgar_aceptacion("tok-ana", "ana-id", PROYECTO, "simulado", "texto") == {
        "proveedor": "simulado"
    }
    p = vistas[0]
    assert (p.method, p.url.path) == ("POST", "/rest/v1/aceptaciones_ia")
    assert p.headers["apikey"] == "llave-anon"
    assert p.headers["Authorization"] == "Bearer tok-ana"
    assert set(cuerpo(p)) == {"proyecto_id", "owner_id", "proveedor", "uso_de_datos"}


def test_otorgar_rechazado_por_la_rls_devuelve_none():
    c = cliente_con(lambda r: httpx.Response(403, json={"code": "42501"}), [])
    assert c.otorgar_aceptacion("tok", "ana-id", PROYECTO, "simulado", "texto") is None


def test_otorgar_con_vigente_duplicada_levanta_aceptacion_duplicada():
    c = cliente_con(lambda r: httpx.Response(409, json={"code": "23505"}), [])
    with pytest.raises(AceptacionDuplicadaError):
        c.otorgar_aceptacion("tok", "ana-id", PROYECTO, "simulado", "texto")


def test_otorgar_con_otro_409_es_error_generico():
    c = cliente_con(lambda r: httpx.Response(409, json={"code": "23503"}), [])
    with pytest.raises(ErrorSupabase) as error:
        c.otorgar_aceptacion("tok", "ana-id", PROYECTO, "simulado", "texto")
    assert not isinstance(error.value, AceptacionDuplicadaError)


def test_ver_aceptacion_filtra_por_proyecto_y_no_revocada():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, json=[]), vistas)
    assert c.aceptacion_vigente("tok-ana", PROYECTO) is None
    params = dict(parse_qsl(vistas[0].url.query.decode()))
    assert params["proyecto_id"] == f"eq.{PROYECTO}"
    assert params["revocada_en"] == "is.null"


def test_revocar_hace_patch_solo_de_la_vigente_y_manda_solo_revocada_en():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, json=[{"id": "a1"}]), vistas)
    assert c.revocar_aceptacion("tok-ana", PROYECTO) == 1
    p = vistas[0]
    assert p.method == "PATCH"
    params = dict(parse_qsl(p.url.query.decode()))
    assert params == {"proyecto_id": f"eq.{PROYECTO}", "revocada_en": "is.null"}
    enviado = cuerpo(p)
    assert set(enviado) == {"revocada_en"}
    assert datetime.fromisoformat(enviado["revocada_en"]).utcoffset().total_seconds() == 0


def test_revocar_sin_filas_devuelve_0():
    c = cliente_con(lambda r: httpx.Response(200, json=[]), [])
    assert c.revocar_aceptacion("tok", PROYECTO) == 0


def test_contar_usa_head_con_count_exact_y_lee_content_range():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, headers={"Content-Range": "*/7"}), vistas)
    desde = datetime(2026, 10, 10, 6, 0, tzinfo=timezone.utc)
    hasta = datetime(2026, 10, 11, 6, 0, tzinfo=timezone.utc)
    assert c.contar_consultas("tok-ana", desde, hasta) == 7
    p = vistas[0]
    assert (p.method, p.url.path) == ("HEAD", "/rest/v1/consultas_llm")
    assert p.headers["Prefer"] == "count=exact"
    filtros = [v for k, v in parse_qsl(p.url.query.decode()) if k == "creada_en"]
    assert filtros == ["gte.2026-10-10T06:00:00+00:00", "lt.2026-10-11T06:00:00+00:00"]


def test_contar_sin_content_range_es_error():
    c = cliente_con(lambda r: httpx.Response(200), [])
    with pytest.raises(ErrorSupabase):
        c.contar_consultas("tok", datetime.now(timezone.utc), datetime.now(timezone.utc))


def test_registrar_no_manda_creada_en_ni_id():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(201), vistas)
    c.registrar_consulta("tok-ana", consulta())
    enviado = cuerpo(vistas[0])
    assert "creada_en" not in enviado
    assert "id" not in enviado
    assert enviado["owner_id"] == "ana-id"
    assert enviado["duracion_ms"] == 12


# --- SP5-A09.1: las dos RPC de la cuota ---------------------------------------------------------

DESDE = datetime(2026, 10, 21, 6, 0, tzinfo=timezone.utc)
HASTA = datetime(2026, 10, 22, 6, 0, tzinfo=timezone.utc)
RESERVA = "44444444-4444-4444-8444-444444444444"


def reservar(c):
    return c.reservar_consulta("tok-ana", consulta(), 20, DESDE, HASTA)


def cerrar(c):
    return c.cerrar_consulta(
        "tok-ana", RESERVA, tokens_entrada=120, tokens_salida=80, costo_estimado=0.0004,
        duracion_ms=250, resultado="completada",
    )


def test_reservar_llama_a_la_rpc_con_el_token_del_usuario_y_el_cuerpo_exacto():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, json=RESERVA), vistas)

    assert reservar(c) == RESERVA
    p = vistas[0]
    assert (p.method, p.url.path) == ("POST", "/rest/v1/rpc/reservar_consulta_ia")
    assert p.headers["apikey"] == "llave-anon"
    assert p.headers["Authorization"] == "Bearer tok-ana"
    assert cuerpo(p) == {
        "p_proyecto_id": PROYECTO,
        "p_proveedor": "simulado",
        "p_modelo": "determinista-v1",
        "p_limite": 20,
        "p_desde": "2026-10-21T06:00:00+00:00",
        "p_hasta": "2026-10-22T06:00:00+00:00",
    }


def test_contar_solo_cuenta_las_que_no_cerraron_como_error():
    """S033-P2 (PA-032.2): el conteo de la cuota excluye resultado «error:…» (PostgREST like)."""
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, headers={"Content-Range": "*/2"}), vistas)

    assert c.contar_consultas("tok-ana", DESDE, HASTA) == 2
    filtros = [v for k, v in parse_qsl(vistas[0].url.query.decode()) if k == "resultado"]
    assert filtros == ["not.like.error:*"]


def test_contar_fallidas_cuenta_solo_las_que_cerraron_como_error():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, headers={"Content-Range": "*/20"}), vistas)

    assert c.contar_fallidas("tok-ana", DESDE, HASTA) == 20
    p = vistas[0]
    assert (p.method, p.url.path) == ("HEAD", "/rest/v1/consultas_llm")
    assert p.headers["Authorization"] == "Bearer tok-ana"
    pares = [(k, v) for k, v in parse_qsl(p.url.query.decode()) if k in ("resultado", "creada_en")]
    assert pares == [
        ("creada_en", "gte.2026-10-21T06:00:00+00:00"),
        ("creada_en", "lt.2026-10-22T06:00:00+00:00"),
        ("resultado", "like.error:*"),
    ]


def test_reservar_con_tope_de_fallidas_lo_manda_en_el_cuerpo():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, json=RESERVA), vistas)

    assert c.reservar_consulta("tok-ana", consulta(), 20, DESDE, HASTA, tope_fallidas=20) == RESERVA
    assert cuerpo(vistas[0])["p_tope_fallidas"] == 20


def test_reservar_negada_por_el_tope_de_fallidas_levanta_su_propio_error():
    # La función de la base levanta sqlstate PT429; PostgREST lo devuelve como HTTP 429 con ese code.
    cuerpo_pt429 = {"code": "PT429", "message": "ia_intentos_agotados", "details": None, "hint": None}
    c = cliente_con(lambda r: httpx.Response(429, json=cuerpo_pt429), [])

    with pytest.raises(ReservaNegadaPorFallidas):
        c.reservar_consulta("tok-ana", consulta(), 20, DESDE, HASTA, tope_fallidas=20)


def test_reservar_sin_cuota_null_devuelve_none():
    c = cliente_con(lambda r: httpx.Response(200, content=b"null"), [])
    assert reservar(c) is None


@pytest.mark.parametrize("respuesta", [b'"no-es-uuid"', b"17", b"[]", b"no es json"])
def test_reservar_con_respuesta_rara_es_error(respuesta):
    c = cliente_con(lambda r: httpx.Response(200, content=respuesta), [])
    with pytest.raises(ErrorSupabase):
        reservar(c)


def test_cerrar_llama_a_la_rpc_con_el_cuerpo_exacto():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, json=True), vistas)

    assert cerrar(c) is True
    p = vistas[0]
    assert (p.method, p.url.path) == ("POST", "/rest/v1/rpc/cerrar_consulta_ia")
    assert p.headers["Authorization"] == "Bearer tok-ana"
    assert cuerpo(p) == {
        "p_id": RESERVA,
        "p_tokens_entrada": 120,
        "p_tokens_salida": 80,
        "p_costo_estimado": 0.0004,
        "p_duracion_ms": 250,
        "p_resultado": "completada",
    }


def test_cerrar_sin_fila_que_cerrar_devuelve_false():
    c = cliente_con(lambda r: httpx.Response(200, json=False), [])
    assert cerrar(c) is False


def test_cerrar_manda_null_cuando_no_se_midieron_tokens():
    vistas = []
    c = cliente_con(lambda r: httpx.Response(200, json=True), vistas)
    c.cerrar_consulta(
        "tok", RESERVA, tokens_entrada=None, tokens_salida=None, costo_estimado=None,
        duracion_ms=3, resultado="error: TimeoutError",
    )
    enviado = cuerpo(vistas[0])
    assert enviado["p_tokens_entrada"] is None
    assert enviado["p_costo_estimado"] is None


@pytest.mark.parametrize(
    "llamada",
    [
        lambda c: c.aceptacion_vigente("tok", PROYECTO),
        lambda c: c.otorgar_aceptacion("tok", "ana-id", PROYECTO, "simulado", "texto"),
        lambda c: c.revocar_aceptacion("tok", PROYECTO),
        lambda c: c.proyecto_visible("tok", PROYECTO),
        lambda c: c.registrar_consulta("tok", consulta()),
        reservar,
        cerrar,
    ],
)
def test_error_de_la_base_levanta_error_sin_el_texto_crudo(llamada):
    c = cliente_con(lambda r: httpx.Response(500, text=CRUDO), [])
    with pytest.raises(ErrorSupabase) as error:
        llamada(c)
    assert "detalle interno" not in str(error.value)
    assert "XX000" not in str(error.value)
