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


# ---------- Sprint 3: proyectos, archivos y contexto ----------
PID = "11111111-1111-1111-1111-111111111111"


def sin_peticiones(request):
    raise AssertionError("no debía llamar a Supabase")


def test_un_id_que_no_es_uuid_no_es_de_nadie_y_no_llama_a_supabase():
    c = cliente_con(sin_peticiones)
    assert c.obtener_proyecto("tok", "no-es-uuid") is None
    assert c.borrar_proyecto("tok", "no-es-uuid") is False
    assert c.listar_archivos("tok", "no-es-uuid") == []
    assert c.leer_contexto("tok", "no-es-uuid") is None


def test_obtener_proyecto_filtra_por_id_con_el_token_del_usuario():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=[{"id": PID}])

    assert cliente_con(handler).obtener_proyecto("tok-ana", PID) == {"id": PID}
    peticion = vistas[0]
    assert peticion.url.params["id"] == f"eq.{PID}"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"


def test_obtener_proyecto_ajeno_devuelve_none():
    c = cliente_con(lambda request: httpx.Response(200, json=[]))
    assert c.obtener_proyecto("tok-beto", PID) is None


def test_borrar_proyecto_dice_si_borro_algo():
    visto = {}

    def handler(request):
        visto["metodo"] = request.method
        visto["prefer"] = request.headers["Prefer"]
        return httpx.Response(200, json=[{"id": PID}])

    assert cliente_con(handler).borrar_proyecto("tok", PID) is True
    assert visto == {"metodo": "DELETE", "prefer": "return=representation"}
    vacio = cliente_con(lambda request: httpx.Response(200, json=[]))
    assert vacio.borrar_proyecto("tok", PID) is False


def test_reemplazar_archivos_borra_primero_y_guarda_en_lotes():
    llamadas = []

    def handler(request):
        llamadas.append(request)
        return httpx.Response(204 if request.method == "DELETE" else 201)

    filas = [
        {"ruta": f"f{i}.py", "lineas": 1, "analizable": True, "contenido": "x = 1\n"}
        for i in range(120)
    ]
    cliente_con(handler).reemplazar_archivos("tok-ana", "ana-id", PID, filas)
    assert [r.method for r in llamadas] == ["DELETE", "POST", "POST", "POST"]
    assert llamadas[0].url.params["proyecto_id"] == f"eq.{PID}"
    primer_lote = httpx.Response(200, content=llamadas[1].content).json()
    assert len(primer_lote) == 50
    assert primer_lote[0]["owner_id"] == "ana-id"
    assert primer_lote[0]["proyecto_id"] == PID


def test_reemplazar_archivos_con_error_de_la_base_levanta_error_supabase():
    c = cliente_con(lambda request: httpx.Response(403, json={"message": "RLS"}))
    with pytest.raises(ErrorSupabase):
        c.reemplazar_archivos("tok", "ana-id", PID, [])


def test_listar_archivos_no_pide_el_contenido():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=[{"ruta": "a.py", "lineas": 1, "analizable": True}])

    cliente_con(handler).listar_archivos("tok", PID)
    assert vistas[0].url.params["select"] == "ruta,lineas,analizable"
    assert "contenido" not in vistas[0].url.params["select"]


def test_guardar_contexto_hace_upsert_por_proyecto():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(201, json=[{"texto": "hola", "updated_at": "2026-10-10T00:00:00Z"}])

    fila = cliente_con(handler).guardar_contexto("tok", "ana-id", PID, "hola", "2026-10-10")
    assert fila["texto"] == "hola"
    assert vistas[0].url.params["on_conflict"] == "proyecto_id"
    assert vistas[0].headers["Prefer"] == "resolution=merge-duplicates,return=representation"


def test_leer_contexto_sin_fila_devuelve_none():
    c = cliente_con(lambda request: httpx.Response(200, json=[]))
    assert c.leer_contexto("tok", PID) is None
