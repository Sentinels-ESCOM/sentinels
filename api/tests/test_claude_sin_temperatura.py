"""S043-P6: Claude sin `temperature`, `tool_choice` tolerante, mensaje del proveedor en el log y sonda real.

El 2-dic el log de producción dijo: claude / claude-haiku-5-5 / 400 invalid_request_error / 114 ms, mientras
`/health/ia` decía «ok»: la sonda mandaba solo model, max_tokens y messages; las peticiones reales además
`temperature: 0`, `system`, `tools` y un `tool_choice` forzado. Sin red ni llaves reales: `urlopen` es un guion.
Los esperados (cuerpos, conteos, textos) están escritos a mano.
"""

import asyncio
import json
import logging

import pytest

from app.ia.candado import uso_de_datos_de
from app.ia.claude import ClaudeProvider
from app.ia.contracts import (
    AgentStepRequest,
    CorrectionRequest,
    ExplanationRequest,
    RuleCheckRequest,
    RuleFile,
    TestGenerationRequest,
)
from app.ia.provider import ProviderUnavailableError
from tests.conftest import con_token
from tests.test_respaldo_proveedor import (
    CUERPO_CLAUDE,
    CUERPO_RUTA,
    PROYECTO_ANA,
    RUTA_EXPLICACION,
    Guion,
)

ANA = con_token("token-ana")
LLAVE = "llave-sintetica-claude-P6"
MENSAJE_TOOL_CHOICE = (
    "tool_choice: Forced tool use is not supported for this model; use tool_choice type auto"
)
ERROR_400_TOOL_CHOICE = (400, {"type": "error", "error": {"type": "invalid_request_error", "message": MENSAJE_TOOL_CHOICE}})
ERROR_400_OTRO = (400, {"type": "error", "error": {"type": "invalid_request_error", "message": "max_tokens: valor fuera de rango"}})


@pytest.fixture(autouse=True)
def entorno(monkeypatch):
    for nombre in (
        "LLM_API_KEY", "ANTHROPIC_API_KEY", "LLM_PROVEEDOR", "LLM_MODELO", "LLM_PROVEEDORES_PERMITIDOS",
        "LLM_PROVEEDOR_RESPALDO",
    ):
        monkeypatch.delenv(nombre, raising=False)

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    monkeypatch.setattr("app.ia.claude.urlopen", red_prohibida)
    monkeypatch.setattr("app.ia.claude.esperar_antes_de_reintentar", lambda: None)


def _solicitud():
    return ExplanationRequest(
        finding_id="F-001", file_path="ejemplo.py", line=3, rule="S102", severity="alta",
        code_fragment="eval(entrada)",
    )


def _correccion():
    return CorrectionRequest(
        finding_id="F-001", file_path="ejemplo.py", line=3, rule="S102", severity="alta",
        function_code="def f(x):\n    return eval(x)\n", file_content="def f(x):\n    return eval(x)\n",
    )


# --- 1. Ninguna petición a Claude lleva temperature, top_p ni top_k ----------------------------


def _cuerpos_de_todas_las_operaciones() -> list[dict]:
    """El cuerpo que sale en CADA operación de IA de Claude (explicar, corregir, alternativas, contexto,
    agente, regla y pruebas) más el de la sonda."""
    cuerpos: list[dict] = []

    def transporte(peticion, timeout):
        cuerpos.append(json.loads(peticion.data))
        return CUERPO_CLAUDE

    proveedor = ClaudeProvider(api_key=LLAVE, transport=transporte)

    async def todo():
        for llamar in (
            lambda: proveedor.generate_explanation(_solicitud(), 512),
            lambda: proveedor.generate_correction(_correccion(), 512),
            lambda: proveedor.generate_alternatives(_correccion(), 512),
            lambda: proveedor.generate_context_elements("El sistema debe cobrar.", 512),
            lambda: proveedor.generate_agent_step(
                AgentStepRequest(
                    analysis_id="a", step=1, max_steps=3, tools=[], history=[], context_ids=(),
                    context_items=(), context_truncated=False,
                ), 512),
            lambda: proveedor.generate_rule_matches(
                RuleCheckRequest(rule="Todo cobro es mayor a 10.", files=[RuleFile(path="a.py", content="x = 1")]),
                512),
            lambda: proveedor.generate_tests(
                TestGenerationRequest(
                    finding_id="F-001", file_path="a.py", function_name="f",
                    function_code="def f():\n    return 1\n", line=1, rule="ruff D103",
                    severity="baja"), 512),
        ):
            try:
                await llamar()
            except Exception:  # noqa: BLE001  (la respuesta simulada no cumple todos los esquemas; el cuerpo ya salió)
                pass
        await proveedor.probar_conexion()

    asyncio.run(todo())
    return cuerpos


