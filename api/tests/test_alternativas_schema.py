"""Pruebas del esquema de alternativas de corrección con explicaciones y validación (SP7-A14.2, RF-35).

Valida que el esquema JSON y el validador acepten respuestas completas y rechacen
estructuras incompletas o inconsistentes con las reglas de negocio (sin red ni llaves).
"""

import copy
import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from app.esquemas_s7 import (
    RUTA_ESQUEMA_ALTERNATIVAS,
    AlternativasInvalida,
    validar_alternativas,
)

ALTERNATIVAS_COMPLETA = {
    "alternativas": [
        {
            "id": "alt-1",
            "diff": "--- app/db.py\n+++ app/db.py\n@@ -15,1 +15,1 @@\n-cursor.execute(f'SELECT * FROM usuarios WHERE id = {uid}')\n+cursor.execute('SELECT * FROM usuarios WHERE id = ?', (uid,))",
            "explicacion": {
                "que_cambia": "El identificador deja de concatenarse como texto y se envía como parámetro de sustitución.",
                "por_que_resuelve": "El motor de base de datos compila la consulta y trata el argumento estrictamente como dato, impidiendo la inyección.",
                "que_conserva": "La misma consulta SQL, el mismo filtrado por identificador y el tipo de retorno."
            },
            "veredicto": {
                "cumple": True,
                "resumen": "cumple 3 de 3",
                "revisiones": [
                    "se lee y es sintaxis válida",
                    "la regla SEC-SQL-FSTRING ya no salta",
                    "no aparecen hallazgos nuevos"
                ],
                "criterios": [
                    {"nombre": "se_lee", "cumple": True, "detalle": "Sintaxis Python válida"},
                    {"nombre": "regla_resuelta", "cumple": True, "detalle": "La regla ya no salta"},
                    {"nombre": "sin_hallazgos_nuevos", "cumple": True, "detalle": "0 hallazgos introducidos"}
                ]
            },
            "validacion": {
                "estado": "conserva",
                "pasan_original": 3,
                "pasan_corregido": 3,
                "total": 3,
                "rotas": [],
                "motivo": None
            },
            "lineas_cambiadas": 1,
            "recomendada": True
        },
        {
            "id": "alt-2",
            "diff": "--- app/db.py\n+++ app/db.py\n@@ -15,1 +15,1 @@\n-cursor.execute(f'SELECT * FROM usuarios WHERE id = {uid}')\n+cursor.execute('SELECT * FROM usuarios WHERE id = :id', {'id': uid})",
            "explicacion": {
                "que_cambia": "Utiliza parámetros nombrados de sqlite3 en lugar de sustitución posicional.",
                "por_que_resuelve": "Parametriza la consulta asegurando que el argumento viaje fuera del texto SQL.",
                "que_conserva": "El comportamiento funcional idéntico y la misma semántica de consulta."
            },
            "veredicto": {
                "cumple": True,
                "resumen": "cumple 3 de 3",
                "revisiones": ["se lee", "resuelve regla", "sin nuevos hallazgos"]
            },
            "validacion": {
                "estado": "conserva",
                "pasan_original": 3,
                "pasan_corregido": 3,
                "total": 3,
                "rotas": [],
                "motivo": None
            },
            "lineas_cambiadas": 2,
            "recomendada": False
        },
        {
            "id": "alt-3",
            "diff": "--- app/db.py\n+++ app/db.py\n@@ -15,1 +15,1 @@\n-cursor.execute(f'SELECT * FROM usuarios WHERE id = {uid}')\n+cursor.execute(f'SELECT * FROM usuarios WHERE id = {int(uid)}')",
            "explicacion": {
                "que_cambia": "Fuerza la conversión a entero antes de concatenar.",
                "por_que_resuelve": "Impide inyecciones SQL basadas en cadenas pero puede romper si el identificador es alfanumérico.",
                "que_conserva": "La estructura original de formateo de cadenas."
            },
            "veredicto": {
                "cumple": True,
                "resumen": "cumple 3 de 3",
                "revisiones": ["se lee", "resuelve regla", "sin nuevos hallazgos"]
            },
            "validacion": {
                "estado": "rompe",
                "pasan_original": 3,
                "pasan_corregido": 1,
                "total": 3,
                "rotas": ["test_buscar_uuid", "test_buscar_str"],
                "motivo": None
            },
            "lineas_cambiadas": 1,
            "recomendada": False
        }
    ],
    "razon_una_sola": None,
    "pruebas": {
        "origen": "proyecto",
        "archivo": "tests/test_db.py"
    },
    "modelo": "gemini-1.5-flash",
    "version": "0.2.0",
    "tokens": {"promptTokenCount": 420, "candidatesTokenCount": 210, "totalTokenCount": 630}
}

