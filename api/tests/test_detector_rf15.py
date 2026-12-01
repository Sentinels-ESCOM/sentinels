"""SP5-A07 con el detector de RF-15 (SP5-A02): ningún secreto completo llega al proveedor simulado,
ni en la explicación, ni en la corrección, ni en el contexto (PA-019.3).

Los secretos son INVENTADOS: tienen la forma del patrón y nada más, armados por partes. Los dos
últimos criterios (contraseña con nombre en español y cadena al azar con nombre de llave) no los
cubre el detector provisional: son los que prueban que el detector por omisión es el de RF-15.
Esperados escritos a mano.
"""

import asyncio
from pathlib import Path

import pytest

from app.ia.contracts import ContextItem, CorrectionRequest, ExplanationRequest
from app.ia.enmascarar import (
    MARCA_SECRETO,
    detector_por_omision,
    detector_provisional,
    detector_rf15,
    enmascarar,
)
from app.ia.service import ExplanationService
from app.ia.service_correccion import CorrectionService
from app.ia.simulated import SimulatedProvider
from app.rutas.contexto_ia import proveedor_de_ia
from tests.conftest import con_token

LLAVE_AWS = "AKIA" + "SENTINELSFALSA16"
TOKEN_GITHUB = "ghp_" + "SentinelsPruebaFalsa" + "DetectorRf150000"
CONTRASENA = "valor-de-prueba-" + "77"
AL_AZAR = "q7Zp2Lx9Rk4Tw8Vb" + "3Nm6Yc1Hd5Gf0Js"

# (criterio de A02, línea de código que lo trae, valor que no debe llegar completo)
CRITERIOS = [
    ("llave-aws", f'aws = "{LLAVE_AWS}"', LLAVE_AWS),
    ("token-github", f"github = '{TOKEN_GITHUB}'", TOKEN_GITHUB),
    ("password-literal", f'contrasena_bd = "{CONTRASENA}"', CONTRASENA),
    ("cadena-al-azar", f'CLAVE_API = "{AL_AZAR}"', AL_AZAR),
]
IDS = [c[0] for c in CRITERIOS]

FRONTERA = (
    'password = os.environ["DB_PASSWORD"]\n'
    'mensaje = "Este texto es largo pero no es ningún secreto del sistema"\n'
    'descripcion_api = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"\n'
)


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    monkeypatch.setattr("app.ia.gemini.urlopen", red_prohibida)


# --- El detector ---------------------------------------------------------------------------------


@pytest.mark.parametrize(("criterio", "linea", "valor"), CRITERIOS, ids=IDS)
def test_el_detector_marca_solo_el_valor(criterio, linea, valor):
    enmascarado, cuantos = enmascarar(linea, detector_rf15)
    assert cuantos == 1
    assert valor not in enmascarado
    assert enmascarado == linea.replace(valor, MARCA_SECRETO)


def test_el_provisional_no_cubria_los_dos_ultimos_criterios():
    for _, linea, valor in CRITERIOS[2:]:
        assert enmascarar(linea, detector_provisional) == (linea, 0)


def test_la_frontera_no_se_enmascara():
    assert enmascarar(FRONTERA, detector_por_omision) == (FRONTERA, 0)


def test_el_archivo_rf15_del_corpus_pierde_sus_tres_secretos_y_conserva_la_frontera():
    ruta = Path(__file__).parent / "corpus" / "seguridad" / "rf15_secretos.py"
    texto = ruta.read_text(encoding="utf-8")
    enmascarado, cuantos = enmascarar(texto, detector_rf15)
    assert cuantos == 3
    lineas = enmascarado.splitlines()
    assert lineas[5] == f"DB_PASSWORD = \"{MARCA_SECRETO}\""
    assert lineas[6] == f"API_TOKEN = \"{MARCA_SECRETO}\""
    assert lineas[7] == f"API_KEY = \"{MARCA_SECRETO}\""
    assert lineas[11] == 'password = os.environ["DB_PASSWORD"]'


@pytest.mark.parametrize("texto", [
    "La contraseña de la base es contrasena_bd = 'sin cerrar",
    'def f(:\n    token = """' + AL_AZAR,
    "Texto libre con «comillas» y un apóstrofo de l'agua.",
    "",
])
def test_texto_que_no_es_python_no_rompe_al_detector(texto):
    enmascarar(texto, detector_por_omision)


@pytest.mark.parametrize("linea", [
    f'password: str = "{CONTRASENA}"',
    f'self.db_password = "{CONTRASENA}"',
    f'conectar(password="{CONTRASENA}")',
    f'mi_password = """{CONTRASENA}"""',
    f"pwd=r'{CONTRASENA}'",
])
def test_formas_de_asignar_una_contrasena(linea):
    assert CONTRASENA not in enmascarar(linea, detector_rf15)[0]


@pytest.mark.parametrize("linea", [
    f'if password == "{CONTRASENA}": pass',
    f'password = f"{CONTRASENA}"',
    'password = ""',
])
def test_lo_que_el_motor_tampoco_marca(linea):
    assert enmascarar(linea, detector_rf15) == (linea, 0)


def test_el_umbral_de_entropia_sale_de_la_variable_del_motor(monkeypatch):
    linea = CRITERIOS[3][1]
    monkeypatch.setenv("UMBRAL_ENTROPIA", "9.0")
    assert enmascarar(linea, detector_rf15) == (linea, 0)
    monkeypatch.setenv("UMBRAL_ENTROPIA", "4.0")
    assert enmascarar(linea, detector_rf15)[1] == 1