def test_ninguna_peticion_a_claude_lleva_temperature_top_p_ni_top_k():
    cuerpos = _cuerpos_de_todas_las_operaciones()

    assert len(cuerpos) == 8  # 7 operaciones + la sonda
    for cuerpo in cuerpos:
        assert "temperature" not in cuerpo
        assert "top_p" not in cuerpo
        assert "top_k" not in cuerpo
        assert cuerpo["model"] == "claude-haiku-5-5"
        assert cuerpo["tool_choice"]["type"] == "tool"  # el forzado sigue siendo lo normal
        assert cuerpo["max_tokens"] >= 1024


# --- 2. tool_choice a prueba de modelo -------------------------------------------------------


def test_un_400_de_tool_choice_se_reintenta_una_vez_con_auto_y_strict(monkeypatch):
    guion = Guion(ERROR_400_TOOL_CHOICE, CUERPO_CLAUDE)
    monkeypatch.setattr("app.ia.claude.urlopen", guion)

    resultado = asyncio.run(ClaudeProvider(api_key=LLAVE).generate_explanation(_solicitud(), 512))

    assert resultado["hallazgo_id"] == "F-001"
    assert guion.llamadas == 2
    primero, segundo = (json.loads(p.data) for p in guion.peticiones)
    assert primero["tool_choice"]["type"] == "tool"
    assert segundo["tool_choice"] == {"type": "auto"}
    assert segundo["tools"][0]["strict"] is True
    # Lo demás de la petición queda igual y la llave viaja igual.
    assert segundo["system"] == primero["system"] and segundo["messages"] == primero["messages"]
    assert segundo["tools"][0]["name"] == primero["tools"][0]["name"]
    assert guion.peticiones[1].get_header("X-api-key") == LLAVE


def test_otro_400_no_se_reintenta(monkeypatch):
    guion = Guion(ERROR_400_OTRO, CUERPO_CLAUDE)
    monkeypatch.setattr("app.ia.claude.urlopen", guion)

    with pytest.raises(ProviderUnavailableError) as atrapado:
        asyncio.run(ClaudeProvider(api_key=LLAVE).generate_explanation(_solicitud(), 512))

    assert atrapado.value.http_status == 400
    assert guion.llamadas == 1


def test_si_el_segundo_intento_tambien_da_400_no_hay_tercero(monkeypatch):
    guion = Guion(ERROR_400_TOOL_CHOICE, ERROR_400_TOOL_CHOICE, CUERPO_CLAUDE)
    monkeypatch.setattr("app.ia.claude.urlopen", guion)

    with pytest.raises(ProviderUnavailableError):
        asyncio.run(ClaudeProvider(api_key=LLAVE).generate_explanation(_solicitud(), 512))

    assert guion.llamadas == 2


def test_en_la_ruta_el_reintento_de_tool_choice_cuenta_una_sola_consulta(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE)
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.otorgar_aceptacion("token-ana", "ana-id", PROYECTO_ANA, "claude", uso_de_datos_de("claude"))
    guion = Guion(ERROR_400_TOOL_CHOICE, CUERPO_CLAUDE)
    monkeypatch.setattr("app.ia.claude.urlopen", guion)

    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 200
    assert guion.llamadas == 2
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"


# --- 3. El log lleva el mensaje del proveedor, recortado y sin llave ------------------------------


def test_el_log_lleva_el_mensaje_recortado_a_200_y_no_la_llave(monkeypatch, caplog):
    largo = "temperature: no se admite para este modelo. " + ("x" * 400) + f" llave {LLAVE} fin"
    guion = Guion((400, {"error": {"type": "invalid_request_error", "message": largo}}))
    monkeypatch.setattr("app.ia.claude.urlopen", guion)
    caplog.set_level(logging.WARNING, logger="app.ia.proveedor")

    with pytest.raises(ProviderUnavailableError) as atrapado:
        asyncio.run(ClaudeProvider(api_key=LLAVE).generate_explanation(_solicitud(), 512))

    texto = [r.getMessage() for r in caplog.records if r.name == "app.ia.proveedor"][-1]
    assert "http_status=400" in texto and "tipo=invalid_request_error" in texto
    assert "mensaje=temperature: no se admite para este modelo." in texto
    mensaje = texto.split("mensaje=", 1)[1]
    assert len(mensaje) == 200  # recortado
    assert LLAVE not in caplog.text
    assert "eval(entrada)" not in caplog.text  # ni el prompt
    assert "temperature" not in str(atrapado.value)  # el mensaje no pasa a la excepción


