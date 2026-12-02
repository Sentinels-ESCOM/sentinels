"""Pruebas del contrato v0.8 y sus esquemas JSON para el Sprint 8 (SP8-A13, RF-20, RF-35).

Valida:
- `error.schema.json` con el cuerpo `{codigo, mensaje}` y su lista cerrada de códigos (A13.1, A13.2).
- `alternativas-v08.schema.json` y `alternativas.schema.json` con `tiempos` (RF-20) y `descartadas`.
- Rechazo de respuestas incompletas (p. ej. `tiempos` con mejora y sin corridas, `no medido` con cifras,
  o un error sin `codigo` / con código inventado).
- Consistencia del contrato OpenAPI `docs/insumos/sprint-08/toribio-api-v0-8.yaml` con las rutas nuevas
  (`GET /inicio`, `GET /health`, editor) y con todos sus ejemplos validados contra los esquemas reales.
"""

import copy
import json
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator

from app.esquemas_s7 import validar_alternativas
from app.esquemas_s8 import (
    CODIGOS_ERROR_API,
    RUTA_ESQUEMA_ALTERNATIVAS_V08,
    RUTA_ESQUEMA_ERROR,
    AlternativasV08Invalida,
    ErrorApiInvalido,
    validar_alternativas_v08,
    validar_error,
    verificar_sin_copias_en_motor_s8,
)
from app.guarda_esquemas import obtener_todas_las_rutas
from app.main import app

RAIZ = Path(__file__).resolve().parents[2]
CONTRATO_V8 = RAIZ / "docs" / "insumos" / "sprint-08" / "toribio-api-v0-8.yaml"

RESPUESTA_V08_COMPLETA = {
    "alternativas": [
        {
            "id": "alt-1",
            "diff": "--- app/busqueda.py\n+++ app/busqueda.py\n@@ -10,2 +10,3 @@\n def tiene_duplicados(items):\n-    return any(x in vistos for x in items)\n+    vistos = set(items)\n+    return len(vistos) < len(items)",
            "explicacion": {
                "que_cambia": "Convierte la colección a set antes de comparar tamaños.",
                "por_que_resuelve": "Evita la búsqueda lineal O(n^2) dentro del ciclo.",
                "que_conserva": "Devuelve exactamente el mismo booleano ante duplicados o listas vacías.",
            },
            "veredicto": {
                "cumple": True,
                "resumen": "cumple 3 de 3",
                "revisiones": [
                    "se lee y es sintaxis válida",
                    "la regla OPT-IN-LISTA ya no salta",
                    "no aparecen hallazgos nuevos",
                ],
            },
            "validacion": {
                "estado": "conserva",
                "pasan_original": 4,
                "pasan_corregido": 4,
                "total": 4,
                "rotas": [],
                "motivo": None,
            },
            "tiempos": {
                "estado": "medido",
                "original_ms": 12.4,
                "optimizada_ms": 3.1,
                "mejora_pct": 75.0,
                "corridas": 15,
                "motivo": None,
            },
            "lineas_cambiadas": 2,
            "recomendada": True,
        },
        {
            "id": "alt-2",
            "diff": "--- app/busqueda.py\n+++ app/busqueda.py\n@@ -10,2 +10,2 @@\n def tiene_duplicados(items):\n-    return any(x in vistos for x in items)\n+    return len(sorted(items)) != len(items)",
            "explicacion": {
                "que_cambia": "Ordena la lista para comprobar elementos adyacentes.",
                "por_que_resuelve": "Reduce el costo cuadrático en listas grandes.",
                "que_conserva": "La firma y retorno booleano original.",
            },
            "veredicto": {
                "cumple": True,
                "resumen": "cumple 3 de 3",
                "revisiones": ["se lee", "resuelve", "sin nuevos hallazgos"],
            },
            "validacion": {
                "estado": "conserva",
                "pasan_original": 4,
                "pasan_corregido": 4,
                "total": 4,
                "rotas": [],
                "motivo": None,
            },
            "tiempos": {
                "estado": "no medido",
                "original_ms": None,
                "optimizada_ms": None,
                "mejora_pct": None,
                "corridas": None,
                "motivo": "No hay una entrada fija para medir esta función.",
            },
            "lineas_cambiadas": 3,
            "recomendada": False,
        },
    ],
    "descartadas": [
        {
            "diff": "--- app/busqueda.py\n+++ app/busqueda.py\n@@ -99,1 +99,1 @@\n-x=1\n+x=2",
            "motivo": "El diff no aplicó sobre el archivo original.",
        }
    ],
    "razon_una_sola": None,
    "pruebas": {"origen": "proyecto", "archivo": "tests/test_busqueda.py"},
    "modelo": "gemini-2.5-flash",
    "version": "0.2.0",
    "tokens": {"promptTokenCount": 420, "candidatesTokenCount": 210, "totalTokenCount": 630},
}


