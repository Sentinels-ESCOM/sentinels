"""S043-P1: IA que no deja tirada la demo — log del fallo real, llave sin cruzar, 529 reintentable,
proveedor de respaldo dentro de la aceptación (RN-09) y GET /health/ia.

Sin red ni llaves reales: `urlopen` de cada proveedor se sustituye por un guion que cuenta las
llamadas. Las llaves son textos sintéticos; la «sembrada» existe solo para comprobar que nunca
aparece en el log. Los esperados (estados, conteos, textos) están escritos a mano (R5).
"""

import asyncio
import io
import json
import logging
from urllib.error import HTTPError

import pytest

from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR, uso_de_datos_de
from app.ia.claude import ClaudeProvider
from app.ia.contracts import ExplanationRequest
from app.ia.factory import provider_from_environment
from app.ia.gemini import GeminiProvider
from app.ia.provider import CODIGOS_CON_REINTENTO, ProviderUnavailableError
from app.ia.repositorio_supabase import aceptacion_que_vale
from app.ia.respaldo import ProveedorConRespaldo, con_proveedores_aceptados
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
ANA = con_token("token-ana")
BETO = con_token("token-beto")

LLAVE_CLAUDE = "llave-sintetica-claude-S043"
LLAVE_GEMINI = "llave-sintetica-gemini-S043"
MODELO_GEMINI = "gemini-3.5-flash-lite"
MODELO_CLAUDE = "claude-haiku-5-5"
MENSAJE_CAIDO = "El servicio externo no respondió; lo demás sigue funcionando."

EXPLICACION = {
    "hallazgo_id": "F-001",
    "archivo": "ejemplo.py",
    "linea": 3,
    "regla": "S102",
    "explicacion": "En ejemplo.py línea 3 la regla S102 marca un eval sobre texto no confiable.",
    "contexto_usado": [],
    "advertencias": [],
}
CUERPO_GEMINI = {
    "candidates": [{"content": {"parts": [{"text": json.dumps(EXPLICACION)}]}}],
    "modelVersion": MODELO_GEMINI,
}
CUERPO_CLAUDE = {
    "id": "msg_01",
    "model": MODELO_CLAUDE,
    "content": [{"type": "tool_use", "id": "t1", "name": "entregar_explicacion", "input": EXPLICACION}],
    "usage": {"input_tokens": 10, "output_tokens": 5},
}
CUERPO_RUTA = {
    "archivo": "ejemplo.py", "linea": 3, "regla": "S102", "severidad": "alta",
    "fragmento": "eval(entrada)",
}
RUTA_EXPLICACION = f"/proyectos/{PROYECTO_ANA}/hallazgos/F-001/explicacion"


class _Respuesta(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class Guion:
    """`urlopen` falso: cada llamada consume un paso (estado HTTP, (estado, cuerpo), excepción o
    cuerpo de éxito) y guarda la petición para revisar qué llave recibió el proveedor."""

    def __init__(self, *pasos):
        self.pasos = list(pasos)
        self.llamadas = 0
        self.peticiones = []

    def __call__(self, request, timeout=None):
        self.peticiones.append(request)
        paso = self.pasos[min(self.llamadas, len(self.pasos) - 1)]
        self.llamadas += 1
        if isinstance(paso, tuple):
            estado, cuerpo = paso
            raise HTTPError(
                request.full_url, estado, "detalle externo", {},
                io.BytesIO(json.dumps(cuerpo).encode("utf-8")),
            )
        if isinstance(paso, int):
            raise HTTPError(request.full_url, paso, "detalle externo", {}, io.BytesIO(b"{}"))
        if isinstance(paso, BaseException):
            raise paso
        return _Respuesta(json.dumps(paso).encode("utf-8"))


ERROR_401_CLAUDE = (401, {
    "type": "error",
    "error": {"type": "authentication_error", "message": "invalid x-api-key texto-crudo-del-proveedor"},
})
ERROR_529_CLAUDE = (529, {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}})
ERROR_503_GEMINI = (503, {"error": {"code": 503, "message": "texto-crudo", "status": "UNAVAILABLE"}})


