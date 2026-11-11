"""Pruebas sin red de `medir_recomendaciones.py` (S033-P6, SP8-A06.1).

Los proveedores son el simulado o falsos: ninguna prueba llama al modelo real ni a la red. Los
esperados están escritos a mano.

Correr, desde la raíz del repo: api/.venv/Scripts/python.exe -m pytest herramientas/sp08 -q
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "api"))

from app.ia.provider import ProviderUnavailableError  # noqa: E402

_spec = importlib.util.spec_from_file_location("medir_recomendaciones", AQUI / "medir_recomendaciones.py")
medir = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(medir)

# Llaves falsas con la forma de las reales, partidas para que la búsqueda de llaves no las vea.
LLAVE_AQ = "AQ" "." "Ab8RN6FALSAprueba0000sin0000valor0000xyz"
LLAVE_AIZA = "AI" "za" "SyFALSA0000prueba0000sin0000valor00"
LLAVE_ANT = "sk-" "ant-" "api03-FALSA0000prueba"


@pytest.fixture(autouse=True)
def entorno_limpio(monkeypatch, tmp_path):
    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas del script no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    for variable in ("LLM_PROVEEDOR", "LLM_PROVIDER", "LLM_MODELO", "LLM_MODEL", "LLM_API_KEY",
                     "ANTHROPIC_API_KEY", "SANDBOX_ENABLED"):
        monkeypatch.delenv(variable, raising=False)


class Falso:
    """Proveedor falso: cada llamada hace lo que diga el guion (respuesta o excepción)."""

    name = "falso"
    model = "falso-v1"

    def __init__(self, guion):
        self.guion = list(guion)
        self.llamadas = 0

    async def generate_alternatives(self, request, max_output_tokens):
        self.llamadas += 1
        paso = self.guion.pop(0) if self.guion else {"alternativas": []}
        if isinstance(paso, Exception):
            raise paso
        return paso


def _correr_main(monkeypatch, tmp_path, proveedor, *extra):
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    monkeypatch.setenv("LLM_API_KEY", LLAVE_AQ)
    monkeypatch.setattr("app.ia.factory.provider_from_environment", lambda *a, **k: proveedor)
    salida = tmp_path / "corrida.json"
    md = tmp_path / "corrida.md"
    codigo = medir.main(["--salida-json", str(salida), "--salida-md", str(md),
                         "--env", str(tmp_path / "no-existe.env"), *extra])
    return codigo, salida, md


# --- El conjunto se localiza por contenido ------------------------------------------------------


def test_el_conjunto_sp7_a23_tiene_10_funciones_con_su_esperado():
    carpetas = medir.localizar_conjunto()

    assert [c.name[:3] for c in carpetas] == [f"f{n:02d}" for n in range(1, 11)]
    for c in carpetas:
        esperado = json.loads((c / "esperado.json").read_text(encoding="utf-8"))
        assert (esperado["con_correcta"], esperado["con_saboteada"]) == ("conserva", "rompe")


def test_los_ejes_salen_del_leeme_del_conjunto():
    ejes = medir.leer_ejes(medir.CORPUS / "LEEME.md")

    assert ejes == {
        "f01": "seguridad", "f09": "seguridad", "f10": "seguridad",
        "f02": "optimización", "f04": "optimización",
        "f03": "buenas prácticas", "f05": "buenas prácticas", "f06": "buenas prácticas",
        "f07": "buenas prácticas", "f08": "buenas prácticas",
    }


def test_el_hallazgo_es_del_motor_si_lo_detecta_y_del_conjunto_si_no():
    ejes = medir.leer_ejes(medir.CORPUS / "LEEME.md")
    carpetas = {c.name[:3]: c for c in medir.localizar_conjunto()}

    f02 = medir.preparar(carpetas["f02"], ejes)["hallazgo"]
    f01 = medir.preparar(carpetas["f01"], ejes)["hallazgo"]

    assert (f02["origen"], f02["motor_detecta"], f02["regla"]) == ("motor", True, "regla propia concatenacion-en-bucle")
    assert (f01["origen"], f01["motor_detecta"], f01["regla"]) == ("esperado.json del conjunto", False,
                                                                  "SQL construido con f-string")
    assert f01["linea"] == 4  # el primer def de f01/original.py


# --- Falta la llave: código 2 y ninguna llamada -------------------------------------------------


def test_sin_llave_sale_con_codigo_2_y_no_llama(monkeypatch, tmp_path):
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")
    llamadas = []
    monkeypatch.setattr("app.ia.factory.provider_from_environment", lambda *a, **k: llamadas.append(1))

    codigo = medir.main(["--salida-json", str(tmp_path / "x.json"), "--env", str(tmp_path / "no-existe.env")])

    assert codigo == 2
    assert llamadas == []
    assert not (tmp_path / "x.json").exists()


def test_con_el_simulado_sin_ensayo_sale_con_codigo_2(monkeypatch, tmp_path):
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.setenv("LLM_API_KEY", LLAVE_AQ)

    assert medir.main(["--salida-json", str(tmp_path / "x.json"), "--env", str(tmp_path / "no.env")]) == 2


# --- La llave nunca sale -------------------------------------------------------------------------


@pytest.mark.parametrize("llave", [LLAVE_AQ, LLAVE_AIZA, LLAVE_ANT])
def test_control_positivo_el_detector_si_encuentra_cada_formato_sembrado(llave):
    assert medir.contiene_llave(f"el proveedor dijo: clave {llave} inválida") is True
    assert medir.contiene_llave(medir.limpiar(f"clave {llave}")) is False


def test_control_positivo_el_detector_encuentra_la_llave_del_entorno_aunque_no_tenga_forma(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "llave-sin-forma-conocida-1234")
    assert medir.contiene_llave("x llave-sin-forma-conocida-1234 y") is True


def test_la_llave_sembrada_no_aparece_en_ningun_archivo_de_salida(monkeypatch, tmp_path, capsys):
    # El proveedor «devuelve» la llave en sus errores, como haría un mensaje de error real.
    falso = Falso([RuntimeError(f"401 con la llave {LLAVE_AQ}") for _ in range(10)])

    codigo, salida, md = _correr_main(monkeypatch, tmp_path, falso, "--tope", "10")

    assert codigo == 1
    textos = [salida.read_text(encoding="utf-8"), md.read_text(encoding="utf-8"), capsys.readouterr().out]
    for texto in textos:
        assert medir.contiene_llave(texto) is False
        assert LLAVE_AQ not in texto
    # Y el texto sí estaba ahí, ya limpio: el error se registró.
    assert "[llave]" in textos[0]


def test_una_llave_dentro_de_un_diff_valido_tampoco_sale(monkeypatch, tmp_path, capsys):
    """El diff del modelo se guarda; si trajera la llave (en una línea agregada), la limpia el
    serializador. Este camino no pasa por los mensajes de error, que ya se limpian en origen."""
    original = (medir.CORPUS / "f08_comparacion_boolean" / "original.py").read_text(encoding="utf-8")
    ultima = len(original.splitlines())
    diff = (
        f"--- a/original.py\n+++ b/original.py\n@@ -{ultima},1 +{ultima},2 @@\n"
        f" {original.splitlines()[-1]}\n+TOKEN = \"{LLAVE_AQ}\"\n"
    )
    propuesta = {"diff": diff, "explicacion": {"que_cambia": "x", "por_que_resuelve": "y", "que_conserva": "z"}}

    _, salida, md = _correr_main(monkeypatch, tmp_path, Falso([{"alternativas": [propuesta]}]), "--funciones", "f08")
    json_texto = salida.read_text(encoding="utf-8")

    assert '"diff"' in json_texto and "TOKEN = " in json_texto  # el diff sí se guardó…
    for texto in (json_texto, md.read_text(encoding="utf-8"), capsys.readouterr().out):
        assert medir.contiene_llave(texto) is False  # …pero sin la llave


# --- Tope y 503 ----------------------------------------------------------------------------------


def test_el_tope_corta_en_n_llamadas(monkeypatch, tmp_path):
    falso = Falso([])

    codigo, salida, _ = _correr_main(monkeypatch, tmp_path, falso, "--tope", "3")
    corrida = json.loads(salida.read_text(encoding="utf-8"))

    assert falso.llamadas == 3
    assert corrida["llamadas"] == 3
    assert corrida["funciones"][3]["error"].startswith("TopeDeLlamadas")
    assert all(f["error"].startswith("no se corrió") for f in corrida["funciones"][4:])
    assert codigo == 1


def test_un_503_detiene_la_corrida_sin_reintentar(monkeypatch, tmp_path):
    falso = Falso([{"alternativas": []}, ProviderUnavailableError("Gemini respondió 503", http_status=503)])

    codigo, salida, _ = _correr_main(monkeypatch, tmp_path, falso, "--tope", "15")
    corrida = json.loads(salida.read_text(encoding="utf-8"))

    assert falso.llamadas == 2  # la que falló no se repite
    assert corrida["funciones"][1]["error"].startswith("ProviderUnavailableError")
    assert all(f["error"].startswith("no se corrió") for f in corrida["funciones"][2:])
    assert codigo == 1


# --- «No se pudo validar» nunca es «conserva» ----------------------------------------------------


def _funcion(eje, estados, recomendada=medir.NINGUNA):
    return {
        "id": "fx", "eje": eje,
        "alternativas": [
            {"id": f"alt-{i}", "revisiones": {"cumple": True}, "validacion": {"estado": e, "motivo": None},
             "recomendada": False}
            for i, e in enumerate(estados, 1)
        ],
        "recomendada": recomendada,
    }


def test_no_se_pudo_validar_nunca_se_cuenta_como_conserva():
    resumen = medir.resumen_por_eje([
        _funcion("seguridad", ["no se pudo validar", "no se pudo validar"]),
        _funcion("optimización", ["conserva", "rompe", "no se pudo validar"], recomendada="alt-1"),
    ])

    assert resumen["seguridad"] == {"funciones": 1, "con_respuesta": 1, "alternativas": 2, "cumplen_3_revisiones": 2,
                                    "conservan": 0, "rompen": 0, "no_validadas": 2, "con_recomendada": 0}
    assert resumen["total"]["conservan"] == 1
    assert resumen["total"]["no_validadas"] == 3
    assert resumen["total"]["con_recomendada"] == 1


def test_con_el_entorno_apagado_ninguna_conserva_ni_es_recomendada(monkeypatch, tmp_path):
    """De punta a punta con el servicio y el validador reales: el diff aplica, pero sin entorno
    aislado la validación sale «no se pudo validar» y ADR-0011 no recomienda ninguna."""
    original =(medir.CORPUS / "f08_comparacion_boolean" / "original.py").read_text(encoding="utf-8")
    numero = next(n for n, linea in enumerate(original.splitlines(), 1) if "== True" in linea)
    vieja = original.splitlines()[numero - 1]
    diff = (
        f"--- a/original.py\n+++ b/original.py\n@@ -{numero},1 +{numero},1 @@\n"
        f"-{vieja}\n+{vieja.replace(' == True', '')}\n"
    )
    propuesta = {"diff": diff, "explicacion": {"que_cambia": "quita == True", "por_que_resuelve": "redundante",
                                               "que_conserva": "el resultado"}}
    falso = Falso([{"alternativas": [propuesta]}])

    _, salida, _ = _correr_main(monkeypatch, tmp_path, falso, "--funciones", "f08")
    f08 = json.loads(salida.read_text(encoding="utf-8"))["funciones"][0]

    assert len(f08["alternativas"]) == 1
    assert f08["alternativas"][0]["validacion"]["estado"] == "no se pudo validar"
    assert f08["alternativas"][0]["validacion"]["motivo"] == "entorno aislado apagado"
    assert f08["recomendada"] == "ninguna recomendable"


# --- --ensayo marca la salida --------------------------------------------------------------------


def test_ensayo_marca_el_json_y_el_md(monkeypatch, tmp_path):
    salida, md = tmp_path / "e.json", tmp_path / "e.md"

    medir.main(["--ensayo", "--salida-json", str(salida), "--salida-md", str(md), "--funciones", "f01", "f02"])
    corrida = json.loads(salida.read_text(encoding="utf-8"))

    assert corrida["ensayo"] is True
    assert corrida["marca"] == "ENSAYO CON EL SIMULADO — no es medición"
    assert corrida["proveedor"] == "simulado"
    assert md.read_text(encoding="utf-8").startswith("# ENSAYO CON EL SIMULADO — no es medición")


def test_sin_ensayo_no_lleva_la_marca(monkeypatch, tmp_path):
    _, salida, md = _correr_main(monkeypatch, tmp_path, Falso([]), "--funciones", "f01")
    corrida = json.loads(salida.read_text(encoding="utf-8"))

    assert corrida["ensayo"] is False and corrida["marca"] is None
    assert "ENSAYO" not in md.read_text(encoding="utf-8")