def test_esquemas_v08_son_json_schema_draft_2020_12_validos():
    """Los esquemas error.schema.json y alternativas-v08.schema.json son Draft 2020-12 válidos."""
    for ruta in (RUTA_ESQUEMA_ERROR, RUTA_ESQUEMA_ALTERNATIVAS_V08):
        assert ruta.exists(), f"Falta el esquema {ruta}"
        Draft202012Validator.check_schema(json.loads(ruta.read_text(encoding="utf-8")))


def test_esquemas_v08_viven_solo_en_ia_y_no_en_motor():
    """SP6-A20 / SP8-A13: Los esquemas de IA no se duplican dentro de api/app/motor/."""
    verificar_sin_copias_en_motor_s8()


@pytest.mark.parametrize("codigo", CODIGOS_ERROR_API)
def test_error_valido_acepta_todos_los_codigos_de_la_lista_cerrada(codigo):
    """Cada código de la lista cerrada (incluyendo ia_intentos_agotados) es aceptado con mensaje."""
    cuerpo = {"codigo": codigo, "mensaje": f"Mensaje legible para {codigo}."}
    assert validar_error(cuerpo) == cuerpo


def test_error_sin_codigo_se_rechaza():
    """SP8-A13.2: Un error sin `codigo` es rechazado."""
    with pytest.raises(ErrorApiInvalido) as exc:
        validar_error({"mensaje": "El servicio externo no respondió."})
    assert "codigo" in str(exc.value)


def test_error_legacy_con_detail_sin_codigo_se_rechaza():
    """SP8-A13.2: El formato antiguo con `detail` ya no pasa la validación v0.8."""
    with pytest.raises(ErrorApiInvalido):
        validar_error({"detail": "Proyecto no encontrado."})


def test_error_con_codigo_inventado_se_rechaza():
    """No se aceptan códigos fuera de la lista cerrada oficial del contrato v0.8."""
    with pytest.raises(ErrorApiInvalido):
        validar_error({"codigo": "codigo_inventado", "mensaje": "Algo pasó."})


def test_error_sin_mensaje_o_mensaje_vacio_se_rechaza():
    """Un error sin mensaje o con espacios vacíos se rechaza."""
    for invalido in [
        {"codigo": "error_interno"},
        {"codigo": "error_interno", "mensaje": ""},
        {"codigo": "error_interno", "mensaje": "   "},
        {"codigo": "error_interno", "mensaje": "Ok", "extra": 123},
    ]:
        with pytest.raises(ErrorApiInvalido):
            validar_error(invalido)


def test_respuesta_alternativas_v08_completa_pasa():
    """SP8-A13.2: Una respuesta v0.8 completa (tiempos medidos/no medidos + descartadas) pasa."""
    assert validar_alternativas_v08(RESPUESTA_V08_COMPLETA) == RESPUESTA_V08_COMPLETA
    # El validador compatible usado por la guarda también la acepta
    assert validar_alternativas(RESPUESTA_V08_COMPLETA) == RESPUESTA_V08_COMPLETA


def test_tiempos_con_alternativa_mas_lenta_pasa():
    """Una alternativa más lenta (mejora_pct negativa) se reporta igual sin ocultar datos."""
    copia = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    copia["alternativas"][0]["tiempos"] = {
        "estado": "medido",
        "original_ms": 12.4,
        "optimizada_ms": 14.6,
        "mejora_pct": -17.7,
        "corridas": 15,
        "motivo": None,
    }
    assert validar_alternativas_v08(copia)["alternativas"][0]["tiempos"]["mejora_pct"] == -17.7


def test_respuesta_no_optimizacion_con_tiempos_nulo_y_descartadas_vacia_pasa():
    """En hallazgos de seguridad/buenas prácticas `tiempos` puede ser null y `descartadas` []."""
    copia = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    copia["alternativas"][0]["tiempos"] = None
    copia["alternativas"][1]["tiempos"] = None
    copia["descartadas"] = []
    assert validar_alternativas_v08(copia)["descartadas"] == []


