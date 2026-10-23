"""Formato único de hallazgo (SP4-A03.3, RNF-03, ADR-0004). Sin red ni llaves."""

import copy
import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from app.hallazgos import RUTA_ESQUEMA, HallazgoInvalido, validar_hallazgo

HALLAZGO = {
    "id": "h-12",
    "archivo": "app/ventas.py",
    "linea": 42,
    "regla": "ruff N802",
    "rf": "RF-07",
    "eje": "buenas prácticas",
    "severidad": "baja",
    "mensaje": "La función CalcularTotal no está en snake_case",
    "instrumento": {"nombre": "ruff", "version": "0.16.9"},
    "estado": "detectado por regla",
    "version_motor": "0.1.0",
}
CAMPOS = list(HALLAZGO)
RAIZ = Path(__file__).resolve().parents[2]
CONTRATO_V3 = RAIZ / "docs" / "insumos" / "sprint-04" / "toribio-api-v0-3.yaml"
CONTRATO_V4 = RAIZ / "docs" / "insumos" / "sprint-05" / "toribio-api-v0-4.yaml"


def con(**cambios):
    hallazgo = copy.deepcopy(HALLAZGO)
    hallazgo.update(cambios)
    return hallazgo


def sin(campo):
    hallazgo = copy.deepcopy(HALLAZGO)
    del hallazgo[campo]
    return hallazgo


def test_el_esquema_es_un_json_schema_valido():
    Draft202012Validator.check_schema(json.loads(RUTA_ESQUEMA.read_text(encoding="utf-8")))


def test_un_hallazgo_completo_pasa():
    assert validar_hallazgo(HALLAZGO) == HALLAZGO


def test_un_hallazgo_sin_linea_se_rechaza():
    with pytest.raises(HallazgoInvalido) as error:
        validar_hallazgo(sin("linea"))
    assert "linea" in str(error.value)


def test_un_hallazgo_sin_instrumento_se_rechaza():
    with pytest.raises(HallazgoInvalido) as error:
        validar_hallazgo(sin("instrumento"))
    assert "instrumento" in str(error.value)


@pytest.mark.parametrize("campo", CAMPOS)
def test_cada_campo_es_obligatorio(campo):
    with pytest.raises(HallazgoInvalido):
        validar_hallazgo(sin(campo))


@pytest.mark.parametrize("severidad", ["crítica", "alta", "media", "baja"])
def test_las_cuatro_severidades_de_rn_02_pasan(severidad):
    assert validar_hallazgo(con(severidad=severidad))


@pytest.mark.parametrize("severidad", ["urgente", "critica", "Alta", "", None, 3])
def test_otra_severidad_se_rechaza(severidad):
    with pytest.raises(HallazgoInvalido):
        validar_hallazgo(con(severidad=severidad))


@pytest.mark.parametrize("linea", [0, -3, "42", 4.5, None])
def test_la_linea_debe_ser_un_entero_desde_1(linea):
    with pytest.raises(HallazgoInvalido):
        validar_hallazgo(con(linea=linea))


@pytest.mark.parametrize("rf", ["RF7", "rf-07", "RF-007", "RNF-03", ""])
def test_el_rf_debe_tener_la_forma_rf_nn(rf):
    with pytest.raises(HallazgoInvalido):
        validar_hallazgo(con(rf=rf))


@pytest.mark.parametrize(
    "instrumento",
    [
        {"nombre": "ruff"},
        {"version": "0.16.9"},
        {"nombre": "bandit", "version": "1.0.0"},
        {"nombre": "ruff", "version": "latest"},
        {"nombre": "ruff", "version": "0.16.9", "extra": 1},
        "ruff",
    ],
)
def test_el_instrumento_debe_traer_nombre_y_version_validos(instrumento):
    with pytest.raises(HallazgoInvalido):
        validar_hallazgo(con(instrumento=instrumento))


def test_un_campo_que_no_esta_en_el_esquema_se_rechaza():
    with pytest.raises(HallazgoInvalido):
        validar_hallazgo(con(confianza=0.9))


def test_un_estado_desconocido_se_rechaza():
    with pytest.raises(HallazgoInvalido):
        validar_hallazgo(con(estado="validado"))


def test_lo_que_no_es_un_objeto_se_rechaza():
    for valor in (None, [], "h-12", 7):
        with pytest.raises(HallazgoInvalido):
            validar_hallazgo(valor)


def test_el_rechazo_dice_todos_los_campos_que_fallan():
    with pytest.raises(HallazgoInvalido) as error:
        validar_hallazgo(sin("linea") | {"severidad": "urgente"})
    texto = str(error.value)
    assert "linea" in texto and "severidad" in texto


def test_el_esquema_exige_lo_que_pide_rnf_03():
    esquema = json.loads(RUTA_ESQUEMA.read_text(encoding="utf-8"))
    for campo in ("archivo", "linea", "regla", "instrumento", "version_motor", "eje"):
        assert campo in esquema["required"]


@pytest.mark.parametrize("eje", ["buenas prácticas", "buenas_prácticas", "seguridad"])
def test_los_valores_de_eje_validos_pasan(eje):
    assert validar_hallazgo(con(eje=eje))


@pytest.mark.parametrize("eje", ["calidad", "rendimiento", "", None, 123, "otro"])
def test_otro_eje_se_rechaza(eje):
    with pytest.raises(HallazgoInvalido):
        validar_hallazgo(con(eje=eje))


@pytest.mark.parametrize("rf", ["RF-07", "RF-08", "RF-09", "RF-10", "RF-11", "RF-12", "RF-13", "RF-14", "RF-15", "RF-16"])
def test_los_rf_de_buenas_practicas_y_seguridad_pasan(rf):
    assert validar_hallazgo(con(rf=rf))


def test_instrumento_sentinels_pasa():
    assert validar_hallazgo(con(instrumento={"nombre": "sentinels", "version": "0.2.0"}))


def test_el_contrato_openapi_usa_el_mismo_hallazgo():
    esquema = json.loads(RUTA_ESQUEMA.read_text(encoding="utf-8"))
    archivo_contrato = CONTRATO_V4 if CONTRATO_V4.exists() else CONTRATO_V3
    contrato = yaml.safe_load(archivo_contrato.read_text(encoding="utf-8"))
    en_contrato = contrato["components"]["schemas"]["Hallazgo"]
    assert en_contrato["required"] == esquema["required"]
    assert en_contrato["properties"] == esquema["properties"]

