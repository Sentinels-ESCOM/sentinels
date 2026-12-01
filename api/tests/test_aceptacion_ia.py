"""GET/POST/DELETE /proyectos/{id}/aceptacion-ia y el repositorio del candado (SP3-A08.3)."""

import asyncio
import copy
from datetime import datetime, timezone

import pytest

from app.ia.candado import CandadoConsultas
from app.ia.contracts import ExplanationRequest
from app.ia.repositorio_supabase import RepositorioConsultasSupabase
from app.ia.simulated import SimulatedProvider
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
PROYECTO_BETO = "22222222-2222-4222-8222-222222222222"
PROYECTO_INEXISTENTE = "33333333-3333-4333-8333-333333333333"

TEXTO_SIMULADO = (
    "Proveedor simulado: el código no sale del servidor de Sentinels ni se envía a ningún tercero."
)
MENSAJE_COMUN = {
    "codigo": "error_interno",
    "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
}
NO_ENCONTRADO = {"codigo": "no_encontrado", "mensaje": "No encontramos ese proyecto."}

# 2026-10-10 18:00 UTC = 12:00 en la Ciudad de México.
MEDIODIA = datetime(2026, 10, 10, 18, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def entorno(monkeypatch, falso):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.agregar_proyecto("beto-id", PROYECTO_BETO)


def ruta(proyecto_id=PROYECTO_ANA):
    return f"/proyectos/{proyecto_id}/aceptacion-ia"


ANA = con_token("token-ana")
BETO = con_token("token-beto")


def test_get_sin_aceptacion_muestra_el_proveedor_configurado(cliente):
    r = cliente.get(ruta(), headers=ANA)
    assert r.status_code == 200
    assert r.json() == {
        "vigente": False,
        "proveedor": "simulado",
        "uso_de_datos": TEXTO_SIMULADO,
        "otorgada_en": None,
    }


def test_post_otorga_y_el_segundo_post_devuelve_la_misma(cliente, falso):
    primero = cliente.post(ruta(), headers=ANA)
    assert primero.status_code == 201
    assert primero.json()["vigente"] is True
    assert primero.json()["proveedor"] == "simulado"
    assert primero.json()["uso_de_datos"] == TEXTO_SIMULADO
    assert primero.json()["otorgada_en"] is not None

    segundo = cliente.post(ruta(), headers=ANA)
    assert segundo.status_code == 200
    assert segundo.json() == primero.json()
    assert len(falso.aceptaciones) == 1
    assert cliente.get(ruta(), headers=ANA).json() == primero.json()


def test_delete_revoca_y_el_segundo_delete_tambien_da_204(cliente, falso):
    cliente.post(ruta(), headers=ANA)

    r = cliente.delete(ruta(), headers=ANA)
    assert r.status_code == 204
    assert r.content == b""
    assert cliente.get(ruta(), headers=ANA).json()["vigente"] is False
    assert falso.aceptaciones[0]["revocada_en"] is not None

    assert cliente.delete(ruta(), headers=ANA).status_code == 204


def test_delete_sin_haber_aceptado_da_204(cliente):
    assert cliente.delete(ruta(), headers=ANA).status_code == 204


def test_volver_a_aceptar_despues_de_revocar_crea_otra_fila(cliente, falso):
    cliente.post(ruta(), headers=ANA)
    cliente.delete(ruta(), headers=ANA)
    r = cliente.post(ruta(), headers=ANA)
    assert r.status_code == 201
    assert len(falso.aceptaciones) == 2
    assert [a["revocada_en"] is None for a in falso.aceptaciones] == [False, True]


def test_dos_cuentas_beto_no_ve_no_acepta_ni_revoca_la_de_ana(cliente, falso):
    cliente.post(ruta(), headers=ANA)
    filas_antes = copy.deepcopy(falso.aceptaciones)

    for metodo in ("get", "post", "delete"):
        r = getattr(cliente, metodo)(ruta(PROYECTO_ANA), headers=BETO)
        assert r.status_code == 404, metodo
        assert r.json() == NO_ENCONTRADO

    assert falso.aceptaciones == filas_antes
    assert len(falso.aceptaciones) == 1
    assert cliente.get(ruta(), headers=ANA).json()["vigente"] is True


def test_la_aceptacion_de_ana_no_habilita_el_proyecto_de_beto(cliente):
    cliente.post(ruta(PROYECTO_ANA), headers=ANA)
    assert cliente.get(ruta(PROYECTO_BETO), headers=BETO).json()["vigente"] is False


@pytest.mark.parametrize("proyecto_id", [PROYECTO_INEXISTENTE, "no-es-uuid", "p1"])
@pytest.mark.parametrize("metodo", ["get", "post", "delete"])
def test_proyecto_inexistente_o_id_invalido_da_404(cliente, falso, proyecto_id, metodo):
    r = getattr(cliente, metodo)(ruta(proyecto_id), headers=ANA)
    assert r.status_code == 404
    assert r.json() == NO_ENCONTRADO
    assert falso.aceptaciones == []


def test_cambio_de_proveedor_invalida_la_aceptacion(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    assert cliente.post(ruta(), headers=ANA).json()["proveedor"] == "gemini"

    monkeypatch.setenv("LLM_PROVEEDOR", "otro")
    r = cliente.get(ruta(), headers=ANA)
    assert r.json() == {
        "vigente": False,
        "proveedor": "otro",
        "uso_de_datos": None,
        "otorgada_en": None,
    }

    repositorio = RepositorioConsultasSupabase(falso, "token-ana", "otro")
    proveedor = SimulatedProvider()
    resultado = ejecutar(CandadoConsultas(repositorio, cuota_diaria=20, reloj=lambda: MEDIODIA), proveedor)
    assert resultado.permitido is False
    assert resultado.verificacion.motivo == "sin_aceptacion"
    assert proveedor.calls == 0


def test_aceptar_con_el_proveedor_nuevo_cierra_la_anterior(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    cliente.post(ruta(), headers=ANA)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")

    r = cliente.post(ruta(), headers=ANA)
    assert r.status_code == 201
    assert r.json()["proveedor"] == "simulado"
    vigentes = [a for a in falso.aceptaciones if a["revocada_en"] is None]
    assert [a["proveedor"] for a in vigentes] == ["simulado"]
    assert len(falso.aceptaciones) == 2


def test_proveedor_sin_texto_de_uso_de_datos_no_se_puede_aceptar(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "otro")
    r = cliente.post(ruta(), headers=ANA)
    assert r.status_code == 503
    assert r.json()["codigo"] == "ia_no_responde"
    assert "no se registró la aceptación" in r.json()["mensaje"]
    assert falso.aceptaciones == []


@pytest.mark.parametrize("metodo", ["get", "post", "delete"])
def test_supabase_caido_da_503_sin_el_texto_crudo(cliente, falso, metodo):
    falso.datos_caidos = True
    r = getattr(cliente, metodo)(ruta(), headers=ANA)
    assert r.status_code == 503
    assert r.json() == MENSAJE_COMUN
    assert "42501" not in r.text
    assert "permission denied" not in r.text


@pytest.mark.parametrize("metodo", ["get", "post", "delete"])
def test_sin_token_da_401(cliente, metodo):
    r = getattr(cliente, metodo)(ruta())
    assert r.status_code == 401
    assert r.json() == {"codigo": "sin_sesion", "mensaje": "Inicia sesión para continuar."}


# --- El candado con el repositorio de Supabase ------------------------------------------------


def solicitud():
    return ExplanationRequest(
        finding_id="F-001",
        file_path="ejemplo.py",
        line=3,
        rule="S102",
        severity="alta",
        code_fragment="eval(entrada)",
    )


def ejecutar(candado, proveedor, usuario_id="ana-id", proyecto_id=PROYECTO_ANA):
    return asyncio.run(
        candado.ejecutar_con_candado(
            usuario_id,
            proyecto_id,
            lambda: proveedor.generate_explanation(solicitud(), 256),
            proveedor=proveedor.name,
            modelo=proveedor.model,
        )
    )


def test_candado_con_repositorio_supabase_niega_sin_aceptacion(falso):
    repositorio = RepositorioConsultasSupabase(falso, "token-ana", "simulado")
    proveedor = SimulatedProvider()

    resultado = ejecutar(CandadoConsultas(repositorio, cuota_diaria=20, reloj=lambda: MEDIODIA), proveedor)

    assert resultado.permitido is False
    assert resultado.verificacion.codigo_http == 403
    assert proveedor.calls == 0
    assert falso.consultas == []


def test_candado_con_repositorio_supabase_permite_registra_y_cuenta(cliente, falso):
    cliente.post(ruta(), headers=ANA)
    repositorio = RepositorioConsultasSupabase(falso, "token-ana", "simulado")
    proveedor = SimulatedProvider()
    candado = CandadoConsultas(repositorio, cuota_diaria=1, reloj=lambda: MEDIODIA)

    primero = ejecutar(candado, proveedor)
    segundo = ejecutar(candado, proveedor)

    assert primero.permitido is True
    assert [c.owner_id for c in falso.consultas] == ["ana-id"]
    assert segundo.permitido is False
    assert segundo.verificacion.codigo_http == 429
    assert proveedor.calls == 1


def test_repositorio_ignora_una_fila_de_otro_dueno(falso):
    # Defensa extra por si la RLS fallara: la fila de otro usuario no vale como aceptación.
    falso.aceptaciones.append(
        {"id": "x", "proyecto_id": PROYECTO_ANA, "owner_id": "beto-id", "proveedor": "simulado",
         "uso_de_datos": TEXTO_SIMULADO, "otorgada_en": "2026-10-10T18:00:00+00:00",
         "revocada_en": None}
    )
    falso.aceptacion_vigente = lambda token, proyecto_id: dict(falso.aceptaciones[0])
    repositorio = RepositorioConsultasSupabase(falso, "token-ana", "simulado")
    assert asyncio.run(repositorio.aceptacion_vigente("ana-id", PROYECTO_ANA)) is None
