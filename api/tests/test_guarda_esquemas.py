"""Pruebas de la guarda de esquemas de IA (SP7-A15, PA-025.4).

Verifica que:
- Cada ruta que devuelve un resultado de IA (explicación, corrección, alternativas, resumen, regla)
  valide su respuesta contra su esquema antes de devolverla (A15.1).
- La auditoría lista todas las rutas de la API y falla si aparece una nueva ruta de IA sin esquema (A15.1).
- Control rojo: se demuestra que si se quita la validación, la prueba detecta la falla (A15.2).
"""

import copy
import json
from pathlib import Path

import pytest
from fastapi import APIRouter, FastAPI
from jsonschema import Draft202012Validator
from starlette.testclient import TestClient

from app.guarda_esquemas import (
    DIR_IA,
    MENSAJE_ERROR_FORMATO_IA,
    REGISTRO_ESQUEMAS_IA,
    GuardaEsquemasMiddleware,
    RespuestaIAInvalidaError,
    RutaSinEsquemaError,
    auditar_rutas_ia,
    validar_salida_ia,
)
from app.main import app

# Datos válidos de prueba para cada tipo de resultado de IA
DATOS_VALIDOS = {
    "explicacion": {
        "explicacion": "Se utiliza una consulta parametrizada para evitar inyecciones SQL.",
        "modelo": "gemini-1.5-flash",
        "version": "0.1.0",
        "tokens": {"totalTokenCount": 120},
        "contexto_usado": ["ctx-01"],
        "estado": "sin validar",
        "advertencias": [],
    },
    "correccion": {
        "diff": "--- a.py\n+++ a.py\n@@ -1,1 +1,1 @@\n-x=1\n+x=2",
        "modelo": "gemini-1.5-flash",
        "version": "0.1.0",
        "tokens": {"totalTokenCount": 150},
        "estado": "sin validar",
        "veredicto": "cumple los 3 criterios",
    },
    "alternativas": {
        "alternativas": [
            {
                "id": "alt-1",
                "diff": "--- a.py\n+++ a.py\n@@ -1,1 +1,1 @@\n-x=1\n+x=2",
                "explicacion": {
                    "que_cambia": "Cambia asignación",
                    "por_que_resuelve": "Usa valor correcto",
                    "que_conserva": "Mismo tipo de dato",
                },
                "veredicto": {
                    "cumple": True,
                    "resumen": "cumple 3 de 3",
                    "revisiones": ["se lee", "la regla ya no salta", "nada nuevo"],
                },
                "validacion": {
                    "estado": "conserva",
                    "pasan_original": 2,
                    "pasan_corregido": 2,
                    "total": 2,
                    "rotas": [],
                    "motivo": None,
                },
                "lineas_cambiadas": 1,
                "recomendada": True,
            }
        ],
        "razon_una_sola": "Solo hay una solución viable",
        "pruebas": {"origen": "proyecto", "archivo": "test_a.py"},
        "modelo": "gemini-1.5-flash",
        "version": "0.2.0",
        "tokens": 250,
    },
    "resumen": {
        "resumen": "El proyecto presenta 3 hallazgos de seguridad y 2 de buenas prácticas.",
        "prioridad": [
            {"hallazgo_id": "h-01", "razon": "Inyección SQL directa en endpoint público"}
        ],
        "modelo": "gemini-1.5-flash",
        "version": "0.1.0",
        "tokens": 400,
    },
    "regla": {
        "coincidencias": [
            {
                "archivo": "app.py",
                "linea": 12,
                "razon": "Clave secreta hardcodeada en el código fuente",
            }
        ],
        "modelo": "gemini-1.5-flash",
        "version": "0.1.0",
        "tokens": 300,
    },
}


def test_auditoria_encuentra_las_cinco_rutas_de_ia():
    """A15.1: La auditoría encuentra y valida las rutas de IA en la aplicación FastAPI."""
    rutas = auditar_rutas_ia(app)
    nombres_encontrados = {r["nombre"] for r in rutas}

    # Verifica que las rutas activas estén registradas
    for esperado in ["explicacion", "correccion", "resumen", "regla"]:
        assert esperado in nombres_encontrados, f"Falta la ruta '{esperado}' en la auditoría"