@pytest.fixture(autouse=True)
def entorno(monkeypatch):
    for nombre in (
        "LLM_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "LLM_PROVIDER", "LLM_PROVEEDOR",
        "LLM_MODEL", "LLM_MODELO", "LLM_PROVIDER_TIMEOUT_SECONDS", "LLM_PROVEEDORES_PERMITIDOS",
        "LLM_PROVEEDOR_RESPALDO",
    ):
        monkeypatch.delenv(nombre, raising=False)

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    monkeypatch.setattr("app.ia.claude.urlopen", red_prohibida)
    monkeypatch.setattr("app.ia.gemini.urlopen", red_prohibida)
    # La pausa del único reintento (1,5 s) no se duerme de verdad.
    monkeypatch.setattr("app.ia.claude.esperar_antes_de_reintentar", lambda: None)
    monkeypatch.setattr("app.ia.gemini.esperar_antes_de_reintentar", lambda: None)


def claude_con_respaldo_gemini(monkeypatch, *, respaldo="gemini"):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_CLAUDE)
    monkeypatch.setenv("LLM_API_KEY", LLAVE_GEMINI)
    if respaldo is not None:
        monkeypatch.setenv("LLM_PROVEEDOR_RESPALDO", respaldo)


def guiones(monkeypatch, claude, gemini):
    monkeypatch.setattr("app.ia.claude.urlopen", claude)
    monkeypatch.setattr("app.ia.gemini.urlopen", gemini)
    return claude, gemini


def aceptar(falso, proveedor):
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, proveedor, uso_de_datos_de(proveedor)
    )


def _solicitud():
    return ExplanationRequest(
        finding_id="F-001", file_path="ejemplo.py", line=3, rule="S102", severity="alta",
        code_fragment="eval(entrada)",
    )


def _lineas_de_fallo(caplog):
    return [r for r in caplog.records if r.name == "app.ia.proveedor" and r.levelno == logging.WARNING]


# --- 1. Log del fallo real --------------------------------------------------------------------


def test_un_401_de_claude_deja_una_linea_con_estado_y_tipo_sin_la_llave(monkeypatch, caplog):
    sembrada = "llave-sembrada-S043-que-nunca-debe-salir"
    guion = Guion(ERROR_401_CLAUDE)
    monkeypatch.setattr("app.ia.claude.urlopen", guion)
    caplog.set_level(logging.WARNING, logger="app.ia.proveedor")

    with pytest.raises(ProviderUnavailableError) as atrapado:
        asyncio.run(ClaudeProvider(api_key=sembrada).generate_explanation(_solicitud(), 512))

    lineas = _lineas_de_fallo(caplog)
    assert len(lineas) == 1
    texto = lineas[0].getMessage()
    assert "proveedor=claude" in texto
    assert f"modelo={MODELO_CLAUDE}" in texto
    assert "http_status=401" in texto
    assert "tipo=authentication_error" in texto
    assert "duracion_ms=" in texto
    assert sembrada not in caplog.text
    # S043-P6: el mensaje del proveedor SÍ va al log del servidor (recortado), para saber la causa.
    assert "mensaje=invalid x-api-key texto-crudo-del-proveedor" in texto
    assert "eval(entrada)" not in caplog.text  # pero nunca el prompt
    assert "texto-crudo-del-proveedor" not in str(atrapado.value)  # ni a la excepción
    assert atrapado.value.http_status == 401
    assert atrapado.value.tipo == "authentication_error"
    assert sembrada not in str(atrapado.value)


