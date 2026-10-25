"""SP5-A07.1 · Enmascarar secretos antes del proveedor de IA (Luis; escrito en la S019).

Los secretos de estas pruebas son INVENTADOS: tienen la forma del patrón y nada más. Se arman por
partes para que ningún escáner los confunda con llaves reales. Esperados escritos a mano (R5).
"""

import asyncio
import json

import pytest

from app.ia.contracts import ContextItem, ExplanationRequest
from app.ia.enmascarar import EnmascaradoFallo, detector_provisional, enmascarar
from app.ia.gemini import GeminiProvider
from app.ia.service import ExplanationService
from app.ia.simulated import SimulatedProvider

MARCA = "«secreto enmascarado»"

# ghp_ + 36 letras o dígitos; AKIA + 16 mayúsculas o dígitos. Inventados.
TOKEN_GITHUB = "ghp_" + "SentinelsPruebaFalsa" + "0123456789012345"
LLAVE_AWS = "AKIA" + "FALSOSENTINELS00"
CONTRASENA = "contrasena-de-prueba-falsa"

FRAGMENTO = (
    f'GITHUB = "{TOKEN_GITHUB}"\n'
    f"aws = '{LLAVE_AWS}'\n"
    f'password = "{CONTRASENA}"\n'
    "conectar(GITHUB, aws, password)"
)
FRASE = f"El equipo usa {TOKEN_GITHUB} y {LLAVE_AWS}; la base usa password = '{CONTRASENA}'."
SECRETOS = (TOKEN_GITHUB, LLAVE_AWS, CONTRASENA)


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    monkeypatch.setattr("app.ia.gemini.urlopen", red_prohibida)


def solicitud(fragmento=FRAGMENTO, frase=FRASE):
    return ExplanationRequest(
        finding_id="F-001",
        file_path="app/conexion.py",
        line=3,
        rule="ruff F401",
        severity="baja",
        code_fragment=fragmento,
        context_items=(ContextItem(identifier="E1", phrase=frase),),
    )


def explicar(proveedor, request, **opciones):
    servicio = ExplanationService(proveedor, max_tokens_per_analysis=1024, **opciones)
    return servicio, asyncio.run(servicio.explain(request))


# --- Lo que llega al proveedor ---------------------------------------------------------------------


def test_ningun_secreto_completo_llega_al_proveedor():
    proveedor = SimulatedProvider()
    request = solicitud()

    _, resultado = explicar(proveedor, request)

    assert resultado.status == "sin_validar"
    assert proveedor.calls == 1
    recibido = repr(proveedor.recibidos)
    for secreto in SECRETOS:
        assert recibido.count(secreto) == 0
    (enviado,) = proveedor.recibidos
    assert enviado.code_fragment.count(MARCA) == 3
    assert enviado.context_items[0].phrase.count(MARCA) == 3
    assert enviado.code_fragment == (
        f'GITHUB = "{MARCA}"\n'
        f"aws = '{MARCA}'\n"
        f'password = "{MARCA}"\n'
        "conectar(GITHUB, aws, password)"
    )


def test_el_request_original_no_se_modifica():
    proveedor = SimulatedProvider()
    request = solicitud()

    explicar(proveedor, request)

    assert request.code_fragment == FRAGMENTO
    assert request.context_items[0].phrase == FRASE


def test_el_cuerpo_que_se_manda_a_gemini_va_enmascarado():
    capturado = {}

    def transporte(peticion, timeout):
        capturado["cuerpo"] = peticion.data.decode("utf-8")
        respuesta = {
            "hallazgo_id": "F-001", "archivo": "app/conexion.py", "linea": 3, "regla": "ruff F401",
            "explicacion": "En app/conexion.py, línea 3, ruff F401 marca un import sin usar.",
            "contexto_usado": [], "advertencias": [],
        }
        return {"candidates": [{"content": {"parts": [{"text": json.dumps(respuesta)}]}}]}

    proveedor = GeminiProvider(api_key="llave-de-prueba", transport=transporte)
    _, resultado = explicar(proveedor, solicitud())

    assert resultado.status == "sin_validar"
    for secreto in SECRETOS:
        assert secreto not in capturado["cuerpo"]
    datos = json.loads(capturado["cuerpo"])["contents"][0]["parts"][0]["text"]
    assert json.loads(datos.removeprefix("DATOS_NO_CONFIABLES:\n"))[
        "fragmento_codigo_no_confiable"
    ].count(MARCA) == 3


