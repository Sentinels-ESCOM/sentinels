"""Pruebas de exportación del reporte de análisis en JSON (SP9-A02.1, RF-26).

Verifica:
1. El esquema `api/app/reporte.schema.json` es JSON Schema Draft 2020-12 válido.
2. `validar_reporte` acepta reportes completos y consistentes.
3. `validar_reporte` rechaza reportes incompletos o con conteos inconsistentes.
4. `GET /proyectos/{id}/analisis/{aid}/reporte` devuelve el reporte estructurado en JSON.
5. Prueba obligatoria con dos cuentas (RN-05): Ana no puede ser leída por Beto (404).
6. Petición sin token devuelve 401 `sin_sesion`.
7. Análisis o proyecto inexistente devuelve 404 `no_encontrado`.
"""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from app.esquemas_s9 import RUTA_ESQUEMA_REPORTE, ReporteInvalido, validar_reporte
from tests.conftest import con_token, crear_proyecto

PID_ANA = "00000000-0000-0000-0000-000000000001"
ANA = con_token("token-ana")
BETO = con_token("token-beto")


@pytest.fixture
def reporte_valido():
    return {
        "analisis_id": "00000000-0000-4000-8000-000000000001",
        "proyecto": {
            "id": PID_ANA,
            "nombre": "Mi Proyecto Seguro",
            "descripcion": "Proyecto de prueba para exportación",
        },
        "fecha": "2026-11-17T12:00:00Z",
        "version_motor": "0.1.0",
        "reglas_evaluadas": ["ruff E741", "ruff F401", "bandit B101"],
        "conteos": {
            "total": 2,
            "por_severidad": {
                "crítica": 0,
                "alta": 1,
                "media": 1,
                "baja": 0,
            },
            "por_regla": {
                "ruff E741": 1,
                "bandit B101": 1,
            },
        },
        "hallazgos": [
            {
                "id": "h-01",
                "archivo": "src/main.py",
                "linea": 10,
                "regla": "ruff E741",
                "rf": "RF-07",
                "severidad": "alta",
                "mensaje": "Nombre de variable ambiguo 'l'",
                "instrumento": {"nombre": "ruff", "version": "0.1.0"},
                "estado": "detectado por regla",
                "version_motor": "0.1.0",
            },
            {
                "id": "h-02",
                "archivo": "src/auth.py",
                "linea": 42,
                "regla": "bandit B101",
                "rf": "RF-10",
                "severidad": "media",
                "mensaje": "Uso de assert en código de producción",
                "instrumento": {"nombre": "bandit", "version": "1.7.0"},
                "estado": "detectado por regla",
                "version_motor": "0.1.0",
            },
        ],
    }