def test_un_403_de_gemini_deja_una_linea_con_su_status_sin_la_llave(monkeypatch, caplog):
    sembrada = "llave-sembrada-gemini-S043"
    error = (403, {"error": {"code": 403, "message": "texto-crudo", "status": "PERMISSION_DENIED"}})
    monkeypatch.setattr("app.ia.gemini.urlopen", Guion(error))
    caplog.set_level(logging.WARNING, logger="app.ia.proveedor")

    with pytest.raises(ProviderUnavailableError):
        asyncio.run(GeminiProvider(sembrada).generate_explanation(_solicitud(), 512))

    lineas = _lineas_de_fallo(caplog)
    assert len(lineas) == 1
    texto = lineas[0].getMessage()
    assert "proveedor=gemini" in texto
    assert f"modelo={MODELO_GEMINI}" in texto
    assert "http_status=403" in texto
    assert "tipo=PERMISSION_DENIED" in texto
    assert sembrada not in caplog.text
    assert "mensaje=texto-crudo" in texto  # S043-P6: el mensaje del proveedor va al log


def test_un_tiempo_agotado_deja_una_linea_sin_respuesta(monkeypatch, caplog):
    monkeypatch.setattr("app.ia.claude.urlopen", Guion(TimeoutError("lento")))
    caplog.set_level(logging.WARNING, logger="app.ia.proveedor")

    with pytest.raises(ProviderUnavailableError):
        asyncio.run(ClaudeProvider(api_key=LLAVE_CLAUDE).generate_explanation(_solicitud(), 512))

    lineas = _lineas_de_fallo(caplog)
    assert len(lineas) == 1
    assert "http_status=sin_respuesta" in lineas[0].getMessage()
    assert "tipo=TimeoutError" in lineas[0].getMessage()


# --- 2. Sin llave cruzada ----------------------------------------------------------------------


def test_con_solo_llm_api_key_claude_queda_no_configurado_y_no_recibe_esa_llave(monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("LLM_API_KEY", LLAVE_GEMINI)
    recibidas = []
    original = ClaudeProvider.__init__

    def espiar(self, api_key, *args, **kwargs):
        recibidas.append(api_key)
        original(self, api_key, *args, **kwargs)

    monkeypatch.setattr(ClaudeProvider, "__init__", espiar)

    with pytest.raises(ProviderUnavailableError, match="ANTHROPIC_API_KEY no está configurada"):
        provider_from_environment()

    assert recibidas == [""]
    assert LLAVE_GEMINI not in recibidas


def test_gemini_no_usa_la_llave_de_anthropic(monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_CLAUDE)

    with pytest.raises(ProviderUnavailableError, match="LLM_API_KEY no está configurada"):
        provider_from_environment()


# --- 3. 529 se reintenta ---------------------------------------------------------------------


def test_529_esta_entre_los_codigos_con_reintento():
    assert CODIGOS_CON_REINTENTO == frozenset({429, 500, 503, 529})


def test_un_529_de_claude_se_reintenta_una_vez_y_termina_bien(monkeypatch):
    guion = Guion(ERROR_529_CLAUDE, CUERPO_CLAUDE)
    monkeypatch.setattr("app.ia.claude.urlopen", guion)

    resultado = asyncio.run(
        ClaudeProvider(api_key=LLAVE_CLAUDE).generate_explanation(_solicitud(), 512)
    )

    assert resultado == EXPLICACION
    assert guion.llamadas == 2


def test_dos_529_dan_el_error_con_su_tipo_sin_tercer_intento(monkeypatch):
    guion = Guion(ERROR_529_CLAUDE, ERROR_529_CLAUDE, CUERPO_CLAUDE)
    monkeypatch.setattr("app.ia.claude.urlopen", guion)

    with pytest.raises(ProviderUnavailableError) as atrapado:
        asyncio.run(ClaudeProvider(api_key=LLAVE_CLAUDE).generate_explanation(_solicitud(), 512))

    assert atrapado.value.http_status == 529
    assert atrapado.value.tipo == "overloaded_error"
    assert guion.llamadas == 2


# --- 4. Respaldo en la ruta: una consulta, el modelo real, y solo con la aceptación compuesta ---


def test_claude_401_y_gemini_200_responde_gemini_con_una_consulta_completada(
    cliente, falso, monkeypatch
):
    claude_con_respaldo_gemini(monkeypatch)
    aceptar(falso, "claude+gemini")
    claude, gemini = guiones(monkeypatch, Guion(ERROR_401_CLAUDE), Guion(CUERPO_GEMINI))

    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 200
    assert r.json()["modelo"] == MODELO_GEMINI
    assert claude.llamadas == 1  # 401 no se reintenta
    assert gemini.llamadas == 1
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"


def test_claude_529_dos_veces_y_gemini_200_responde_gemini(cliente, falso, monkeypatch):
    claude_con_respaldo_gemini(monkeypatch)
    aceptar(falso, "claude+gemini")
    claude, gemini = guiones(
        monkeypatch, Guion(ERROR_529_CLAUDE, ERROR_529_CLAUDE), Guion(CUERPO_GEMINI)
    )

    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 200
    assert r.json()["modelo"] == MODELO_GEMINI
    assert claude.llamadas == 2
    assert gemini.llamadas == 1
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"


def test_si_fallan_los_dos_es_el_503_de_hoy_y_una_consulta_fallida(cliente, falso, monkeypatch):
    claude_con_respaldo_gemini(monkeypatch)
    aceptar(falso, "claude+gemini")
    claude, gemini = guiones(
        monkeypatch, Guion(ERROR_401_CLAUDE), Guion(ERROR_503_GEMINI, ERROR_503_GEMINI)
    )

    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_CAIDO}
    assert claude.llamadas == 1
    assert gemini.llamadas == 2  # el 503 de Gemini también tiene su único reintento
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado.startswith("error:")