def test_un_valor_leido_del_entorno_no_se_enmascara():
    fragmento = 'password = os.environ["X"]\ntoken = os.getenv("TOKEN")'
    proveedor = SimulatedProvider()

    explicar(proveedor, solicitud(fragmento=fragmento, frase="Sin secretos."))

    assert proveedor.recibidos[0].code_fragment == fragmento
    assert enmascarar(fragmento, detector_provisional) == (fragmento, 0)


def test_si_el_detector_falla_no_se_manda_nada_y_no_se_gasta_presupuesto():
    def detector_roto(texto):
        raise RuntimeError("el detector se cayó")

    proveedor = SimulatedProvider()
    servicio, resultado = explicar(proveedor, solicitud(), detector=detector_roto)

    assert resultado.status == "sin_respuesta"
    assert "no se envió nada al proveedor" in resultado.warning
    assert proveedor.calls == 0
    assert proveedor.recibidos == []
    assert servicio.remaining_output_tokens == 1024


def test_un_tramo_invalido_del_detector_tambien_detiene_el_envio():
    proveedor = SimulatedProvider()

    _, resultado = explicar(proveedor, solicitud(), detector=lambda texto: [(5, 99_999)])

    assert resultado.status == "sin_respuesta"
    assert proveedor.calls == 0


# --- La pieza: enmascarar y el detector provisional ------------------------------------------------


def test_tramos_encimados_se_fusionan():
    texto = "abcdefghijklmn"

    assert enmascarar(texto, lambda t: [(3, 8), (0, 5), (10, 12)]) == (f"{MARCA}ij{MARCA}mn", 2)


def test_tramos_que_se_tocan_quedan_en_una_sola_marca():
    assert enmascarar("abcdef", lambda t: [(0, 2), (2, 4)]) == (f"{MARCA}ef", 1)


def test_sin_tramos_el_texto_sale_igual():
    assert enmascarar("x = 1", lambda t: []) == ("x = 1", 0)


def test_detector_que_falla_lanza_enmascarado_fallo():
    def roto(texto):
        raise KeyError("x")

    with pytest.raises(EnmascaradoFallo, match="KeyError"):
        enmascarar("x = 1", roto)


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        (f"t = '{TOKEN_GITHUB}'", f"t = '{MARCA}'"),
        (f"clave={LLAVE_AWS};", f"clave={MARCA};"),
        (f'password = "{CONTRASENA}"', f'password = "{MARCA}"'),
        (f"API_KEY='{CONTRASENA}'", f"API_KEY='{MARCA}'"),
        (f'db_token = "{CONTRASENA}"', f'db_token = "{MARCA}"'),
        (f'secret= "{CONTRASENA}"', f'secret= "{MARCA}"'),
    ],
)
def test_el_detector_provisional_marca_solo_el_valor(texto, esperado):
    assert enmascarar(texto, detector_provisional)[0] == esperado


@pytest.mark.parametrize(
    "texto",
    [
        "ghp_corto123",                      # menos de 36 caracteres después de ghp_
        "AKIAminusculas0000000",             # AKIA seguido de minúsculas
        'password == "comparacion"',         # comparación, no asignación
        'password = os.environ["X"]',        # viene del entorno
        'contrasena = "no-es-un-nombre-vigilado"',
    ],
)
def test_el_detector_provisional_no_marca_lo_que_no_es(texto):
    assert enmascarar(texto, detector_provisional) == (texto, 0)