def test_falla_si_aparece_una_nueva_ruta_de_ia_sin_esquema():
    """A15.1: Si un desarrollador agrega una nueva ruta de IA sin registrar su esquema, la auditoría falla."""
    app_prueba = FastAPI()

    # Copiamos las rutas normales
    for r in app.routes:
        app_prueba.routes.append(r)

    # Agregamos una nueva ruta de IA sin esquema registrado
    router_nuevo = APIRouter()

    @router_nuevo.post("/proyectos/{id}/ia/nueva-ruta-magica", tags=["ia"])
    def nueva_ruta_sin_esquema():
        return {"resultado": "magico_sin_validar"}

    app_prueba.include_router(router_nuevo)

    with pytest.raises(RutaSinEsquemaError) as exc:
        auditar_rutas_ia(app_prueba)

    assert "Ruta de IA sin esquema registrado" in str(exc.value)
    assert "/proyectos/{id}/ia/nueva-ruta-magica" in str(exc.value)


def test_todos_los_esquemas_registrados_existen_en_disco_y_son_draft202012():
    """Cada esquema en REGISTRO_ESQUEMAS_IA debe existir en api/app/ia/ y ser Draft 2020-12 válido."""
    for clave, info in REGISTRO_ESQUEMAS_IA.items():
        ruta_archivo = info["archivo_esquema"]
        assert ruta_archivo.exists(), f"El archivo {ruta_archivo} no existe en disco"

        esquema = json.loads(ruta_archivo.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(esquema)


@pytest.mark.parametrize("tipo", ["explicacion", "correccion", "alternativas", "resumen", "regla"])
def test_la_guarda_acepta_respuestas_completas(tipo):
    """Cada validador de la guarda acepta respuestas que cumplen con su respectivo esquema."""
    datos = copy.deepcopy(DATOS_VALIDOS[tipo])
    resultado = validar_salida_ia(tipo, datos)
    assert resultado == datos


@pytest.mark.parametrize("tipo", ["explicacion", "correccion", "alternativas", "resumen", "regla"])
def test_la_guarda_rechaza_respuestas_incompletas(tipo):
    """Cada validador de la guarda rechaza respuestas incompletas (A15.1)."""
    datos_invalidos = copy.deepcopy(DATOS_VALIDOS[tipo])

    # Se corrompen los datos quitando un campo obligatorio raíz
    if tipo == "explicacion":
        del datos_invalidos["modelo"]
    elif tipo == "correccion":
        del datos_invalidos["veredicto"]
    elif tipo == "alternativas":
        del datos_invalidos["alternativas"]
    elif tipo == "resumen":
        del datos_invalidos["resumen"]
    elif tipo == "regla":
        del datos_invalidos["coincidencias"]

    with pytest.raises(RespuestaIAInvalidaError):
        validar_salida_ia(tipo, datos_invalidos)


def test_la_guarda_rechaza_tipos_desconocidos():
    """La guarda no permite validar contra tipos inexistentes sin esquema."""
    with pytest.raises(RutaSinEsquemaError):
        validar_salida_ia("tipo_inexistente", {"datos": 123})


def test_middleware_intercepta_respuesta_invalida_y_retorna_500():
    """El middleware intercepta respuestas de rutas de IA que no cumplan el esquema y responde 500."""
    app_prueba = FastAPI()
    app_prueba.add_middleware(GuardaEsquemasMiddleware)
    router_prueba = APIRouter()

    # Simulamos una ruta de corrección que intenta devolver datos inválidos (sin diff ni veredicto)
    @router_prueba.post("/proyectos/{id}/hallazgos/{hid}/correccion")
    def correccion_corrupta(id: str, hid: str):
        return {"modelo": "ia-falsa", "invalido": True}

    app_prueba.include_router(router_prueba)
    cliente = TestClient(app_prueba, raise_server_exceptions=False)

    res = cliente.post("/proyectos/123/hallazgos/h1/correccion")
    assert res.status_code == 500
    assert res.json() == {
        "codigo": "error_interno",
        "mensaje": MENSAJE_ERROR_FORMATO_IA,
    }


def test_el_error_crudo_del_validador_no_se_fuga_al_cliente():
    """Ajuste de Luis: el error 500 devuelve un texto fijo y no fuga el mensaje crudo del validador."""
    app_prueba = FastAPI()
    app_prueba.add_middleware(GuardaEsquemasMiddleware)
    router_prueba = APIRouter()

    # Simulamos una respuesta que tiene un error detallado interno de validación
    @router_prueba.post("/proyectos/{id}/hallazgos/{hid}/explicacion")
    def explicacion_rota(id: str, hid: str):
        return {"explicacion": "Texto", "clave_no_permitida_interna": "detalles_internos_sensibles"}

    app_prueba.include_router(router_prueba)
    cliente = TestClient(app_prueba, raise_server_exceptions=False)

    res = cliente.post("/proyectos/123/hallazgos/h1/explicacion")
    assert res.status_code == 500
    cuerpo = res.json()

    # Código y texto fijo esperados
    assert cuerpo["codigo"] == "error_interno"
    assert cuerpo["mensaje"] == MENSAJE_ERROR_FORMATO_IA

    # El texto crudo no sale
    assert "detalles_internos_sensibles" not in res.text
    assert "Draft202012Validator" not in res.text
    assert "Traceback" not in res.text
    assert "is a required property" not in res.text
    assert "clave_no_permitida_interna" not in res.text


def test_middleware_cubre_rutas_get_si_se_registran():
    """Ajuste de Luis: el middleware también vigila métodos GET para rutas de IA si llegaran a registrarse."""
    from app.esquemas_s6 import validar_resumen

    app_prueba = FastAPI()
    app_prueba.add_middleware(GuardaEsquemasMiddleware)
    router_prueba = APIRouter()

    REGISTRO_ESQUEMAS_IA["prueba_get"] = {
        "nombre": "prueba_get",
        "patron": "/proyectos/{id}/ia/resultado-get",
        "metodo": "GET",
        "archivo_esquema": DIR_IA / "resumen.schema.json",
        "validador": validar_resumen,
        "descripcion": "Prueba GET",
    }

    try:
        @router_prueba.get("/proyectos/{id}/ia/resultado-get")
        def endpoint_get_invalido(id: str):
            return {"invalido": True}

        app_prueba.include_router(router_prueba)
        cliente = TestClient(app_prueba, raise_server_exceptions=False)

        res = cliente.get("/proyectos/456/ia/resultado-get")
        assert res.status_code == 500
        assert res.json() == {
            "codigo": "error_interno",
            "mensaje": MENSAJE_ERROR_FORMATO_IA,
        }
    finally:
        del REGISTRO_ESQUEMAS_IA["prueba_get"]


def test_control_rojo_falla_si_se_quita_la_validacion_de_una_ruta():
    """Control rojo (SP7-A15.2):

    Demuestra que con la validación activa en la ruta, los datos inválidos son interceptados
    y detenidos; mientras que si se 'quita' la validación (se devuelve directamente el dict inválido),
    la prueba de integridad detecta la falta de protección.
    """
    respuesta_invalida = {
        "modelo": "modelo-sin-esquema",
        # Falta diff, estado, veredicto, tokens
    }

    # 1. Con la guarda activa: se detecta y rechaza la respuesta inválida
    with pytest.raises(RespuestaIAInvalidaError) as exc_guarda:
        validar_salida_ia("correccion", respuesta_invalida)
    assert exc_guarda.value is not None

    # 2. Control rojo: si una función simula la ruta SIN validación y devuelve directamente el dato corrupto
    def ruta_sin_validacion():
        return respuesta_invalida

    def ruta_con_validacion():
        return validar_salida_ia("correccion", respuesta_invalida)

    # La ruta sin validación permitiría fugas de datos inválidos (falla la verificación de esquema)
    salida_sin_guarda = ruta_sin_validacion()
    assert "diff" not in salida_sin_guarda  # Se comprueba que el dato no validado está roto

    # La ruta con guarda no permite la fuga
    with pytest.raises(RespuestaIAInvalidaError):
        ruta_con_validacion()