def test_sin_llave_de_respaldo_es_el_comportamiento_de_hoy(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_CLAUDE)
    monkeypatch.setenv("LLM_PROVEEDOR_RESPALDO", "gemini")  # pedido, pero sin LLM_API_KEY
    aceptar(falso, "claude")
    claude, gemini = guiones(monkeypatch, Guion(ERROR_401_CLAUDE), Guion(CUERPO_GEMINI))

    assert isinstance(provider_from_environment(), ClaudeProvider)  # sin envoltorio
    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_CAIDO}
    assert claude.llamadas == 1
    assert gemini.llamadas == 0
    assert len(falso.consultas) == 1


def test_negativa_aceptacion_solo_claude_no_cae_a_gemini(cliente, falso, monkeypatch):
    """RN-09 (condición 1 de Luis): «claude» sola vale solo para Claude; Gemini no se llama."""
    claude_con_respaldo_gemini(monkeypatch)
    aceptar(falso, "claude")
    claude, gemini = guiones(monkeypatch, Guion(ERROR_401_CLAUDE), Guion(CUERPO_GEMINI))

    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_RUTA, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_CAIDO}
    assert claude.llamadas == 1
    assert gemini.llamadas == 0
    assert len(falso.consultas) == 1


def test_negativa_cabecera_pide_gemini_con_aceptacion_solo_claude(cliente, falso, monkeypatch):
    """R12: X-Modelo-Preferido saltaba RN-09. Ahora solo elige lo que está en la aceptación."""
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_CLAUDE)
    monkeypatch.setenv("LLM_API_KEY", LLAVE_GEMINI)
    monkeypatch.setenv("LLM_PROVEEDORES_PERMITIDOS", "claude,gemini")
    monkeypatch.setenv("LLM_PROVEEDOR_RESPALDO", "ninguno")
    aceptar(falso, "claude")
    claude, gemini = guiones(monkeypatch, Guion(CUERPO_CLAUDE), Guion(CUERPO_GEMINI))

    r = cliente.post(
        RUTA_EXPLICACION, json=CUERPO_RUTA, headers={**ANA, "X-Modelo-Preferido": "gemini"}
    )

    assert r.status_code == 200
    assert r.json()["modelo"] == MODELO_CLAUDE
    assert claude.llamadas == 1
    assert gemini.llamadas == 0