def test_si_el_mensaje_repite_la_llave_sale_tachada(monkeypatch, caplog):
    guion = Guion((401, {"error": {"type": "authentication_error", "message": f"invalid x-api-key {LLAVE}"}}))
    monkeypatch.setattr("app.ia.claude.urlopen", guion)
    caplog.set_level(logging.WARNING, logger="app.ia.proveedor")

    with pytest.raises(ProviderUnavailableError):
        asyncio.run(ClaudeProvider(api_key=LLAVE).generate_explanation(_solicitud(), 512))

    assert LLAVE not in caplog.text
    assert "mensaje=invalid x-api-key [REDACTED]" in caplog.text


def test_el_cliente_no_ve_el_mensaje_del_proveedor(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE)
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.otorgar_aceptacion("token-ana", "ana-id", PROYECTO_ANA, "claude", uso_de_datos_de("claude"))
    monkeypatch.setattr("app.ia.claude.urlopen", Guion(ERROR_400_OTRO))

    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {
        "codigo": "ia_no_responde",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }
    assert "max_tokens" not in r.text


# --- 4. La sonda tiene la forma de una petición real -------------------------------------------


def test_la_sonda_manda_system_herramienta_tool_choice_y_el_mismo_max_tokens(monkeypatch):
    guion = Guion(CUERPO_CLAUDE)
    monkeypatch.setattr("app.ia.claude.urlopen", guion)

    asyncio.run(ClaudeProvider(api_key=LLAVE).probar_conexion())

    cuerpo = json.loads(guion.peticiones[0].data)
    assert set(cuerpo) == {"model", "max_tokens", "system", "messages", "tools", "tool_choice"}
    assert "temperature" not in cuerpo
    assert cuerpo["messages"] == [{"role": "user", "content": "ping"}]  # sin código de usuarios
    assert cuerpo["max_tokens"] == 1024  # max(TOKENS_SONDA, 1024): el mismo cálculo que _build_request
    assert cuerpo["tool_choice"] == {"type": "tool", "name": "sonda_de_salud"}
    assert [t["name"] for t in cuerpo["tools"]] == ["sonda_de_salud"]
    assert cuerpo["tools"][0]["input_schema"]["required"] == ["ok"]


def test_si_la_real_falla_con_400_la_sonda_tambien_falla(monkeypatch):
    """R13: antes la sonda daba «ok» mientras la real recibía 400. Con el mismo cuerpo, el mismo 400."""
    def rechaza_lo_que_rechazaba_anthropic(peticion, timeout=None):
        cuerpo = json.loads(peticion.data)
        # Lo que la sonda vieja mandaba (sin temperature) pasaba; lo real (con temperature) daba 400.
        if "temperature" in cuerpo:
            return Guion(ERROR_400_OTRO)(peticion, timeout)
        return Guion(CUERPO_CLAUDE)(peticion, timeout)

    monkeypatch.setattr("app.ia.claude.urlopen", rechaza_lo_que_rechazaba_anthropic)
    # Con el arreglo ninguna lleva temperature: real y sonda pasan.
    asyncio.run(ClaudeProvider(api_key=LLAVE).probar_conexion())
    asyncio.run(ClaudeProvider(api_key=LLAVE).generate_explanation(_solicitud(), 512))

    # Si alguien vuelve a poner temperature en las reales, la sonda lo ve porque comparte el constructor.
    original = ClaudeProvider._build_request

    def con_temperature(self, *a, **k):
        peticion = original(self, *a, **k)
        cuerpo = json.loads(peticion.data)
        cuerpo["temperature"] = 0
        peticion.data = json.dumps(cuerpo).encode("utf-8")
        return peticion

    monkeypatch.setattr(ClaudeProvider, "_build_request", con_temperature)
    with pytest.raises(ProviderUnavailableError) as sonda:
        asyncio.run(ClaudeProvider(api_key=LLAVE).probar_conexion())
    with pytest.raises(ProviderUnavailableError) as real:
        asyncio.run(ClaudeProvider(api_key=LLAVE).generate_explanation(_solicitud(), 512))
    assert sonda.value.http_status == real.value.http_status == 400
