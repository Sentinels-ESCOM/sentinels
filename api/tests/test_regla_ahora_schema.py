"""Pruebas del esquema de evaluación ad-hoc de reglas de negocio («Probar una regla ahora») (SP6-A20.2, SP6-A25). Sin red ni llaves."""

import copy
import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from app.esquemas_s6 import (
    RUTA_ESQUEMA_REGLA_AHORA,
    ReglaAhoraInvalida,
    validar_regla_ahora,
)

REGLA_AHORA_COMPLETA = {
    "coincidencias": [
        {
            "archivo": "src/auth/jwt.py",
            "linea": 45,
            "razon": "Se utiliza una clave fija en lugar de leer el secreto desde la variable de entorno segura."
        },
        {
            "archivo": "src/pagos/stripe.py",
            "linea": 82,
            "razon": "No se verifica la firma del webhook antes de procesar el cargo financiero."
        }
    ],
    "modelo": "gemini-1.5-flash",
    "version": "0.1.0",
    "tokens": {"promptTokenCount": 210, "candidatesTokenCount": 65, "totalTokenCount": 275}
}

CAMPOS_OBLIGATORIOS = ["coincidencias", "modelo", "version", "tokens"]
RAIZ = Path(__file__).resolve().parents[2]
CONTRATO_V5 = RAIZ / "docs" / "insumos" / "sprint-06" / "toribio-api-v0-5.yaml"
CONTRATO_V6 = RAIZ / "docs" / "insumos" / "sprint-06" / "toribio-api-v0-6.yaml"


def con(**cambios):
    copia = copy.deepcopy(REGLA_AHORA_COMPLETA)
    copia.update(cambios)
    return copia


def sin(campo):
    copia = copy.deepcopy(REGLA_AHORA_COMPLETA)
    del copia[campo]
    return copia


