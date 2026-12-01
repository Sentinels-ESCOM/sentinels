"""S042-P2 (H6): un solo reintento ante 429/500/503 del proveedor de IA (Gemini y Claude).

Sin red ni llave: `urlopen` se sustituye por un guion de respuestas. Los esperados (cuántas veces
se llama al proveedor, cuántas se espera y cuánto) están escritos a mano.
"""

import asyncio
import io
import json
from urllib.error import HTTPError, URLError

import pytest

from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.ia.claude import ClaudeProvider
from app.ia.contracts import ExplanationRequest
from app.ia.gemini import GeminiProvider
from app.ia.provider import ProviderUnavailableError
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
ANA = con_token("token-ana")

EXPLICACION = {
    "hallazgo_id": "F-001",
    "archivo": "ejemplo.py",
    "linea": 3,
    "regla": "S102",
    "explicacion": "En ejemplo.py línea 3 la regla S102 marca un eval sobre texto no confiable.",
    "contexto_usado": [],
    "advertencias": [],
}
CUERPO_GEMINI = {"candidates": [{"content": {"parts": [{"text": json.dumps(EXPLICACION)}]}}]}
CUERPO_CLAUDE = {
    "id": "msg_01",
    "model": "claude-prueba",
    "content": [{"type": "tool_use", "id": "t1", "name": "entregar_explicacion", "input": EXPLICACION}],
    "usage": {"input_tokens": 10, "output_tokens": 5},
}

PROVEEDORES = {
    "gemini": (lambda: GeminiProvider("llave-sintetica"), CUERPO_GEMINI),
    "claude": (lambda: ClaudeProvider(api_key="llave-sintetica"), CUERPO_CLAUDE),
}


class _Respuesta(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class Guion:
    """`urlopen` falso: cada llamada consume un paso (un estado HTTP, una excepción o un cuerpo)."""

    def __init__(self, *pasos):
        self.pasos = list(pasos)
        self.llamadas = 0

    def __call__(self, request, timeout=None):
        paso = self.pasos[self.llamadas]
        self.llamadas += 1
        if isinstance(paso, int):
            raise HTTPError(request.full_url, paso, "detalle externo", {}, io.BytesIO(b"{}"))
        if isinstance(paso, BaseException):
            raise paso
        return _Respuesta(json.dumps(paso).encode("utf-8"))


@pytest.fixture
def esperas(monkeypatch):
    """Registra cada pausa de reintento sin dormir de verdad."""
    hechas = []

    def anotar():
        from app.ia.provider import ESPERA_REINTENTO_SEGUNDOS

        hechas.append(ESPERA_REINTENTO_SEGUNDOS)

    monkeypatch.setattr("app.ia.gemini.esperar_antes_de_reintentar", anotar, raising=False)
    monkeypatch.setattr("app.ia.claude.esperar_antes_de_reintentar", anotar, raising=False)
    return hechas


def _solicitud():
    return ExplanationRequest(
        finding_id="F-001", file_path="ejemplo.py", line=3, rule="S102", severity="alta",
        code_fragment="eval(entrada)",
    )


def _explicar(monkeypatch, nombre, guion):
    crear, _ = PROVEEDORES[nombre]
    monkeypatch.setattr(f"app.ia.{nombre}.urlopen", guion)
    return asyncio.run(crear().generate_explanation(_solicitud(), 512))


@pytest.mark.parametrize("nombre", ["gemini", "claude"])
@pytest.mark.parametrize("estado", [429, 500, 503])
def test_un_fallo_pasajero_se_reintenta_una_vez_y_termina_bien(monkeypatch, esperas, nombre, estado):
    guion = Guion(estado, PROVEEDORES[nombre][1])

    resultado = _explicar(monkeypatch, nombre, guion)

    assert resultado == EXPLICACION
    assert guion.llamadas == 2
    assert esperas == [1.5]


@pytest.mark.parametrize("nombre", ["gemini", "claude"])
def test_dos_503_seguidos_dan_el_error_de_siempre_sin_tercer_intento(monkeypatch, esperas, nombre):
    guion = Guion(503, 503, PROVEEDORES[nombre][1])

    with pytest.raises(ProviderUnavailableError) as atrapado:
        _explicar(monkeypatch, nombre, guion)

    assert atrapado.value.http_status == 503
    assert guion.llamadas == 2  # el tercero (que habría salido bien) nunca se pide
    assert esperas == [1.5]


@pytest.mark.parametrize("nombre", ["gemini", "claude"])
@pytest.mark.parametrize("estado", [400, 401, 403, 404])
def test_otros_4xx_no_se_reintentan(monkeypatch, esperas, nombre, estado):
    guion = Guion(estado, PROVEEDORES[nombre][1])

    with pytest.raises(ProviderUnavailableError) as atrapado:
        _explicar(monkeypatch, nombre, guion)

    assert atrapado.value.http_status == estado
    assert guion.llamadas == 1
    assert esperas == []


@pytest.mark.parametrize("nombre", ["gemini", "claude"])
@pytest.mark.parametrize("fallo", [TimeoutError("lento"), URLError("sin ruta")])
def test_tiempo_agotado_y_fallo_de_red_no_se_reintentan(monkeypatch, esperas, nombre, fallo):
    guion = Guion(fallo, PROVEEDORES[nombre][1])

    with pytest.raises(ProviderUnavailableError):
        _explicar(monkeypatch, nombre, guion)

    assert guion.llamadas == 1
    assert esperas == []


# --- En la ruta: el reintento vive dentro de UNA consulta del candado (la cuota no se cobra dos veces)

CUERPO_RUTA = {"archivo": "ejemplo.py", "linea": 3, "regla": "S102", "severidad": "alta",
               "fragmento": "eval(entrada)"}


@pytest.fixture
def ruta_con_gemini(monkeypatch, falso):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "5")
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    proveedor = GeminiProvider("llave-sintetica")
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: proveedor)
    return f"/proyectos/{PROYECTO_ANA}/hallazgos/F-001/explicacion"


def test_en_la_ruta_503_y_luego_200_cuenta_una_sola_consulta(
    cliente, falso, monkeypatch, esperas, ruta_con_gemini
):
    guion = Guion(503, CUERPO_GEMINI)
    monkeypatch.setattr("app.ia.gemini.urlopen", guion)

    r = cliente.post(ruta_con_gemini, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 200
    assert guion.llamadas == 2
    assert esperas == [1.5]
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"


def test_en_la_ruta_dos_503_dan_ia_no_responde_y_una_sola_consulta_fallida(
    cliente, falso, monkeypatch, esperas, ruta_con_gemini
):
    guion = Guion(503, 503)
    monkeypatch.setattr("app.ia.gemini.urlopen", guion)

    r = cliente.post(ruta_con_gemini, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {
        "codigo": "ia_no_responde",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }
    assert guion.llamadas == 2
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "error: sin_respuesta"