def test_una_linea_larga_de_contexto_no_tarda():
    import time

    texto = "a:" + " " * 200_000 + "\n" + "b: c: " * 30_000
    inicio = time.perf_counter()
    enmascarar(texto, detector_por_omision)
    assert time.perf_counter() - inicio < 2.0


# --- Explicación y corrección: lo que llega al proveedor ----------------------------------------


def fragmento_con(linea):
    return f"import os\n{linea}\nconectar()\n"


@pytest.mark.parametrize(("criterio", "linea", "valor"), CRITERIOS, ids=IDS)
def test_explicacion_no_manda_el_secreto(criterio, linea, valor):
    proveedor = SimulatedProvider()
    request = ExplanationRequest(
        finding_id="F-001", file_path="app/conexion.py", line=2, rule="RF-15", severity="alta",
        code_fragment=fragmento_con(linea),
        context_items=(ContextItem(identifier="E1", phrase=f"El equipo usa {linea}."),),
    )
    asyncio.run(ExplanationService(proveedor, max_tokens_per_analysis=1024).explain(request))
    (enviado,) = proveedor.recibidos
    assert valor not in enviado.code_fragment
    assert valor not in enviado.context_items[0].phrase
    assert MARCA_SECRETO in enviado.code_fragment


@pytest.mark.parametrize(("criterio", "linea", "valor"), CRITERIOS, ids=IDS)
def test_correccion_no_manda_el_secreto(criterio, linea, valor):
    proveedor = SimulatedProvider(correction_response={"diff": ""})
    request = CorrectionRequest(
        finding_id="F-001", file_path="app/conexion.py", line=2, rule="RF-15", severity="alta",
        function_code=fragmento_con(linea), file_content=fragmento_con(linea),
    )
    asyncio.run(CorrectionService(proveedor).propose_correction(request, [], {}))
    (enviado,) = proveedor.recibidos_correccion
    # to_prompt_data es lo único que el proveedor real pone en el prompt (gemini.py).
    assert valor not in repr(enviado.to_prompt_data())
    assert MARCA_SECRETO in enviado.function_code


def test_la_frontera_llega_igual_al_proveedor():
    proveedor = SimulatedProvider()
    request = ExplanationRequest(
        finding_id="F-001", file_path="app/conexion.py", line=1, rule="RF-15", severity="alta",
        code_fragment=FRONTERA,
    )
    asyncio.run(ExplanationService(proveedor, max_tokens_per_analysis=1024).explain(request))
    assert proveedor.recibidos[0].code_fragment == FRONTERA


# --- Contexto (PA-019.3): la ruta enmascara antes del proveedor ----------------------------------

PROYECTO = "11111111-1111-4111-8111-111111111111"
ANA = con_token("token-ana")


@pytest.fixture
def contexto_de(cliente, falso, monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.delenv("LLM_CUOTA_DIARIA_POR_USUARIO", raising=False)
    falso.agregar_proyecto("ana-id", PROYECTO)
    proveedor = SimulatedProvider()
    cliente.app.dependency_overrides[proveedor_de_ia] = lambda: proveedor

    def preparar(texto):
        falso.contexto_guardado = lambda token, pid: texto if pid == PROYECTO else None
        r = cliente.post(f"/proyectos/{PROYECTO}/aceptacion-ia", headers=ANA)
        assert r.status_code == 201
        return proveedor

    return preparar


@pytest.mark.parametrize(("criterio", "linea", "valor"), CRITERIOS, ids=IDS)
def test_contexto_no_manda_el_secreto(cliente, contexto_de, criterio, linea, valor):
    texto = f"Cada socio tiene tres préstamos.\nLa base se abre con {linea} y nada más.\n"
    proveedor = contexto_de(texto)
    r = cliente.post(f"/proyectos/{PROYECTO}/contexto/procesar", headers=ANA)
    assert r.status_code == 200
    (enviado,) = proveedor.recibidos_contexto
    assert valor not in enviado
    assert MARCA_SECRETO in enviado
    assert valor not in r.text
    # La frase con la marca sobrevive a la depuración: se compara con lo que el modelo leyó.
    frases = [e["frase_origen"] for e in r.json()["elementos"]]
    assert frases == ["Cada socio tiene tres préstamos.",
                      f"La base se abre con {linea.replace(valor, MARCA_SECRETO)} y nada más."]


def test_contexto_sin_secretos_llega_igual(cliente, contexto_de):
    texto = "Cada socio tiene tres préstamos.\n"
    proveedor = contexto_de(texto)
    assert cliente.post(f"/proyectos/{PROYECTO}/contexto/procesar", headers=ANA).status_code == 200
    assert proveedor.recibidos_contexto == [texto]


def test_contexto_con_el_detector_roto_no_consulta_ni_gasta_cuota(
    cliente, falso, contexto_de, monkeypatch
):
    proveedor = contexto_de("Cada socio tiene tres préstamos.\n")

    def roto(texto):
        raise RuntimeError("el detector se cayó")

    monkeypatch.setattr("app.rutas.contexto_ia.detector_por_omision", roto)
    r = cliente.post(f"/proyectos/{PROYECTO}/contexto/procesar", headers=ANA)
    assert r.status_code == 503
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "No se pudo revisar el contexto en busca de secretos; no se envió nada al modelo.",
    }
    assert proveedor.calls == 0
    assert falso.consultas == []