def test_rechaza_tiempos_con_mejora_y_sin_corridas():
    """SP8-A13.2: Sin `corridas` válidas (>= 1) no puede reportarse `mejora_pct`."""
    incompleto = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    incompleto["alternativas"][0]["tiempos"] = {
        "estado": "medido",
        "original_ms": 12.4,
        "optimizada_ms": 3.1,
        "mejora_pct": 75.0,
        "corridas": None,
        "motivo": None,
    }
    with pytest.raises(AlternativasV08Invalida) as exc:
        validar_alternativas_v08(incompleto)
    assert "corridas" in str(exc.value)


def test_rechaza_tiempos_medido_con_cero_corridas_o_booleano():
    """`corridas: 0` o booleano (True/False) en corridas debe rechazarse."""
    for corridas_invalido in (0, -3, True, False):
        invalido = copy.deepcopy(RESPUESTA_V08_COMPLETA)
        invalido["alternativas"][0]["tiempos"]["corridas"] = corridas_invalido
        with pytest.raises(AlternativasV08Invalida):
            validar_alternativas_v08(invalido)


@pytest.mark.parametrize("campo_num", ["original_ms", "optimizada_ms", "mejora_pct", "corridas"])
def test_rechaza_tiempos_no_medido_con_cifras(campo_num):
    """Regla del diseño: «No medido» nunca lleva cifras (ni 0 ms ni mejora_pct ni corridas)."""
    invalido = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    invalido["alternativas"][1]["tiempos"][campo_num] = 0
    with pytest.raises(AlternativasV08Invalida):
        validar_alternativas_v08(invalido)


def test_rechaza_tiempos_no_medido_sin_motivo():
    """Cuando tiempos.estado es 'no medido', `motivo` es obligatorio y no vacío."""
    for motivo_invalido in (None, "", "   "):
        invalido = copy.deepcopy(RESPUESTA_V08_COMPLETA)
        invalido["alternativas"][1]["tiempos"]["motivo"] = motivo_invalido
        with pytest.raises(AlternativasV08Invalida):
            validar_alternativas_v08(invalido)


def test_rechaza_respuesta_v08_sin_descartadas_o_descartada_incompleta():
    """SP8-A13.1/A13.2: La respuesta v0.8 exige `descartadas` y cada elemento requiere `{diff, motivo}`."""
    sin_desc = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    del sin_desc["descartadas"]
    with pytest.raises(AlternativasV08Invalida):
        validar_alternativas_v08(sin_desc)

    sin_motivo = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    del sin_motivo["descartadas"][0]["motivo"]
    with pytest.raises(AlternativasV08Invalida):
        validar_alternativas_v08(sin_motivo)

    sin_diff = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    del sin_diff["descartadas"][0]["diff"]
    with pytest.raises(AlternativasV08Invalida):
        validar_alternativas_v08(sin_diff)


def test_rechaza_descartada_vacia_de_motivo_pero_acepta_diff_nulo():
    """Si una propuesta no trajo diff, `descartadas` admite `diff: null`, pero `motivo` no vacío."""
    con_diff_nulo = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    con_diff_nulo["descartadas"] = [{"diff": None, "motivo": "No incluyó diff."}]
    assert validar_alternativas_v08(con_diff_nulo)["descartadas"][0]["diff"] is None

    motivo_vacio = copy.deepcopy(RESPUESTA_V08_COMPLETA)
    motivo_vacio["descartadas"] = [{"diff": None, "motivo": "   "}]
    with pytest.raises(AlternativasV08Invalida):
        validar_alternativas_v08(motivo_vacio)