def test_el_esquema_es_un_json_schema_valido():
    """El archivo regla-ahora.schema.json es un JSON Schema Draft 2020-12 válido."""
    contenido = json.loads(RUTA_ESQUEMA_REGLA_AHORA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(contenido)


def test_una_respuesta_completa_pasa():
    """Una respuesta completa con coincidencias válidas pasa la validación sin errores."""
    resultado = validar_regla_ahora(REGLA_AHORA_COMPLETA)
    assert resultado == REGLA_AHORA_COMPLETA


@pytest.mark.parametrize("campo", CAMPOS_OBLIGATORIOS)
def test_cada_campo_es_obligatorio(campo):
    """Rechaza la respuesta si falta cualquiera de los campos obligatorios."""
    incompleto = sin(campo)
    with pytest.raises(ReglaAhoraInvalida) as exc:
        validar_regla_ahora(incompleto)
    assert campo in str(exc.value)


def test_cero_coincidencias_es_valido():
    """Si la regla no encontró coincidencias en el código, una lista vacía es perfectamente válida."""
    valido = con(coincidencias=[])
    assert validar_regla_ahora(valido)["coincidencias"] == []


def test_coincidencia_sin_archivo_se_rechaza():
    """Cada coincidencia debe indicar el archivo correspondiente."""
    invalido = [{"linea": 10, "razon": "Razón válida"}]
    with pytest.raises(ReglaAhoraInvalida):
        validar_regla_ahora(con(coincidencias=invalido))


def test_linea_menor_a_1_se_rechaza():
    """El número de línea debe ser un entero positivo (mínimo 1)."""
    for linea_invalida in [0, -1, -50]:
        invalido = [{"archivo": "app.py", "linea": linea_invalida, "razon": "Razón válida"}]
        with pytest.raises(ReglaAhoraInvalida):
            validar_regla_ahora(con(coincidencias=invalido))


def test_linea_decimal_o_texto_se_rechaza():
    """La línea no puede ser flotante ni cadena de texto."""
    for linea_invalida in [10.5, "10", None]:
        invalido = [{"archivo": "app.py", "linea": linea_invalida, "razon": "Razón válida"}]
        with pytest.raises(ReglaAhoraInvalida):
            validar_regla_ahora(con(coincidencias=invalido))


def test_coincidencia_sin_razon_se_rechaza():
    """Cada coincidencia debe justificar la razón del hallazgo."""
    invalido = [{"archivo": "app.py", "linea": 15}]
    with pytest.raises(ReglaAhoraInvalida):
        validar_regla_ahora(con(coincidencias=invalido))


def test_tokens_como_entero_pasa():
    """El campo tokens puede ser un número entero de tokens totales."""
    valido = con(tokens=180)
    assert validar_regla_ahora(valido)["tokens"] == 180


def test_campo_adicional_se_rechaza():
    """additionalProperties: false impide que se agreguen campos desconocidos."""
    con_extra = con(campo_desconocido="no permitido")
    with pytest.raises(ReglaAhoraInvalida):
        validar_regla_ahora(con_extra)


def test_lo_que_no_es_objeto_se_rechaza():
    """Valores primitivos o listas en la raíz se rechazan."""
    for invalido in ["texto", 456, False, None, [REGLA_AHORA_COMPLETA]]:
        with pytest.raises(ReglaAhoraInvalida):
            validar_regla_ahora(invalido)


def test_esquema_regla_ahora_vive_solo_en_ia_y_no_en_motor():
    """Acuerdo v0.6 (#241/#242): El esquema de IA vive únicamente en api/app/ia/."""
    dir_motor = RAIZ / "api" / "app" / "motor"
    assert not (dir_motor / "regla-ahora.schema.json").exists(), (
        "No deben existir copias de regla-ahora.schema.json en api/app/motor/"
    )


def test_campos_archivos_revisados_y_omitidos_son_validos():
    """Contrato v0.6: Permite incluir el conteo de archivos revisados y omitidos."""
    con_conteos = con(archivos_revisados=5, archivos_omitidos=1)
    assert validar_regla_ahora(con_conteos) == con_conteos


def test_el_contrato_openapi_define_endpoint_y_esquema_regla_ahora():
    """El contrato toribio-api-v0-5.yaml define POST /proyectos/{id}/reglas/probar con sus errores (SP6-A20.1)."""
    assert CONTRATO_V5.exists(), "El contrato OpenAPI v0.5 no existe"
    contrato = yaml.safe_load(CONTRATO_V5.read_text(encoding="utf-8"))

    ruta = "/proyectos/{id}/reglas/probar"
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


def test_el_contrato_openapi_v06_define_endpoint_y_esquema_regla_ahora():
    """El contrato toribio-api-v0-6.yaml cubre los 4 casos de 422 y los campos de archivos revisados."""
    assert CONTRATO_V6.exists(), "El contrato OpenAPI v0.6 no existe"
    contrato = yaml.safe_load(CONTRATO_V6.read_text(encoding="utf-8"))

    ruta = "/proyectos/{id}/reglas/probar"
    assert ruta in contrato["paths"]
    op = contrato["paths"][ruta]["post"]

    for codigo in ["200", "401", "403", "404", "422", "429", "503"]:
        assert codigo in op["responses"], f"Falta código {codigo} en {ruta}"

    # Verificación de los 4 casos en el error 422 (Punto 2 de Luis)
    ejemplos_422 = op["responses"]["422"]["content"]["application/json"]["examples"]
    assert "reglaVacia" in ejemplos_422
    assert "reglaLarga" in ejemplos_422
    assert "sinAnalizables" in ejemplos_422
    assert "demasiadoGrandes" in ejemplos_422

    assert "no tiene archivos analizables" in ejemplos_422["sinAnalizables"]["value"]["detail"]
    assert "demasiado grandes" in ejemplos_422["demasiadoGrandes"]["value"]["detail"]

    # Verificación de los campos en el esquema (Punto 3 de Luis)
    schema_ref = op["responses"]["200"]["content"]["application/json"]["schema"]["$ref"]
    nombre_esquema = schema_ref.split("/")[-1]
    esquema_contrato = contrato["components"]["schemas"][nombre_esquema]

    assert "archivos_revisados" in esquema_contrato["properties"]
    assert "archivos_omitidos" in esquema_contrato["properties"]
