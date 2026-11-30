import asyncio
import json
from urllib.error import HTTPError

import pytest

from app.ia.contracts import ExplanationRequest
from app.ia.factory import provider_from_environment
from app.ia.gemini import GeminiProvider
from app.ia.provider import ProviderUnavailableError
from app.ia.service import ExplanationService
from app.ia.simulated import SimulatedProvider


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch):
    for name in (
        "LLM_API_KEY", "LLM_PROVIDER", "LLM_PROVEEDOR", "LLM_MODEL", "LLM_MODELO",
        "LLM_PROVIDER_TIMEOUT_SECONDS",
    ):
        monkeypatch.delenv(name, raising=False)

    def forbidden_network(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", forbidden_network)
    monkeypatch.setattr("app.ia.gemini.urlopen", forbidden_network)
    # S042-P2: la pausa del reintento (1,5 s) no se duerme de verdad en esta suite.
    monkeypatch.setattr("app.ia.gemini.esperar_antes_de_reintentar", lambda: None, raising=False)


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


@pytest.mark.parametrize("field,value", [
    ("hallazgo_id", "otro"), ("archivo", "otro.py"), ("linea", 99), ("regla", "inventada"),
    ("contexto_usado", ["contexto-inventado"]),
])
def test_rejects_changed_finding_or_invented_context(field, value):
    payload = run(SimulatedProvider().generate_explanation(sample_request(), 1024))
    payload[field] = value
    result = run(ExplanationService(SimulatedProvider(response=payload), 1024).explain(sample_request()))
    assert result.status == "descartada"


def test_budget_is_shared_across_concurrent_findings():
    provider = SimulatedProvider()
    service = ExplanationService(provider, 2048, max_tokens_per_explanation=1024)

    async def batch():
        return await asyncio.gather(*(service.explain(sample_request()) for _ in range(3)))

    outcomes = run(batch())
    assert [item.status for item in outcomes] == ["sin_validar", "sin_validar", "sin_presupuesto"]
    assert service.remaining_output_tokens == 0
    assert provider.calls == 2


def test_failed_request_does_not_refund_budget_or_retry():
    provider = SimulatedProvider(delay_seconds=None)
    service = ExplanationService(provider, 1024, timeout_seconds=0.01)
    assert run(service.explain(sample_request())).status == "sin_respuesta"
    assert run(service.explain(sample_request())).status == "sin_presupuesto"
    assert provider.calls == 1


@pytest.mark.parametrize("status", [400, 401, 403, 404, 429, 503])
def test_http_failures_are_safe_and_preserve_static_notice(monkeypatch, status):
    def fail(request, timeout):
        raise HTTPError(request.full_url, status, "No exponer detalles externos", {}, None)

    monkeypatch.setattr("app.ia.gemini.urlopen", fail)
    provider = GeminiProvider("credencial-sintetica")
    with pytest.raises(ProviderUnavailableError) as caught:
        run(provider.generate_explanation(sample_request(), 1024))
    assert caught.value.http_status == status
    assert "credencial-sintetica" not in str(caught.value)
    outcome = run(ExplanationService(provider, 1024).explain(sample_request()))
    assert outcome.status == "sin_respuesta"
    assert "reporte estático" in outcome.warning


@pytest.mark.parametrize("response", [
    {}, {"candidates": []},
    {"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "{}"}]}}]},
    {"candidates": [{"content": {"parts": [{"text": "no es JSON"}]}}]},
    {"candidates": [{"content": {"parts": [{"text": "[]"}]}}]},
])
def test_malformed_or_truncated_gemini_response_is_discarded(response):
    provider = GeminiProvider("prueba", transport=lambda request, timeout: response)
    result = run(ExplanationService(provider, 1024).explain(sample_request()))
    assert result.status == "descartada"


def test_gemini_joins_text_parts_ignoring_thought_parts():
    payload = run(SimulatedProvider().generate_explanation(sample_request(), 1024))
    encoded = json.dumps(payload)
    response = {"candidates": [{"finishReason": "STOP", "content": {"parts": [
        {"text": "razonamiento privado", "thought": True},
        {"text": encoded[:25]}, {"text": encoded[25:]},
    ]}}]}
    provider = GeminiProvider("prueba", transport=lambda request, timeout: response)
    assert run(ExplanationService(provider, 1024).explain(sample_request())).status == "sin_validar"


def test_spanish_configuration_names_take_precedence(monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    monkeypatch.setenv("LLM_PROVIDER", "simulado")
    monkeypatch.setenv("LLM_MODELO", "gemini-3.5-flash-lite")
    monkeypatch.setenv("LLM_MODEL", "gemini-3.5-flash")
    monkeypatch.setenv("LLM_API_KEY", "prueba")
    assert provider_from_environment().model == "gemini-3.5-flash-lite"


def test_gemini_requires_key_and_rejects_url_in_model():
    with pytest.raises(ProviderUnavailableError):
        GeminiProvider("")
    with pytest.raises(ValueError):
        GeminiProvider("prueba", model="gemini-test?key=exponer")


def test_request_uses_header_not_url_and_respects_output_cap():
    request = GeminiProvider("prueba-secreta")._build_payload(sample_request(), 512)
    assert request.get_header("X-goog-api-key") == "prueba-secreta"
    assert "prueba-secreta" not in request.full_url
    body = json.loads(request.data)
    assert body["generationConfig"]["maxOutputTokens"] == 512
    assert body["generationConfig"]["temperature"] == 0


def test_gemini_alternatives_send_only_the_masked_function_without_network():
    """SP7-A11 (S027-P2): esquema propio, temperatura 0, solo la función enmascarada, sin llave."""
    from app.ia.contracts import MODEL_ALTERNATIVES_SCHEMA, CorrectionRequest
    from app.ia.service_alternativas import AlternativesService

    funcion = "def MiFuncion():\n    clave = 'ghp_1234567890abcdef1234567890abcdef1234'\n    return clave\n"
    # La función empieza en la línea 7 del archivo (H2 de S027-P2.1).
    archivo = "SECRETO_FUERA = 'zz-fuera-de-la-funcion-9b1c'\nA = 1\nB = 2\nC = 3\nD = 4\n\n" + funcion
    diff = (
        "--- a/calculos.py\n+++ b/calculos.py\n@@ -7,1 +7,1 @@\n"
        "-def MiFuncion():\n+def mi_funcion():\n"
    )
    captured = {}

    def transport(request, timeout_seconds):
        captured["request"] = request
        modelo = {
            "alternativas": [{
                "diff": diff,
                "explicacion": {
                    "que_cambia": "Renombra la función.",
                    "por_que_resuelve": "Deja de estar en CamelCase.",
                    "que_conserva": "Lo que devuelve.",
                },
            }],
            "razon_una_sola": "Solo hay un nombre razonable.",
        }
        return {
            "candidates": [{"content": {"parts": [{"text": json.dumps(modelo)}]}}],
            "usageMetadata": {"promptTokenCount": 120, "candidatesTokenCount": 80, "totalTokenCount": 200},
            "modelVersion": "gemini-3.5-flash-lite-001",
        }

    provider = GeminiProvider(api_key="llave-secreta-de-prueba-123", transport=transport)
    solicitud = CorrectionRequest(
        finding_id="F-9", file_path="calculos.py", line=7, rule="ruff N802", severity="baja",
        function_code=funcion, file_content=archivo, function_start_line=7, function_end_line=9,
    )
    hallazgo = {"id": "F-9", "archivo": "calculos.py", "linea": 7, "regla": "ruff N802", "severidad": "baja"}
    outcome = run(
        AlternativesService(provider, max_output_tokens=2048).propose_alternatives(
            solicitud, [{"ruta": "calculos.py", "contenido": archivo}], hallazgo
        )
    )

    request = captured["request"]
    texto = request.data.decode("utf-8")
    body = json.loads(texto)
    assert body["generationConfig"]["responseJsonSchema"] == MODEL_ALTERNATIVES_SCHEMA
    assert body["generationConfig"]["temperature"] == 0
    assert body["generationConfig"]["maxOutputTokens"] == 2048
    assert body["generationConfig"]["responseMimeType"] == "application/json"
    datos = body["contents"][0]["parts"][0]["text"]
    assert datos.startswith("DATOS_NO_CONFIABLES:\n")
    viaja = json.loads(datos.split("\n", 1)[1])
    enviado = viaja["funcion_afectada_no_confiable"]
    assert enviado.startswith("def MiFuncion():")
    # H2: el modelo sabe en qué línea del archivo empieza la función para numerar los bloques «@@».
    assert viaja["linea_inicio_funcion"] == 7
    assert "linea_inicio_funcion" in body["systemInstruction"]["parts"][0]["text"]
    # Lo que está fuera de la función (file_content) no viaja; el secreto de adentro va enmascarado.
    assert "zz-fuera-de-la-funcion-9b1c" not in texto
    assert "SECRETO_FUERA" not in texto
    assert "ghp_1234567890abcdef1234567890abcdef1234" not in texto
    # La llave va en el encabezado, nunca en el cuerpo ni en la URL.
    assert "llave-secreta-de-prueba-123" not in texto
    assert "llave-secreta-de-prueba-123" not in request.full_url
    assert request.get_header("X-goog-api-key") == "llave-secreta-de-prueba-123"
    # Lo que devuelve el modelo pasa por el servicio: revisiones y uso medidos por el código.
    respuesta = outcome.respuesta
    assert respuesta["alternativas"][0]["veredicto"]["cumple"] is True
    assert respuesta["razon_una_sola"] == "Solo hay un nombre razonable."
    assert respuesta["version"] == "gemini-3.5-flash-lite-001"
    assert respuesta["tokens"] == {"promptTokenCount": 120, "candidatesTokenCount": 80, "totalTokenCount": 200}


def test_json_schema_file_matches_validation_contract():
    from pathlib import Path

    from app.ia.contracts import EXPLANATION_SCHEMA

    schema_path = Path(__file__).parents[1] / "app/ia/explanation.schema.json"
    published = json.loads(schema_path.read_text(encoding="utf-8"))
    published.pop("$schema")
    published.pop("title")
    assert published == EXPLANATION_SCHEMA
