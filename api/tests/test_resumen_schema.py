"""Pruebas del esquema de resumen y priorización de diagnóstico (SP6-A20.2, RF-34). Sin red ni llaves."""

import copy
import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from app.esquemas_s6 import (
    RUTA_ESQUEMA_RESUMEN,
    ResumenInvalido,
    validar_resumen,
)

RESUMEN_COMPLETO = {
    "resumen": "El proyecto presenta 2 hallazgos críticos de inyección SQL y 1 hallazgo de secreto expuesto. Se recomienda atender primero la sanitización de parámetros en consultas a la base de datos.",
    "prioridad": [
        {
            "hallazgo_id": "h-001",
            "razon": "Inyección SQL directa con f-string en cursor.execute, vulnerabilidad crítica de seguridad."
        },
        {
            "hallazgo_id": "h-002",
            "razon": "Token de autenticación expuesto en texto plano en la configuración del servicio."
        }
    ],
    "modelo": "gemini-1.5-flash",
    "version": "0.1.0",
    "tokens": {"promptTokenCount": 350, "candidatesTokenCount": 95, "totalTokenCount": 445}
}

CAMPOS_OBLIGATORIOS = ["resumen", "prioridad", "modelo", "version", "tokens"]
RAIZ = Path(__file__).resolve().parents[2]
CONTRATO_V5 = RAIZ / "docs" / "insumos" / "sprint-06" / "toribio-api-v0-5.yaml"
CONTRATO_V6 = RAIZ / "docs" / "insumos" / "sprint-06" / "toribio-api-v0-6.yaml"


def con(**cambios):
    copia = copy.deepcopy(RESUMEN_COMPLETO)
    copia.update(cambios)
    return copia


def sin(campo):
    copia = copy.deepcopy(RESUMEN_COMPLETO)
    del copia[campo]
    return copia


def test_el_esquema_es_un_json_schema_valido():
    """El archivo resumen.schema.json es un JSON Schema Draft 2020-12 válido."""
    contenido = json.loads(RUTA_ESQUEMA_RESUMEN.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(contenido)


def test_un_resumen_completo_pasa():
    """Una respuesta completa y estructurada pasa la validación sin errores."""
    resultado = validar_resumen(RESUMEN_COMPLETO)
    assert resultado == RESUMEN_COMPLETO


@pytest.mark.parametrize("campo", CAMPOS_OBLIGATORIOS)
def test_cada_campo_es_obligatorio(campo):
    """Rechaza la respuesta si falta cualquiera de los campos obligatorios."""
    incompleto = sin(campo)
    with pytest.raises(ResumenInvalido) as exc:
        validar_resumen(incompleto)
    assert campo in str(exc.value)


def test_resumen_vacio_se_rechaza():
    """Un texto de resumen vacío (longitud 0) se rechaza."""
    with pytest.raises(ResumenInvalido):
        validar_resumen(con(resumen=""))


def test_prioridad_vacia_es_valida():
    """Si el proyecto no tiene hallazgos prioritarios, una lista vacía es válida."""
    valido = con(prioridad=[])
    assert validar_resumen(valido)["prioridad"] == []


def test_prioridad_maximo_5_hallazgos():
    """RF-34: El resumen prioriza hasta 5 hallazgos; más de 5 se rechaza."""
    seis_items = [
        {"hallazgo_id": f"h-{i}", "razon": f"Razón de prueba {i}"}
        for i in range(1, 7)
    ]
    with pytest.raises(ResumenInvalido) as exc:
        validar_resumen(con(prioridad=seis_items))
    assert "prioridad" in str(exc.value)


def test_item_prioridad_incompleto_se_rechaza():
    """Cada elemento de prioridad debe tener tanto hallazgo_id como razon."""
    sin_id = [{"razon": "Falta el id del hallazgo"}]
    with pytest.raises(ResumenInvalido):
        validar_resumen(con(prioridad=sin_id))

    sin_razon = [{"hallazgo_id": "h-123"}]
    with pytest.raises(ResumenInvalido):
        validar_resumen(con(prioridad=sin_razon))


def test_tokens_como_entero_pasa():
    """El campo tokens puede ser un número entero de tokens totales."""
    valido = con(tokens=450)
    assert validar_resumen(valido)["tokens"] == 450


def test_campo_adicional_se_rechaza():
    """additionalProperties: false impide que se agreguen campos desconocidos."""
    con_extra = con(campo_inventado="no permitido")
    with pytest.raises(ResumenInvalido):
        validar_resumen(con_extra)


def test_lo_que_no_es_objeto_se_rechaza():
    """Valores primitivos o listas en la raíz se rechazan."""
    for invalido in ["texto", 123, True, None, [RESUMEN_COMPLETO]]:
        with pytest.raises(ResumenInvalido):
            validar_resumen(invalido)


def test_esquema_resumen_vive_solo_en_ia_y_no_en_motor():
    """Acuerdo v0.6 (#241/#242): El esquema de IA vive únicamente en api/app/ia/."""
    dir_motor = RAIZ / "api" / "app" / "motor"
    assert not (dir_motor / "resumen.schema.json").exists(), (
        "No deben existir copias de resumen.schema.json en api/app/motor/"
    )


def test_el_contrato_openapi_define_endpoint_y_esquema_resumen():
    """El contrato toribio-api-v0-5.yaml define POST /proyectos/{id}/analisis/{aid}/resumen con sus errores (SP6-A20.1)."""
    assert CONTRATO_V5.exists(), "El contrato OpenAPI v0.5 no existe"
    contrato = yaml.safe_load(CONTRATO_V5.read_text(encoding="utf-8"))

    ruta = "/proyectos/{id}/analisis/{aid}/resumen"
    assert ruta in contrato["paths"]
    op = contrato["paths"][ruta]["post"]

    # Respuestas y errores exigidos por A20.1
    for codigo in ["200", "401", "403", "404", "422", "429", "503"]:
        assert codigo in op["responses"], f"Falta código {codigo} en {ruta}"

    schema_ref = op["responses"]["200"]["content"]["application/json"]["schema"]["$ref"]
    nombre_esquema = schema_ref.split("/")[-1]
    esquema_contrato = contrato["components"]["schemas"][nombre_esquema]

    for campo in CAMPOS_OBLIGATORIOS:
        assert campo in esquema_contrato["required"], f"Falta {campo} en required de {nombre_esquema}"


def test_el_contrato_openapi_v06_define_endpoint_y_esquema_resumen():
    """El contrato toribio-api-v0-6.yaml define POST /proyectos/{id}/analisis/{aid}/resumen con sus errores."""
    assert CONTRATO_V6.exists(), "El contrato OpenAPI v0.6 no existe"
    contrato = yaml.safe_load(CONTRATO_V6.read_text(encoding="utf-8"))

    ruta = "/proyectos/{id}/analisis/{aid}/resumen"
    assert ruta in contrato["paths"]
    op = contrato["paths"][ruta]["post"]

    for codigo in ["200", "401", "403", "404", "422", "429", "503"]:
        assert codigo in op["responses"], f"Falta código {codigo} en {ruta}"

    schema_ref = op["responses"]["200"]["content"]["application/json"]["schema"]["$ref"]
    nombre_esquema = schema_ref.split("/")[-1]
    esquema_contrato = contrato["components"]["schemas"][nombre_esquema]

    for campo in CAMPOS_OBLIGATORIOS:
        assert campo in esquema_contrato["required"], f"Falta {campo} en required de {nombre_esquema}"