CAMPOS_OBLIGATORIOS_RAIZ = [
    "alternativas",
    "razon_una_sola",
    "pruebas",
    "modelo",
    "version",
    "tokens",
]

CAMPOS_OBLIGATORIOS_ALTERNATIVA = [
    "id",
    "diff",
    "explicacion",
    "veredicto",
    "validacion",
    "lineas_cambiadas",
    "recomendada",
]

CAMPOS_OBLIGATORIOS_EXPLICACION = [
    "que_cambia",
    "por_que_resuelve",
    "que_conserva",
]

CAMPOS_OBLIGATORIOS_VALIDACION = [
    "estado",
    "pasan_original",
    "pasan_corregido",
    "total",
    "rotas",
    "motivo",
]

RAIZ = Path(__file__).resolve().parents[2]
CONTRATO_V7 = RAIZ / "docs" / "insumos" / "sprint-07" / "toribio-api-v0-7.yaml"


def con(**cambios):
    copia = copy.deepcopy(ALTERNATIVAS_COMPLETA)
    copia.update(cambios)
    return copia


def sin(campo):
    copia = copy.deepcopy(ALTERNATIVAS_COMPLETA)
    del copia[campo]
    return copia


def test_el_esquema_es_un_json_schema_valido():
    """El archivo alternativas.schema.json es un JSON Schema Draft 2020-12 válido."""
    contenido = json.loads(RUTA_ESQUEMA_ALTERNATIVAS.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(contenido)


def test_una_respuesta_completa_pasa():
    """Una respuesta completa con hasta 3 alternativas válidas pasa la validación."""
    resultado = validar_alternativas(ALTERNATIVAS_COMPLETA)
    assert resultado == ALTERNATIVAS_COMPLETA


def test_una_sola_alternativa_con_razon_pasa():
    """Si solo existe una alternativa razonable, razon_una_sola contiene su explicación y pasa."""
    una_alt = con(
        alternativas=[ALTERNATIVAS_COMPLETA["alternativas"][0]],
        razon_una_sola="Solo existe una forma estándar y segura de parametrizar consultas en la biblioteca utilizada."
    )
    resultado = validar_alternativas(una_alt)
    assert len(resultado["alternativas"]) == 1
    assert resultado["razon_una_sola"] is not None


def test_ninguna_recomendada_es_valido_cuando_ninguna_cumple_y_conserva():
    """Si ninguna alternativa cumple o todas rompen pruebas, ninguna se recomienda (recomendada=False en todas)."""
    sin_rec = con()
    for alt in sin_rec["alternativas"]:
        alt["recomendada"] = False
        alt["validacion"]["estado"] = "rompe"
        alt["validacion"]["rotas"] = ["test_1"]
    resultado = validar_alternativas(sin_rec)
    assert all(not a["recomendada"] for a in resultado["alternativas"])


@pytest.mark.parametrize("campo", CAMPOS_OBLIGATORIOS_RAIZ)
def test_cada_campo_raiz_es_obligatorio(campo):
    """Rechaza la respuesta si falta cualquiera de los campos obligatorios raíz."""
    incompleto = sin(campo)
    with pytest.raises(AlternativasInvalida) as exc:
        validar_alternativas(incompleto)
    assert campo in str(exc.value)


@pytest.mark.parametrize("campo", CAMPOS_OBLIGATORIOS_ALTERNATIVA)
def test_cada_campo_de_alternativa_es_obligatorio(campo):
    """Rechaza la respuesta si falta un campo requerido en alguna alternativa."""
    incompleto = con()
    del incompleto["alternativas"][0][campo]
    with pytest.raises(AlternativasInvalida) as exc:
        validar_alternativas(incompleto)
    assert campo in str(exc.value)


@pytest.mark.parametrize("campo", CAMPOS_OBLIGATORIOS_EXPLICACION)
def test_cada_campo_de_explicacion_es_obligatorio(campo):
    """La explicación [IA] debe tener obligatoriamente que_cambia, por_que_resuelve y que_conserva (RF-35)."""
    incompleto = con()
    del incompleto["alternativas"][0]["explicacion"][campo]
    with pytest.raises(AlternativasInvalida) as exc:
        validar_alternativas(incompleto)
    assert campo in str(exc.value)


@pytest.mark.parametrize("campo", CAMPOS_OBLIGATORIOS_VALIDACION)
def test_cada_campo_de_validacion_es_obligatorio(campo):
    """La validación debe incluir estado, conteos de pruebas, lista de rotas y motivo."""
    incompleto = con()
    del incompleto["alternativas"][0]["validacion"][campo]
    with pytest.raises(AlternativasInvalida) as exc:
        validar_alternativas(incompleto)
    assert campo in str(exc.value)


def test_rechaza_recomendada_con_estado_rompe():
    """SP7-A14.2: Rechaza 'recomendada: true' si la validación es 'rompe'."""
    invalido = con()
    invalido["alternativas"][0]["recomendada"] = True
    invalido["alternativas"][0]["validacion"]["estado"] = "rompe"
    invalido["alternativas"][0]["validacion"]["rotas"] = ["test_auth"]

    with pytest.raises(AlternativasInvalida) as exc:
        validar_alternativas(invalido)
    assert "recomendada" in str(exc.value)
    assert "conserva" in str(exc.value)


def test_rechaza_recomendada_con_estado_no_se_pudo_validar():
    """SP7-A14.2: Rechaza 'recomendada: true' si el estado es 'no se pudo validar'."""
    invalido = con()
    invalido["alternativas"][0]["recomendada"] = True
    invalido["alternativas"][0]["validacion"]["estado"] = "no se pudo validar"
    invalido["alternativas"][0]["validacion"]["motivo"] = "el entorno aislado no está disponible en el servidor"

    with pytest.raises(AlternativasInvalida) as exc:
        validar_alternativas(invalido)
    assert "recomendada" in str(exc.value)


def test_rechaza_recomendada_si_no_cumple_veredicto():
    """Rechaza 'recomendada: true' si veredicto.cumple es False, aunque la validación diga conserva."""
    invalido = con()
    invalido["alternativas"][0]["recomendada"] = True
    invalido["alternativas"][0]["veredicto"]["cumple"] = False
    invalido["alternativas"][0]["validacion"]["estado"] = "conserva"

    with pytest.raises(AlternativasInvalida) as exc:
        validar_alternativas(invalido)
    assert "recomendada" in str(exc.value)


def test_rechaza_multiples_alternativas_recomendadas():
    """RF-35: No puede haber más de una alternativa marcada como recomendada."""
    invalido = con()
    invalido["alternativas"][0]["recomendada"] = True
    invalido["alternativas"][1]["recomendada"] = True
    invalido["alternativas"][1]["validacion"]["estado"] = "conserva"

    with pytest.raises(AlternativasInvalida) as exc:
        validar_alternativas(invalido)
    assert "recomendada" in str(exc.value)


@pytest.mark.parametrize("estado", ["conserva", "rompe", "no se pudo validar"])
def test_estados_de_validacion_permitidos(estado):
    """Los únicos estados permitidos en validación son 'conserva', 'rompe' y 'no se pudo validar'."""
    valido = con()
    valido["alternativas"][0]["recomendada"] = (estado == "conserva")
    valido["alternativas"][0]["validacion"]["estado"] = estado
    if estado == "no se pudo validar":
        valido["alternativas"][0]["validacion"]["motivo"] = "Entorno apagado"
    assert validar_alternativas(valido)["alternativas"][0]["validacion"]["estado"] == estado


def test_estado_de_validacion_invalido_se_rechaza():
    """Estados desconocidos en validación son rechazados."""
    invalido = con()
    invalido["alternativas"][0]["validacion"]["estado"] = "funciona_bien"
    with pytest.raises(AlternativasInvalida):
        validar_alternativas(invalido)


def test_mas_de_tres_alternativas_se_rechaza():
    """RF-35: El sistema devuelve hasta 3 alternativas (maxItems: 3)."""
    cuatro_alts = con(
        alternativas=ALTERNATIVAS_COMPLETA["alternativas"] + [
            copy.deepcopy(ALTERNATIVAS_COMPLETA["alternativas"][0])
        ]
    )
    cuatro_alts["alternativas"][3]["id"] = "alt-4"
    cuatro_alts["alternativas"][3]["recomendada"] = False
    with pytest.raises(AlternativasInvalida):
        validar_alternativas(cuatro_alts)


def test_lista_vacia_de_alternativas_se_rechaza():
    """Debe existir al menos una alternativa propuesta (minItems: 1)."""
    with pytest.raises(AlternativasInvalida):
        validar_alternativas(con(alternativas=[]))


def test_tokens_como_entero_pasa():
    """Tokens puede ser un número entero de tokens consumidos."""
    valido = con(tokens=650)
    assert validar_alternativas(valido)["tokens"] == 650


def test_tokens_como_objeto_pasa():
    """Tokens puede ser un objeto con el desglose de prompt y candidatos."""
    valido = con(tokens={"total": 650})
    assert validar_alternativas(valido)["tokens"] == {"total": 650}


def test_pruebas_origen_proyecto_o_ia():
    """pruebas.origen debe ser 'proyecto' o 'ia'."""
    valido_ia = con()
    valido_ia["pruebas"] = {"origen": "ia", "archivo": "test_generado_ia.py"}
    assert validar_alternativas(valido_ia)["pruebas"]["origen"] == "ia"

    invalido = con()
    invalido["pruebas"] = {"origen": "externo", "archivo": "test.py"}
    with pytest.raises(AlternativasInvalida):
        validar_alternativas(invalido)


def test_campo_adicional_en_raiz_se_rechaza():
    """additionalProperties: false impide campos desconocidos en la raíz."""
    with pytest.raises(AlternativasInvalida):
        validar_alternativas(con(campo_inventado=True))


def test_campo_adicional_en_alternativa_se_rechaza():
    """additionalProperties: false impide campos desconocidos dentro de una alternativa."""
    invalido = con()
    invalido["alternativas"][0]["confianza_declarada"] = 0.99
    with pytest.raises(AlternativasInvalida):
        validar_alternativas(invalido)


def test_lo_que_no_es_objeto_se_rechaza():
    """Valores primitivos o listas en la raíz se rechazan."""
    for invalido in ["texto", 1234, False, None, [ALTERNATIVAS_COMPLETA]]:
        with pytest.raises(AlternativasInvalida):
            validar_alternativas(invalido)


def test_esquema_alternativas_vive_solo_en_ia_y_no_en_motor():
    """El esquema alternativas.schema.json vive únicamente en api/app/ia/."""
    dir_motor = RAIZ / "api" / "app" / "motor"
    assert not (dir_motor / "alternativas.schema.json").exists(), (
        "No deben existir copias de alternativas.schema.json en api/app/motor/"
    )


def test_el_contrato_openapi_v07_define_endpoint_alternativas_y_optimizacion():
    """El contrato toribio-api-v0-7.yaml define POST /proyectos/{id}/hallazgos/{hid}/alternativas y tipo 'Optimización' (SP7-A14.1)."""
    assert CONTRATO_V7.exists(), "El contrato OpenAPI v0.7 no existe"
    contrato = yaml.safe_load(CONTRATO_V7.read_text(encoding="utf-8"))

    ruta = "/proyectos/{id}/hallazgos/{hid}/alternativas"
    assert ruta in contrato["paths"], f"Falta ruta {ruta} en el contrato v0.7"
    op = contrato["paths"][ruta]["post"]

    # Respuestas y errores exigidos por SP7-A14.1: 401, 403, 404, 422, 429, 503
    for codigo in ["200", "401", "403", "404", "422", "429", "503"]:
        assert codigo in op["responses"], f"Falta código {codigo} en {ruta}"

    # Verificación del esquema de respuesta 200
    schema_ref = op["responses"]["200"]["content"]["application/json"]["schema"]["$ref"]
    nombre_esquema = schema_ref.split("/")[-1]
    esquema_contrato = contrato["components"]["schemas"][nombre_esquema]

    for campo in CAMPOS_OBLIGATORIOS_RAIZ:
        assert campo in esquema_contrato["required"], f"Falta {campo} en required de {nombre_esquema}"

    # Verificación de Optimización en el esquema de Hallazgo (RF-18 / SP7-A14.1)
    esquema_hallazgo = contrato["components"]["schemas"]["Hallazgo"]
    enum_eje = esquema_hallazgo["properties"]["eje"]["enum"]
    assert any("optimización" in str(e).lower() or "optimizacion" in str(e).lower() for e in enum_eje), (
        "El tipo/eje 'Optimización' debe estar presente en el esquema Hallazgo"
    )

    # Verificación de SP7-A15.3 / H1 de SP6-A20: archivos_omitidos incluye «o numeración»
    # Buscamos en esquema de ReglaAhoraRespuesta o similar donde esté archivos_omitidos
    esquemas = contrato["components"]["schemas"]
    encontrado_omitidos = False
    for nombre, esq in esquemas.items():
        if "properties" in esq and "archivos_omitidos" in esq["properties"]:
            desc = esq["properties"]["archivos_omitidos"].get("description", "")
            if "numeración" in desc.lower() or "numeracion" in desc.lower():
                encontrado_omitidos = True
                break
    assert encontrado_omitidos, "La descripción de archivos_omitidos debe mencionar «o numeración» (SP7-A15.3)"