def test_cabecera_pide_gemini_con_aceptacion_compuesta_si_lo_usa(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_CLAUDE)
    monkeypatch.setenv("LLM_API_KEY", LLAVE_GEMINI)
    monkeypatch.setenv("LLM_PROVEEDORES_PERMITIDOS", "claude,gemini")
    aceptar(falso, "claude+gemini")
    claude, gemini = guiones(monkeypatch, Guion(CUERPO_CLAUDE), Guion(CUERPO_GEMINI))

    r = cliente.post(
        RUTA_EXPLICACION, json=CUERPO_RUTA, headers={**ANA, "X-Modelo-Preferido": "gemini"}
    )

    assert r.status_code == 200
    assert r.json()["modelo"] == MODELO_GEMINI
    assert claude.llamadas == 0
    assert gemini.llamadas == 1


def test_una_respuesta_invalida_del_principal_no_pasa_al_respaldo(cliente, falso, monkeypatch):
    """El proveedor sí contestó (JSON inútil): no es una caída, no se gasta el respaldo."""
    claude_con_respaldo_gemini(monkeypatch)
    aceptar(falso, "claude+gemini")
    sin_json = {"id": "m", "model": MODELO_CLAUDE, "content": [{"type": "text", "text": "nada"}]}
    claude, gemini = guiones(monkeypatch, Guion(sin_json), Guion(CUERPO_GEMINI))

    cliente.post(RUTA_EXPLICACION, json=CUERPO_RUTA, headers=ANA)

    assert claude.llamadas == 1
    assert gemini.llamadas == 0


def test_respaldo_no_configurado_por_defecto_sin_lista_de_permitidos(monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_CLAUDE)
    monkeypatch.setenv("LLM_API_KEY", LLAVE_GEMINI)

    assert isinstance(provider_from_environment(), ClaudeProvider)
    monkeypatch.setenv("LLM_PROVEEDORES_PERMITIDOS", "claude,gemini")
    proveedor = provider_from_environment()
    assert isinstance(proveedor, ProveedorConRespaldo)
    assert isinstance(proveedor.respaldo, GeminiProvider)
    monkeypatch.setenv("LLM_PROVEEDOR_RESPALDO", "ninguno")
    assert isinstance(provider_from_environment(), ClaudeProvider)
    monkeypatch.setenv("LLM_PROVEEDOR_RESPALDO", "simulado")  # nunca simulado
    assert isinstance(provider_from_environment(), ClaudeProvider)


def test_en_el_agente_el_respaldo_se_queda_para_los_pasos_siguientes(monkeypatch):
    """Tras caer a Gemini, los pasos siguientes del mismo recorrido no vuelven a probar Claude."""
    claude_con_respaldo_gemini(monkeypatch)
    claude, gemini = guiones(monkeypatch, Guion(ERROR_401_CLAUDE), Guion(CUERPO_GEMINI))
    proveedor = provider_from_environment()

    async def dos_llamadas():
        with con_proveedores_aceptados(frozenset({"claude", "gemini"})):
            await proveedor.generate_explanation(_solicitud(), 512)
            await proveedor.generate_explanation(_solicitud(), 512)

    asyncio.run(dos_llamadas())

    assert claude.llamadas == 1
    assert gemini.llamadas == 2
    assert proveedor.name == "gemini"
    assert proveedor.model == MODELO_GEMINI


def test_fuera_del_candado_solo_se_usa_el_principal(monkeypatch):
    claude_con_respaldo_gemini(monkeypatch)
    claude, gemini = guiones(monkeypatch, Guion(ERROR_401_CLAUDE), Guion(CUERPO_GEMINI))

    with pytest.raises(ProviderUnavailableError):
        asyncio.run(provider_from_environment().generate_explanation(_solicitud(), 512))

    assert gemini.llamadas == 0


def _cuerpo_gemini(datos):
    return {"candidates": [{"content": {"parts": [{"text": json.dumps(datos)}]}}],
            "modelVersion": MODELO_GEMINI}


