import asyncio
import json

from app.ia.contracts import ExplanationRequest
from app.ia.factory import provider_from_environment
from app.ia.gemini import GeminiProvider
from app.ia.service import ExplanationService
from app.ia.simulated import SimulatedProvider


def sample_request():
    return ExplanationRequest(
        finding_id="F-001",
        file_path="ejemplo.py",
        line=3,
        rule="S102",
        severity="alta",
        code_fragment="eval(entrada)",
    )


def run(coroutine):
    return asyncio.run(coroutine)


def test_simulated_provider_returns_valid_explanation_without_network():
    provider = SimulatedProvider()
    outcome = run(ExplanationService(provider, max_tokens_per_analysis=120).explain(sample_request()))

    assert outcome.status == "sin_validar"
    assert outcome.explanation is not None
    assert outcome.explanation.file_path == "ejemplo.py"
    assert provider.calls == 1


def test_zero_token_budget_does_not_consult_provider():
    provider = SimulatedProvider()
    outcome = run(ExplanationService(provider, max_tokens_per_analysis=0).explain(sample_request()))

    assert outcome.status == "sin_presupuesto"
    assert "tope de tokens" in outcome.warning
    assert provider.calls == 0


def test_timeout_from_simulated_provider_returns_static_report_notice():
    provider = SimulatedProvider(delay_seconds=None)
    outcome = run(
        ExplanationService(provider, max_tokens_per_analysis=120, timeout_seconds=0.01).explain(
            sample_request()
        )
    )

    assert outcome.status == "sin_respuesta"
    assert "reporte estático" in outcome.warning


def test_invalid_schema_is_discarded():
    provider = SimulatedProvider(response={"archivo": "ejemplo.py"})
    outcome = run(ExplanationService(provider, max_tokens_per_analysis=120).explain(sample_request()))

    assert outcome.status == "descartada"
    assert "esquema" in outcome.warning


def test_gemini_adapter_requests_json_schema_without_network():
    captured = {}

    def transport(request, timeout_seconds):
        captured["request"] = request
        captured["timeout"] = timeout_seconds
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": json.dumps(
                                    {
                                        "hallazgo_id": "F-001",
                                        "archivo": "ejemplo.py",
                                        "linea": 3,
                                        "regla": "S102",
                                        "explicacion": "Eval puede ejecutar texto no confiable como código.",
                                        "contexto_usado": [],
                                        "advertencias": [],
                                    }
                                )
                            }
                        ]
                    }
                }
            ]
        }

    provider = GeminiProvider(api_key="llave-de-prueba", transport=transport)
    outcome = run(ExplanationService(provider, max_tokens_per_analysis=120).explain(sample_request()))

    assert outcome.status == "sin_validar"
    assert captured["request"].get_header("Content-type") == "application/json"
    body = json.loads(captured["request"].data.decode("utf-8"))
    assert body["generationConfig"]["temperature"] == 0
    assert body["generationConfig"]["responseMimeType"] == "application/json"


def test_factory_defaults_to_simulated_provider_without_key(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    assert isinstance(provider_from_environment(), SimulatedProvider)


def test_factory_configures_gemini_from_environment_without_exposing_key(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("LLM_API_KEY", "llave-de-prueba")
    monkeypatch.setenv("LLM_MODEL", "gemini-3.5-flash")
    monkeypatch.setenv("LLM_PROVIDER_TIMEOUT_SECONDS", "22")

    provider = provider_from_environment()

    assert isinstance(provider, GeminiProvider)
    assert provider.model == "gemini-3.5-flash"
    assert provider.timeout_seconds == 22


def test_schema_rejects_explanation_longer_than_120_words():
    provider = SimulatedProvider(
        response={
            "hallazgo_id": "F-001",
            "archivo": "ejemplo.py",
            "linea": 3,
            "regla": "S102",
            "explicacion": "palabra " * 121,
            "contexto_usado": [],
            "advertencias": [],
        }
    )
    outcome = run(ExplanationService(provider, max_tokens_per_analysis=120).explain(sample_request()))

    assert outcome.status == "descartada"
