import asyncio
import json
from urllib.request import Request

import pytest

from app.ia.claude import ClaudeProvider, DEFAULT_CLAUDE_MODEL
from app.ia.contracts import (
    AgentStepRequest,
    CorrectionRequest,
    ExplanationRequest,
    ResponseValidationError,
)
from app.ia.factory import provider_from_environment
from app.ia.gemini import GeminiProvider
from app.ia.provider import ProviderUnavailableError
from app.ia.respaldo import ProveedorConRespaldo
from app.ia.service_alternativas import _limpiar_mojibake


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch):
    for name in (
        "LLM_API_KEY",
        "ANTHROPIC_API_KEY",
        "LLM_PROVIDER",
        "LLM_PROVEEDOR",
        "LLM_MODEL",
        "LLM_MODELO",
        "LLM_PROVIDER_TIMEOUT_SECONDS",
    ):
        monkeypatch.delenv(name, raising=False)

    def forbidden_network(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", forbidden_network)
    monkeypatch.setattr("app.ia.claude.urlopen", forbidden_network)


def sample_explanation_request():
    return ExplanationRequest(
        finding_id="F-001",
        file_path="ejemplo.py",
        line=3,
        rule="S102",
        severity="alta",
        code_fragment="eval(entrada)",
    )


def sample_correction_request():
    return CorrectionRequest(
        finding_id="F-001",
        file_path="ejemplo.py",
        line=3,
        rule="S102",
        severity="alta",
        function_code="def f(x):\n    return eval(x)\n",
        file_content="def f(x):\n    return eval(x)\n",
    )


def test_missing_api_key_raises_provider_unavailable():
    with pytest.raises(ProviderUnavailableError, match="ANTHROPIC_API_KEY no está configurada"):
        ClaudeProvider(api_key="")


def test_invalid_model_format_raises_value_error():
    with pytest.raises(ValueError, match="Modelo Claude inválido"):
        ClaudeProvider(api_key="valid-key", model="invalid model name")


def test_negative_timeout_raises_value_error():
    with pytest.raises(ValueError, match="timeout_seconds debe ser positivo"):
        ClaudeProvider(api_key="valid-key", timeout_seconds=-5.0)


def test_generate_explanation_tool_use_success():
    expected_output = {
        "hallazgo_id": "F-001",
        "archivo": "ejemplo.py",
        "linea": 3,
        "regla": "S102",
        "explicacion": "Se detectó eval en ejemplo.py línea 3 con regla S102.",
        "contexto_usado": [],
        "advertencias": [],
    }

    def mock_transport(req: Request, timeout: float):
        assert req.get_header("X-api-key") == "test-key"
        assert req.get_header("Anthropic-version") == "2023-06-01"
        data = json.loads(req.data.decode("utf-8"))
        assert data["model"] == DEFAULT_CLAUDE_MODEL
        return {
            "id": "msg_01",
            "model": DEFAULT_CLAUDE_MODEL,
            "content": [
                {
                    "type": "tool_use",
                    "id": "toolu_01",
                    "name": "entregar_explicacion",
                    "input": expected_output,
                }
            ],
            "usage": {"input_tokens": 120, "output_tokens": 45},
        }

    provider = ClaudeProvider(api_key="test-key", transport=mock_transport)
    result = asyncio.run(provider.generate_explanation(sample_explanation_request(), 512))

    assert result == expected_output
    assert provider.last_usage == {
        "promptTokenCount": 120,
        "candidatesTokenCount": 45,
        "totalTokenCount": 165,
    }
    assert provider.last_model_version == DEFAULT_CLAUDE_MODEL


def test_generate_correction_tool_use_success():
    expected_diff = "--- a/ejemplo.py\n+++ b/ejemplo.py\n@@ -1,2 +1,2 @@\n def f(x):\n-    return eval(x)\n+    return int(x)\n"

    def mock_transport(req: Request, timeout: float):
        return {
            "id": "msg_02",
            "model": DEFAULT_CLAUDE_MODEL,
            "content": [
                {
                    "type": "tool_use",
                    "id": "toolu_02",
                    "name": "entregar_correccion",
                    "input": {"diff": expected_diff},
                }
            ],
            "usage": {"input_tokens": 200, "output_tokens": 60},
        }

    provider = ClaudeProvider(api_key="test-key", transport=mock_transport)
    result = asyncio.run(provider.generate_correction(sample_correction_request(), 512))

    assert result == {"diff": expected_diff}
    assert provider.last_usage["promptTokenCount"] == 200


def test_text_fallback_with_markdown_fences():
    def mock_transport(req: Request, timeout: float):
        json_str = json.dumps({"diff": "--- a/ejemplo.py\n+++ b/ejemplo.py\n"})
        return {
            "id": "msg_03",
            "model": DEFAULT_CLAUDE_MODEL,
            "content": [{"type": "text", "text": f"```json\n{json_str}\n```"}],
            "usage": {"input_tokens": 50, "output_tokens": 30},
        }

    provider = ClaudeProvider(api_key="test-key", transport=mock_transport)
    result = asyncio.run(provider.generate_correction(sample_correction_request(), 512))
    assert result == {"diff": "--- a/ejemplo.py\n+++ b/ejemplo.py\n"}


def test_missing_data_block_raises_response_validation_error():
    def mock_transport(req: Request, timeout: float):
        return {
            "id": "msg_04",
            "model": DEFAULT_CLAUDE_MODEL,
            "content": [{"type": "text", "text": "Sin json aquí"}],
        }

    provider = ClaudeProvider(api_key="test-key", transport=mock_transport)
    with pytest.raises(ResponseValidationError, match="sin JSON utilizable"):
        asyncio.run(provider.generate_explanation(sample_explanation_request(), 512))


def test_claude_factory_selection(monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-key")
    monkeypatch.setenv("LLM_MODELO", "claude-3-5-sonnet-20241022")

    provider = provider_from_environment()
    assert isinstance(provider, ClaudeProvider)
    assert provider.api_key == "sk-ant-test-key"
    assert provider.model == "claude-3-5-sonnet-20241022"


def test_override_simulado_nunca_se_permite_por_cabecera(monkeypatch):
    """Por seguridad, 'simulado' jamás se puede forzar por cabecera cliente."""
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    monkeypatch.setenv("LLM_API_KEY", "test-gemini-key")
    monkeypatch.setenv("LLM_PROVEEDORES_PERMITIDOS", "gemini,claude")

    # Intentar forzar simulado por override
    provider = provider_from_environment(provider_override="simulado")
    # Debe ignorar 'simulado' y usar el proveedor configurado (gemini)
    assert isinstance(provider, GeminiProvider)


def test_override_ignorado_si_no_esta_en_lista_blanca(monkeypatch):
    """Si un proveedor solicitado por cabecera no está en la lista blanca, se ignora."""
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    monkeypatch.setenv("LLM_API_KEY", "test-gemini-key")
    # Lista blanca solo permite gemini (claude NO está permitido en el servidor)
    monkeypatch.setenv("LLM_PROVEEDORES_PERMITIDOS", "gemini")

    provider = provider_from_environment(provider_override="claude")
    # Debe ignorar claude y usar el configurado (gemini)
    assert isinstance(provider, GeminiProvider)


def test_override_permitido_si_esta_en_lista_blanca(monkeypatch):
    """Si el proveedor solicitado está en la lista blanca, se selecciona correctamente."""
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    monkeypatch.setenv("LLM_API_KEY", "test-gemini-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-claude-key")
    monkeypatch.setenv("LLM_PROVEEDORES_PERMITIDOS", "gemini,claude")

    provider = provider_from_environment(provider_override="claude")
    # S043-P1 (R12): la cabecera ya no elige sola; el envoltorio usa Claude solo si la aceptación
    # vigente del proyecto lo incluye (las pruebas de eso viven en test_respaldo_proveedor.py).
    assert isinstance(provider, ProveedorConRespaldo)
    assert isinstance(provider.preferido, ClaudeProvider)
    assert provider.preferido.model == "claude-haiku-5-5"
    assert isinstance(provider.principal, GeminiProvider)


def test_generate_alternatives_tool_use_success():
    expected_alts = {
        "alternativas": [
            {
                "diff": "--- a/ejemplo.py\n+++ b/ejemplo.py\n@@ -1,2 +1,2 @@\n def f(x):\n-    return eval(x)\n+    return int(x)\n",
                "explicacion": {
                    "que_cambia": "Sustituye eval por int.",
                    "por_que_resuelve": "Elimina ejecución arbitraria.",
                    "que_conserva": "Convierte cadenas numéricas.",
                },
            }
        ],
        "razon_una_sola": "Es la única conversión segura.",
    }

    def mock_transport(req: Request, timeout: float):
        data = json.loads(req.data.decode("utf-8"))
        assert data["tool_choice"]["name"] == "entregar_alternativas"
        return {
            "id": "msg_alt",
            "model": DEFAULT_CLAUDE_MODEL,
            "content": [
                {
                    "type": "tool_use",
                    "id": "toolu_alt",
                    "name": "entregar_alternativas",
                    "input": expected_alts,
                }
            ],
            "usage": {"input_tokens": 180, "output_tokens": 90},
        }

    provider = ClaudeProvider(api_key="test-key", transport=mock_transport)
    result = asyncio.run(provider.generate_alternatives(sample_correction_request(), 1024))
    assert result == expected_alts


def test_generate_agent_step_cleans_empty_herramienta_when_resumen_present():
    def mock_transport(req: Request, timeout: float):
        return {
            "id": "msg_agent",
            "model": DEFAULT_CLAUDE_MODEL,
            "content": [
                {
                    "type": "tool_use",
                    "id": "toolu_agent",
                    "name": "paso_agente",
                    "input": {
                        "herramienta": "",
                        "argumentos": {},
                        "resumen": "Diagnóstico resumido.",
                        "prioridad": [{"hallazgo_id": "H1", "razon": "Crítico"}],
                    },
                }
            ],
            "usage": {"input_tokens": 100, "output_tokens": 40},
        }

    provider = ClaudeProvider(api_key="test-key", transport=mock_transport)
    req = AgentStepRequest(
        analysis_id="aid-1",
        step=2,
        max_steps=6,
        tools=(("listar_hallazgos", "desc"),),
    )
    result = asyncio.run(provider.generate_agent_step(req, 768))
    assert "herramienta" not in result
    assert result["resumen"] == "Diagnóstico resumido."


def test_limpiar_mojibake_corrige_escapes_hex_en_espanol():
    sucio = (
        "Reemplaza el cuerpo de la funci<FE>n por pass para eliminar el c<FA>digo "
        "si la funci<FE>n debe permanecer vac<FA>a."
    )
    limpio = _limpiar_mojibake(sucio)
    assert limpio == (
        "Reemplaza el cuerpo de la función por pass para eliminar el código "
        "si la función debe permanecer vacía."
    )