def test_generar_resumen_con_claude_en_401_lo_contesta_gemini_en_una_consulta(
    cliente, falso, monkeypatch
):
    """El caso de la clase del 2-dic: «Generar resumen» daba 503 ia_no_responde en 3 s."""
    claude_con_respaldo_gemini(monkeypatch)
    aceptar(falso, "claude+gemini")
    falso.guardar_analisis("token-ana", "ana-id", PROYECTO_ANA, {"total": 1}, [
        {"id": "S1", "archivo": "app.py", "linea": 3, "regla": "RF-07", "rf": "RF-07",
         "severidad": "media", "mensaje": "Función sin docstring."},
    ])
    hallazgo_id = "10000000-0000-4000-8000-000100000001"
    paso_1 = _cuerpo_gemini({"herramienta": "listar_hallazgos", "argumentos": {}})
    paso_2 = _cuerpo_gemini({
        "resumen": "El proyecto tiene una función sin docstring en app.py.",
        "prioridad": [{"hallazgo_id": hallazgo_id, "razon": "Es el único hallazgo."}],
    })
    claude, gemini = guiones(monkeypatch, Guion(ERROR_401_CLAUDE), Guion(paso_1, paso_2))

    r = cliente.post(
        f"/proyectos/{PROYECTO_ANA}/analisis/00000000-0000-4000-8000-000000000001/resumen",
        headers=ANA,
    )

    assert r.status_code == 200
    assert r.json()["modelo"] == MODELO_GEMINI
    assert [p["hallazgo_id"] for p in r.json()["prioridad"]] == [hallazgo_id]
    assert claude.llamadas == 1  # solo el primer paso; los siguientes van directo al respaldo
    assert gemini.llamadas == 2
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"


# --- La aceptación compuesta (RN-09, CU-09 C) -----------------------------------------------


def test_el_texto_compuesto_nombra_a_los_dos_y_avisa_lo_de_gemini():
    texto = uso_de_datos_de("claude+gemini")

    assert "Anthropic Claude" in texto
    assert "Google Gemini" in texto
    assert "capa gratuita" in texto
    assert "mejorar sus productos y sus modelos" in texto
    assert "No envíes datos personales ni secretos." in texto
    assert uso_de_datos_de("claude") == USO_DE_DATOS_POR_PROVEEDOR["claude"]
    assert uso_de_datos_de("claude+claude") is None
    assert uso_de_datos_de("claude+simulado") is None


def test_aceptacion_que_vale_con_compuesta_y_sencilla():
    fila = {"owner_id": "ana-id", "revocada_en": None, "proveedor": "claude+gemini",
            "proyecto_id": PROYECTO_ANA, "uso_de_datos": "x", "otorgada_en": "2026-12-02T00:00:00Z"}

    assert aceptacion_que_vale(fila, "ana-id", "claude") is not None
    assert aceptacion_que_vale(fila, "ana-id", "gemini") is not None
    assert aceptacion_que_vale({**fila, "proveedor": "claude"}, "ana-id", "gemini") is None
    assert aceptacion_que_vale({**fila, "proveedor": "claude"}, "ana-id", "claude") is not None
    assert aceptacion_que_vale({**fila, "proveedor": "claudette"}, "ana-id", "claude") is None


def test_con_respaldo_se_ofrece_la_compuesta_y_al_aceptar_reemplaza_la_sencilla(
    cliente, falso, monkeypatch
):
    claude_con_respaldo_gemini(monkeypatch)
    aceptar(falso, "claude")
    ruta = f"/proyectos/{PROYECTO_ANA}/aceptacion-ia"

    antes = cliente.get(ruta, headers=ANA).json()
    assert antes["vigente"] is False
    assert antes["proveedor"] == "claude+gemini"
    assert "Google Gemini" in antes["uso_de_datos"]

    r = cliente.post(ruta, headers=ANA)
    assert r.status_code == 201
    assert r.json()["proveedor"] == "claude+gemini"
    vigentes = [a for a in falso.aceptaciones if a["revocada_en"] is None]
    assert [a["proveedor"] for a in vigentes] == ["claude+gemini"]
    assert len(falso.aceptaciones) == 2  # la sencilla queda en el historial, revocada

    despues = cliente.get(ruta, headers=ANA).json()
    assert despues["vigente"] is True
    assert despues["proveedor"] == "claude+gemini"


