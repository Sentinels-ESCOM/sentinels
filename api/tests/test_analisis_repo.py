"""Repositorio real de analisis y hallazgos con un transporte simulado (SP4-A19.2 y A19.3)."""

import json

import httpx
import pytest
from fastapi import HTTPException

from app.analisis_repo import PAGINA, RepositorioAnalisis, get_repositorio_analisis
from app.supabase import ErrorSupabase

URL = "https://ejemplo.supabase.co"
PID = "11111111-1111-1111-1111-111111111111"
AID = "22222222-2222-2222-2222-222222222222"


def repo_con(handler):
    return RepositorioAnalisis(URL, "llave-anon", transporte=httpx.MockTransport(handler))


def hallazgo(n):
    return {
        "id": f"h-{n}",
        "archivo": "app/a.py",
        "linea": n,
        "regla": "ruff N802",
        "rf": "RF-07",
        "severidad": "baja",
        "mensaje": "mensaje",
        "instrumento": {"nombre": "ruff", "version": "0.16.9"},
        "estado": "detectado por regla",
        "version_motor": "0.1.0",
    }


def resultado(n):
    return {
        "version_motor": "0.1.0",
        "total": n,
        "por_severidad": {"crítica": 0, "alta": 0, "media": 0, "baja": n},
        "por_regla": {"ruff N802": n},
        "reglas_evaluadas": ["ruff N802"],
        "hallazgos": [hallazgo(i) for i in range(1, n + 1)],
    }


def test_un_id_que_no_es_uuid_no_llama_a_supabase():
    def no_debia(request):
        raise AssertionError("no debía llamar a Supabase")

    repo = repo_con(no_debia)
    assert repo.archivos_analizables("tok", "no-es-uuid") == []
    assert repo.ultimo_analisis("tok", "no-es-uuid") is None


def test_archivos_analizables_pide_solo_los_py_con_el_token_del_usuario():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=[{"ruta": "a.py", "contenido": "x = 1\n"}])

    assert repo_con(handler).archivos_analizables("tok-ana", PID) == [
        {"ruta": "a.py", "contenido": "x = 1\n"}
    ]
    peticion = vistas[0]
    assert peticion.url.path == "/rest/v1/archivos"
    assert peticion.url.params["analizable"] == "is.true"
    assert peticion.url.params["select"] == "ruta,contenido"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"
    assert peticion.headers["apikey"] == "llave-anon"


def test_guardar_analisis_crea_el_analisis_y_luego_los_hallazgos_aplanados():
    llamadas = []

    def handler(request):
        llamadas.append(request)
        if request.url.path == "/rest/v1/analisis":
            return httpx.Response(201, json=[{"id": AID, "created_at": "2026-10-17T12:00:00Z"}])
        return httpx.Response(201)

    fila = repo_con(handler).guardar_analisis("tok-ana", "ana-id", PID, resultado(3))
    assert fila["id"] == AID
    assert [r.url.path for r in llamadas] == ["/rest/v1/analisis", "/rest/v1/hallazgos"]
    cuerpo = json.loads(llamadas[1].content)
    assert len(cuerpo) == 3
    assert cuerpo[0]["analisis_id"] == AID
    assert cuerpo[0]["owner_id"] == "ana-id"
    assert cuerpo[0]["instrumento_nombre"] == "ruff"
    assert "instrumento" not in cuerpo[0]


def test_guardar_analisis_manda_los_hallazgos_en_lotes():
    lotes = []

    def handler(request):
        if request.url.path == "/rest/v1/analisis":
            return httpx.Response(201, json=[{"id": AID, "created_at": "x"}])
        lotes.append(len(json.loads(request.content)))
        return httpx.Response(201)

    repo_con(handler).guardar_analisis("tok", "ana-id", PID, resultado(450))
    assert lotes == [200, 200, 50]


def test_si_fallan_los_hallazgos_se_borra_el_analisis_incompleto():
    metodos = []

    def handler(request):
        metodos.append((request.method, request.url.path))
        if request.url.path == "/rest/v1/analisis" and request.method == "POST":
            return httpx.Response(201, json=[{"id": AID, "created_at": "x"}])
        if request.url.path == "/rest/v1/hallazgos":
            return httpx.Response(403, json={"message": "RLS"})
        return httpx.Response(204)

    with pytest.raises(ErrorSupabase):
        repo_con(handler).guardar_analisis("tok", "ana-id", PID, resultado(2))
    assert ("DELETE", "/rest/v1/analisis") in metodos


def test_ultimo_analisis_sin_filas_devuelve_none():
    repo = repo_con(lambda request: httpx.Response(200, json=[]))
    assert repo.ultimo_analisis("tok", PID) is None


def test_ultimo_analisis_arma_los_hallazgos_con_su_instrumento():
    def handler(request):
        if request.url.path == "/rest/v1/analisis":
            assert request.url.params["order"] == "created_at.desc"
            assert request.url.params["limit"] == "1"
            return httpx.Response(200, json=[{"id": AID, "total": 1}])
        return httpx.Response(
            200,
            json=[
                {
                    "analisis_id": AID,
                    "id": "h-1",
                    "owner_id": "ana-id",
                    "archivo": "a.py",
                    "linea": 4,
                    "regla": "ruff N802",
                    "rf": "RF-07",
                    "severidad": "baja",
                    "mensaje": "m",
                    "instrumento_nombre": "ruff",
                    "instrumento_version": "0.16.9",
                    "estado": "detectado por regla",
                    "version_motor": "0.1.0",
                }
            ],
        )

    fila = repo_con(handler).ultimo_analisis("tok", PID)
    assert fila["total"] == 1
    assert fila["hallazgos"] == [
        {
            "id": "h-1",
            "archivo": "a.py",
            "linea": 4,
            "regla": "ruff N802",
            "rf": "RF-07",
            "severidad": "baja",
            "mensaje": "m",
            "instrumento": {"nombre": "ruff", "version": "0.16.9"},
            "estado": "detectado por regla",
            "version_motor": "0.1.0",
        }
    ]


def test_los_hallazgos_se_leen_por_paginas_sin_perder_ninguno():
    desplazamientos = []

    def fila(n):
        return dict(
            hallazgo(n),
            instrumento_nombre="ruff",
            instrumento_version="0.16.9",
            analisis_id=AID,
            owner_id="ana-id",
        )

    def handler(request):
        if request.url.path == "/rest/v1/analisis":
            return httpx.Response(200, json=[{"id": AID}])
        desde = int(request.url.params["offset"])
        desplazamientos.append(desde)
        total = PAGINA + 5
        return httpx.Response(200, json=[fila(n) for n in range(desde, min(desde + PAGINA, total))])

    resultado_ = repo_con(handler).ultimo_analisis("tok", PID)
    assert len(resultado_["hallazgos"]) == PAGINA + 5
    assert desplazamientos == [0, PAGINA]


def test_sin_variables_de_entorno_da_503(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    with pytest.raises(HTTPException) as error:
        get_repositorio_analisis()
    assert error.value.status_code == 503