def test_esquema_reporte_es_draft_2020_12_valido():
    """El esquema reporte.schema.json existe y es sintácticamente válido en Draft 2020-12."""
    assert RUTA_ESQUEMA_REPORTE.exists()
    contenido = json.loads(RUTA_ESQUEMA_REPORTE.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(contenido)
    assert contenido["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert contenido["title"] == "ReporteAnalisis"


def test_validador_acepta_reporte_completo(reporte_valido):
    """validar_reporte retorna el reporte íntegro cuando cumple todos los campos."""
    resultado = validar_reporte(reporte_valido)
    assert resultado["analisis_id"] == reporte_valido["analisis_id"]
    assert resultado["conteos"]["total"] == 2
    assert len(resultado["hallazgos"]) == 2


@pytest.mark.parametrize(
    "campo_faltante",
    ["proyecto", "fecha", "version_motor", "reglas_evaluadas", "conteos", "hallazgos"],
)
def test_validador_rechaza_reporte_sin_campo_requerido(reporte_valido, campo_faltante):
    """Cualquier reporte sin uno de los 6 campos requeridos de RF-26 es rechazado."""
    copia = dict(reporte_valido)
    del copia[campo_faltante]
    with pytest.raises(ReporteInvalido) as exc:
        validar_reporte(copia)
    assert campo_faltante in str(exc.value)


def test_validador_rechaza_inconsistencia_entre_total_y_hallazgos(reporte_valido):
    """RF-25 / RF-26: conteos.total debe coincidir exactamente con len(hallazgos)."""
    reporte_valido["conteos"]["total"] = 99
    with pytest.raises(ReporteInvalido) as exc:
        validar_reporte(reporte_valido)
    assert "no coincide con el número real de hallazgos" in str(exc.value)


def test_validador_rechaza_inconsistencia_en_suma_de_severidades(reporte_valido):
    """La suma de por_severidad debe sumar el total del análisis."""
    reporte_valido["conteos"]["por_severidad"]["alta"] = 5
    with pytest.raises(ReporteInvalido) as exc:
        validar_reporte(reporte_valido)
    assert "La suma de severidades" in str(exc.value)


# --- Pruebas de integración HTTP contra GET /proyectos/{id}/analisis/{aid}/reporte ---


def test_ruta_reporte_sin_sesion_da_401(cliente):
    """Petición anónima devuelve 401 sin_sesion."""
    r = cliente.get("/proyectos/00000000-0000-0000-0000-000000000001/analisis/00000000-0000-4000-8000-000000000001/reporte")
    assert r.status_code == 401
    assert r.json()["codigo"] == "sin_sesion"


def test_ruta_reporte_devuelve_json_completo(cliente, falso):
    """GET .../reporte devuelve el reporte completo con estado 200 y cumple el esquema."""
    pid = crear_proyecto(cliente, token="token-ana", nombre="Proyecto Exportable")
    falso.archivos[pid] = [
        {"ruta": "app.py", "contenido": "def test():\n    l = 1\n", "lineas": 2, "analizable": True}
    ]
    # Lanzar análisis para generar datos reales en Supabase
    r_analisis = cliente.post(f"/proyectos/{pid}/analisis", headers=ANA)
    assert r_analisis.status_code == 201
    aid = r_analisis.json()["analisis_id"]

    r = cliente.get(f"/proyectos/{pid}/analisis/{aid}/reporte", headers=ANA)
    assert r.status_code == 200
    datos = r.json()

    # Validación formal contra el esquema
    validar_reporte(datos)
    assert datos["proyecto"]["id"] == pid
    assert datos["proyecto"]["nombre"] == "Proyecto Exportable"
    assert "fecha" in datos
    assert "version_motor" in datos
    assert isinstance(datos["reglas_evaluadas"], list)
    assert datos["conteos"]["total"] == len(datos["hallazgos"])
    assert "crítica" in datos["conteos"]["por_severidad"]


def test_cuenta_b_no_puede_exportar_reporte_de_cuenta_a(cliente, falso):
    """RN-05: El usuario Beto recibe 404 al intentar obtener el reporte del proyecto de Ana."""
    pid = crear_proyecto(cliente, token="token-ana", nombre="Secreto de Ana")
    falso.archivos[pid] = [
        {"ruta": "app.py", "contenido": "x = 1\n", "lineas": 1, "analizable": True}
    ]
    r_analisis = cliente.post(f"/proyectos/{pid}/analisis", headers=ANA)
    aid = r_analisis.json()["analisis_id"]

    # Beto intenta leer el reporte del proyecto de Ana
    r = cliente.get(f"/proyectos/{pid}/analisis/{aid}/reporte", headers=BETO)
    assert r.status_code == 404
    assert r.json()["codigo"] == "no_encontrado"


def test_analisis_inexistente_da_404(cliente):
    """Un aid que no existe en el proyecto devuelve 404 no_encontrado."""
    pid = crear_proyecto(cliente, token="token-ana", nombre="Proyecto Vacio")
    r = cliente.get(
        f"/proyectos/{pid}/analisis/00000000-0000-4000-8000-999999999999/reporte",
        headers=ANA,
    )
    assert r.status_code == 404
    assert r.json()["codigo"] == "no_encontrado"