def test_sin_respaldo_la_aceptacion_es_la_de_siempre(cliente, falso, monkeypatch):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_CLAUDE)
    aceptar(falso, "claude")

    r = cliente.get(f"/proyectos/{PROYECTO_ANA}/aceptacion-ia", headers=ANA).json()

    assert r["vigente"] is True
    assert r["proveedor"] == "claude"


# --- 5. GET /health/ia --------------------------------------------------------------------------


@pytest.fixture
def salud(monkeypatch, falso):
    from app.rutas import salud_ia

    salud_ia.vaciar_cache()
    instante = [1000.0]
    monkeypatch.setattr(salud_ia, "reloj", lambda: instante[0])
    falso.administradores = {"ana-id"}
    yield instante
    salud_ia.vaciar_cache()


def test_health_ia_exige_sesion_de_administrador(cliente, salud):
    assert cliente.get("/health/ia").status_code == 401
    r = cliente.get("/health/ia", headers=BETO)
    assert r.status_code == 403
    assert r.json()["codigo"] == "sin_permiso"


def test_health_ia_dice_que_falla_claude_y_que_gemini_contesta(cliente, falso, monkeypatch, salud):
    claude_con_respaldo_gemini(monkeypatch)
    claude, gemini = guiones(monkeypatch, Guion(ERROR_401_CLAUDE), Guion({"candidates": []}))

    r = cliente.get("/health/ia", headers=ANA)

    assert r.status_code == 200
    datos = r.json()
    por_nombre = {p["proveedor"]: p for p in datos["proveedores"]}
    assert por_nombre["claude"]["estado"] == "falla"
    assert por_nombre["claude"]["http_status"] == 401
    assert por_nombre["claude"]["tipo"] == "authentication_error"
    assert por_nombre["gemini"]["estado"] == "ok"
    assert isinstance(por_nombre["gemini"]["latencia_ms"], int)
    assert datos["principal"] == "claude"
    assert datos["respaldo"] == "gemini"
    assert datos["en_cache"] is False
    assert LLAVE_CLAUDE not in r.text and LLAVE_GEMINI not in r.text
    assert "texto-crudo-del-proveedor" not in r.text
    # S043-P6: la sonda de Claude tiene la forma de una petición real (system, herramienta, tool_choice)
    # y ningún código de usuarios; el detalle está en test_claude_sin_temperatura.py.
    cuerpo_claude = json.loads(claude.peticiones[0].data)
    assert cuerpo_claude["messages"] == [{"role": "user", "content": "ping"}]
    assert "tools" in cuerpo_claude and "tool_choice" in cuerpo_claude and "system" in cuerpo_claude
    assert json.loads(gemini.peticiones[0].data)["generationConfig"]["maxOutputTokens"] == 8
    # No consume cuota de nadie.
    assert falso.consultas == []


def test_health_ia_guarda_cinco_minutos(cliente, monkeypatch, salud):
    claude_con_respaldo_gemini(monkeypatch)
    claude, gemini = guiones(monkeypatch, Guion({"content": []}), Guion({"candidates": []}))

    cliente.get("/health/ia", headers=ANA)
    salud[0] += 299
    segunda = cliente.get("/health/ia", headers=ANA).json()
    assert segunda["en_cache"] is True
    assert (claude.llamadas, gemini.llamadas) == (1, 1)

    salud[0] += 2  # 301 s después de la primera
    tercera = cliente.get("/health/ia", headers=ANA).json()
    assert tercera["en_cache"] is False
    assert (claude.llamadas, gemini.llamadas) == (2, 2)


def test_health_ia_sin_llaves_dice_no_configurado_sin_llamar(cliente, monkeypatch, salud):
    monkeypatch.setenv("LLM_PROVEEDOR", "claude")

    datos = cliente.get("/health/ia", headers=ANA).json()

    assert {p["proveedor"]: p["estado"] for p in datos["proveedores"]} == {
        "gemini": "no_configurado",
        "claude": "no_configurado",
    }
    assert datos["respaldo"] is None


def test_health_sigue_igual(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200
    assert set(r.json()) == {"status", "version", "motor", "ia", "entorno_aislado"}
