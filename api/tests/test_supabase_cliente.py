"""Pruebas del cliente real de Supabase con un transporte simulado (sin red)."""

import httpx
import pytest
from fastapi import HTTPException

from app.supabase import ClienteSupabase, ErrorSupabase, get_supabase

URL = "https://ejemplo.supabase.co"


def cliente_con(handler):
    return ClienteSupabase(URL, "llave-anon", transporte=httpx.MockTransport(handler))


def test_usuario_de_token_usa_anon_y_el_token_del_usuario():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json={"id": "ana-id"})

    usuario = cliente_con(handler).usuario_de_token("tok-ana")
    assert usuario == {"id": "ana-id"}
    peticion = vistas[0]
    assert peticion.url.path == "/auth/v1/user"
    assert peticion.headers["apikey"] == "llave-anon"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"


def test_token_rechazado_devuelve_none():
    c = cliente_con(lambda request: httpx.Response(401, json={"msg": "invalid JWT"}))
    assert c.usuario_de_token("malo") is None


def test_error_5xx_de_auth_levanta_error_supabase():
    c = cliente_con(lambda request: httpx.Response(502))
    with pytest.raises(ErrorSupabase):
        c.usuario_de_token("tok")


def test_sin_conexion_levanta_error_supabase():
    def handler(request):
        raise httpx.ConnectError("sin red")

    with pytest.raises(ErrorSupabase):
        cliente_con(handler).usuario_de_token("tok")


def test_listar_manda_el_token_del_usuario_para_que_aplique_la_rls():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(
            200,
            json=[
                {"id": "1", "nombre": "viejo", "created_at": "2026-10-01T00:00:00Z"},
                {"id": "2", "nombre": "nuevo", "created_at": "2026-10-02T00:00:00Z"},
            ],
        )

    filas = cliente_con(handler).listar_proyectos("tok-ana")
    assert [f["nombre"] for f in filas] == ["nuevo", "viejo"]
    peticion = vistas[0]
    assert peticion.url.path == "/rest/v1/proyectos"
    assert peticion.headers["apikey"] == "llave-anon"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"


def test_crear_pide_la_fila_de_vuelta_y_manda_el_dueño():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(201, json=[{"id": "9", "nombre": "N", "descripcion": None}])

    fila = cliente_con(handler).crear_proyecto("tok-ana", "ana-id", "N", None)
    assert fila["id"] == "9"
    peticion = vistas[0]
    assert peticion.method == "POST"
    assert peticion.headers["Prefer"] == "return=representation"
    assert b'"owner_id":"ana-id"' in peticion.content.replace(b" ", b"")


def test_crear_con_error_de_la_base_levanta_error_supabase():
    c = cliente_con(lambda request: httpx.Response(400, json={"message": "columna"}))
    with pytest.raises(ErrorSupabase):
        c.crear_proyecto("tok", "id", "N", None)


def test_sin_variables_de_entorno_da_503(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    with pytest.raises(HTTPException) as error:
        get_supabase()
    assert error.value.status_code == 503