def test_contrato_openapi_v08_es_completo_y_consistente():
    """SP8-A13.1: Verifica toribio-api-v0-8.yaml: rutas nuevas, Error cerrado, tiempos y descartadas."""
    assert CONTRATO_V8.exists(), "Falta docs/insumos/sprint-08/toribio-api-v0-8.yaml"
    contrato = yaml.safe_load(CONTRATO_V8.read_text(encoding="utf-8"))

    assert contrato["openapi"] == "3.1.0"
    assert contrato["info"]["version"] == "0.8.0"

    schemas = contrato["components"]["schemas"]
    # 1. Error con {codigo, mensaje} y exactamente la lista cerrada de 11 códigos
    err_schema = schemas["Error"]
    assert err_schema["required"] == ["codigo", "mensaje"]
    assert set(err_schema["properties"]["codigo"]["enum"]) == set(CODIGOS_ERROR_API)
    assert "ia_intentos_agotados" in err_schema["properties"]["codigo"]["enum"]

    # 2. Todas las respuestas compartidas de error cumplen error.schema.json y no usan `detail`
    for nombre_resp, resp in contrato["components"]["responses"].items():
        contenido = resp["content"]["application/json"]
        assert contenido["schema"]["$ref"] == "#/components/schemas/Error", (
            f"La respuesta {nombre_resp} no referencia #/components/schemas/Error"
        )
        if "example" in contenido:
            validar_error(contenido["example"])
        if "examples" in contenido:
            for ej_nombre, ej in contenido["examples"].items():
                validar_error(ej["value"])

    # 3. Alternativas v0.8 define tiempos, descartadas y códigos 401/403/404/422/429/500/503/504
    ruta_alt = "/proyectos/{id}/hallazgos/{hid}/alternativas"
    op_alt = contrato["paths"][ruta_alt]["post"]
    for st in ("200", "401", "403", "404", "422", "429", "500", "503", "504"):
        assert st in op_alt["responses"], f"Falta respuesta {st} en {ruta_alt}"

    ej_opt = op_alt["responses"]["200"]["content"]["application/json"]["examples"]["optimizacionMedida"]["value"]
    validar_alternativas_v08(ej_opt)

    assert "descartadas" in schemas["AlternativasRespuesta"]["required"]
    assert "tiempos" in schemas["AlternativaItem"]["properties"]

    # 4. Rutas nuevas integradas en develop (11-nov): /inicio, /health ampliado y editor
    paths = contrato["paths"]
    assert "get" in paths["/inicio"]
    assert "get" in paths["/proyectos/{id}"]
    assert "get" in paths["/proyectos/{id}/contexto/elementos"]
    assert "get" in paths["/proyectos/{id}/archivos/contenido"]
    assert "put" in paths["/proyectos/{id}/archivos/contenido"]
    assert "get" in paths["/proyectos/{id}/versiones"]

    # Health requiere motor, ia y entorno_aislado
    for campo in ("status", "version", "motor", "ia", "entorno_aislado"):
        assert campo in schemas["HealthResponse"]["required"]

    # Validar también los ejemplos de error inline en las rutas
    for ruta_str, metodos in paths.items():
        for metodo, op in metodos.items():
            for status_str, resp_def in op.get("responses", {}).items():
                if not status_str.startswith(("4", "5")) or "$ref" in resp_def:
                    continue
                contenido = resp_def.get("content", {}).get("application/json", {})
                assert contenido.get("schema", {}).get("$ref") == "#/components/schemas/Error", (
                    f"{metodo.upper()} {ruta_str} ({status_str}) debe usar #/components/schemas/Error"
                )
                if "example" in contenido:
                    validar_error(contenido["example"])
                for ej in contenido.get("examples", {}).values():
                    validar_error(ej["value"])


def test_paridad_completa_entre_rutas_fastapi_y_contrato_v08():
    """Todas las rutas montadas en FastAPI existen en toribio-api-v0-8.yaml y viceversa."""
    rutas_sp9 = {
        ("GET", "/proyectos/{id}/analisis/{aid}/reporte"),
        # S043-P1 (ADR-0014): diagnóstico de proveedores, solo administradores; posterior a v0.8.
        ("GET", "/health/ia"),
    }
    contrato = yaml.safe_load(CONTRATO_V8.read_text(encoding="utf-8"))
    ops_yaml = {(m.upper(), p) for p, mdict in contrato["paths"].items() for m in mdict}
    ops_app = {
        (m, r.path.replace("{proyecto_id}", "{id}"))
        for r in obtener_todas_las_rutas(app)
        for m in r.methods
        if m in ("GET", "POST", "PUT", "DELETE")
    }
    assert (ops_app - ops_yaml) - rutas_sp9 == set(), f"Rutas activas faltantes en v0.8: {(ops_app - ops_yaml) - rutas_sp9}"
    assert ops_yaml - ops_app == set(), f"Rutas sobrantes en v0.8 sin endpoint: {ops_yaml - ops_app}"


def test_health_en_vivo_cumple_esquema_de_contrato_v08():
    """La respuesta real de GET /health cumple HealthResponse en toribio-api-v0-8.yaml."""
    contrato = yaml.safe_load(CONTRATO_V8.read_text(encoding="utf-8"))
    health_schema = contrato["components"]["schemas"]["HealthResponse"]
    cliente = TestClient(app)
    res = cliente.get("/health")
    assert res.status_code == 200
    Draft202012Validator(health_schema).validate(res.json())

