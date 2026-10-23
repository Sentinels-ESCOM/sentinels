"""Pruebas del formato de propuesta de corrección (SP5-A36.3, RF-33, RN-03). Sin red ni llaves."""

import copy
import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from app.correccion import (
    RUTA_ESQUEMA_CORRECCION,
    CorreccionInvalida,
    validar_correccion,
)

CORRECCION_COMPLETA = {
    "diff": "--- app/ventas.py\n+++ app/ventas.py\n@@ -42,3 +42,3 @@\n-def CalcularTotal(x):\n+def calcular_total(x):\n     return sum(x)",
    "modelo": "gemini-1.5-flash",
    "version": "v1",
    "tokens": {"promptTokenCount": 120, "candidatesTokenCount": 45, "totalTokenCount": 165},
    "estado": "sin validar",
    "veredicto": "cumple los 3 criterios",
}
CAMPOS = list(CORRECCION_COMPLETA)
RAIZ = Path(__file__).resolve().parents[2]
CONTRATO_V4 = RAIZ / "docs" / "insumos" / "sprint-05" / "toribio-api-v0-4.yaml"


def con(**cambios):
    corr = copy.deepcopy(CORRECCION_COMPLETA)
    corr.update(cambios)
    return corr


def sin(campo):
    corr = copy.deepcopy(CORRECCION_COMPLETA)
    del corr[campo]
    return corr


def test_el_esquema_es_un_json_schema_valido():
    Draft202012Validator.check_schema(json.loads(RUTA_ESQUEMA_CORRECCION.read_text(encoding="utf-8")))


def test_una_correccion_completa_pasa():
    """Acepta una corrección completa con diff válido."""
    assert validar_correccion(CORRECCION_COMPLETA) == CORRECCION_COMPLETA


def test_un_diff_vacio_se_rechaza():
    """SP5-A36.3: rechaza un diff vacío (longitud 0)."""
    with pytest.raises(CorreccionInvalida) as error:
        validar_correccion(con(diff=""))
    assert "diff" in str(error.value)


def test_un_diff_completo_pasa():
    """SP5-A36.3: acepta un diff completo."""
    diff_valido = "--- a/login.py\n+++ b/login.py\n@@ -10,1 +10,1 @@\n-eval(input())\n+ast.literal_eval(input())"
    assert validar_correccion(con(diff=diff_valido))


def test_sin_diff_se_rechaza():
    with pytest.raises(CorreccionInvalida) as error:
        validar_correccion(sin("diff"))
    assert "diff" in str(error.value)


@pytest.mark.parametrize("campo", CAMPOS)
def test_cada_campo_es_obligatorio(campo):
    with pytest.raises(CorreccionInvalida):
        validar_correccion(sin(campo))


@pytest.mark.parametrize(
    "estado",
    ["sin validar", "validada", "rechazada", "no se pudo proponer una corrección"],
)
def test_estados_validos_pasan(estado):
    assert validar_correccion(con(estado=estado))


@pytest.mark.parametrize("estado", ["completada", "aprobada", "desconocido", "", None])
def test_estado_desconocido_se_rechaza(estado):
    with pytest.raises(CorreccionInvalida):
        validar_correccion(con(estado=estado))


def test_tokens_como_entero_pasa():
    assert validar_correccion(con(tokens=150))


def test_tokens_como_objeto_pasa():
    assert validar_correccion(con(tokens={"total": 200}))


def test_campo_adicional_se_rechaza():
    with pytest.raises(CorreccionInvalida):
        validar_correccion(con(campo_extra="no_permitido"))


def test_lo_que_no_es_objeto_se_rechaza():
    for valor in (None, [], "diff", 123):
        with pytest.raises(CorreccionInvalida):
            validar_correccion(valor)


def test_el_contrato_openapi_define_correccion_respuesta():
    if not CONTRATO_V4.exists():
        pytest.skip("Contrato v0.4 no encontrado en la ruta esperada")
    contrato = yaml.safe_load(CONTRATO_V4.read_text(encoding="utf-8"))
    en_contrato = contrato["components"]["schemas"]["CorreccionRespuesta"]
    assert "diff" in en_contrato["required"]
    assert "veredicto" in en_contrato["required"]
    assert "estado" in en_contrato["required"]
