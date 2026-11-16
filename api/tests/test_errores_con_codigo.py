"""Pruebas de errores con código cerrado `{codigo, mensaje}` y sanitización (SP8-A14).

Verifica:
- A14.1: Cada error en rutas de análisis y de IA (y manejador común de FastAPI) responde
  `{codigo, mensaje}` validado contra `api/app/ia/error.schema.json`, conservando su estado HTTP.
- A14.2: Ningún texto crudo del proveedor de IA ni de Docker/entorno aislado llega al cliente.
- A14.3: Control rojo: quitar los manejadores o el código de una ruta provoca falla inmediata.
"""

import subprocess
from datetime import datetime, timezone

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.errores import (
    EntornoNoDisponibleError,
    RutaSinCodigoError,
    auditar_errores_rutas,
    registrar_manejadores_error,
)
from app.esquemas_s8 import CODIGOS_ERROR_API, ErrorApiInvalido, validar_error
from app.ia.candado import RegistroConsulta, USO_DE_DATOS_POR_PROVEEDOR
from app.ia.provider import ProviderUnavailableError
from app.ia.simulated import SimulatedProvider
from app.main import app
from app.motor import MotorNoDisponible
from app.supabase import get_supabase
from tests.conftest import con_token

PID = "00000000-0000-0000-0000-000000000001"
PID_BETO = "00000000-0000-0000-0000-000000000099"
AID = "00000000-0000-0000-0000-000000000010"
HID = "h-01"
ANA = con_token("token-ana")


def _preparar_proyecto(falso, *, con_aceptacion=True, con_archivo=True, con_hallazgo=True):
    if not any(f["id"] == PID for f in falso.filas):
        falso.agregar_proyecto("ana-id", PID)
    if not hasattr(falso, "contexto_guardado"):
        falso.contexto_guardado = lambda token, pid: (
            falso.contextos.get(pid, {}).get("texto")
            if isinstance(falso.contextos.get(pid), dict)
            else falso.contextos.get(pid)
        )
    if con_archivo:
        falso.archivos[PID] = [
            {"ruta": "app.py", "contenido": "def f(x):\n    return x\n", "lineas": 2, "analizable": True}
        ]
    if con_hallazgo:
        falso.analisis = getattr(falso, "analisis", [])
        falso.analisis.append(
            {
                "id": AID,
                "owner_id": "ana-id",
                "proyecto_id": PID,
                "total": 1,
                "por_severidad": {"crítica": 0, "alta": 1, "media": 0, "baja": 0},
                "por_regla": {"ruff E741": 1},
                "reglas_evaluadas": ["ruff E741"],
                "version_motor": "0.1.0",
                "created_at": "2026-11-11T12:00:00Z",
                "hallazgos": [
                    {
                        "id": HID,
                        "archivo": "app.py",
                        "linea": 1,
                        "regla": "ruff E741",
                        "rf": "RF-07",
                        "severidad": "alta",
                        "mensaje": "Nombre ambiguo",
                        "instrumento": {"nombre": "ruff", "version": "0.1.0"},
                        "estado": "detectado por regla",
                        "version_motor": "0.1.0",
                    }
                ],
            }
        )
    if con_aceptacion:
        falso.otorgar_aceptacion(
            "token-ana", "ana-id", PID, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
        )


def _registrar_consultas(falso, cantidad, *, resultado="completada"):
    ahora = datetime.now(timezone.utc)
    for _ in range(cantidad):
        falso.consultas.append(
            RegistroConsulta(
                owner_id="ana-id",
                proyecto_id=PID,
                proveedor="simulado",
                modelo="determinista-v1",
                tokens_entrada=10,
                tokens_salida=10,
                costo_estimado=0.0,
                duracion_ms=5,
                resultado=resultado,
                creada_en=ahora,
            )
        )


def _exigir_error(resp, status_esperado, codigo_esperado=None):
    assert resp.status_code == status_esperado, f"Esperado {status_esperado}, fue {resp.status_code}: {resp.text}"
    cuerpo = validar_error(resp.json())
    assert "detail" not in cuerpo
    if codigo_esperado is not None:
        assert cuerpo["codigo"] == codigo_esperado
    return cuerpo


# --- A14.1: Auditoría y recorrido completo de rutas de análisis e IA -----------------------------


def test_auditoria_errores_encuentra_manejadores_y_rutas_con_codigo():
    """A14.1: Todos los manejadores comunes y módulos de análisis/IA asignan códigos cerrados."""
    resultado = auditar_errores_rutas(app)
    assert len(resultado["manejadores"]) >= 10
    assert "analisis.py" in resultado["modulos_auditados"]
    assert "alternativas.py" in resultado["modulos_auditados"]


@pytest.mark.parametrize(
    "metodo, ruta, cuerpo",
    [
        ("GET", "/cuota", None),
        ("GET", "/inicio", None),
        ("GET", f"/proyectos/{PID}/aceptacion-ia", None),
        ("POST", f"/proyectos/{PID}/aceptacion-ia", None),
        ("DELETE", f"/proyectos/{PID}/aceptacion-ia", None),
        ("POST", f"/proyectos/{PID}/analisis", None),
        ("GET", f"/proyectos/{PID}/analisis/ultimo", None),
        ("POST", f"/proyectos/{PID}/contexto/procesar", None),
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/explicacion", None),
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/correccion", None),
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/alternativas", None),
        ("POST", f"/proyectos/{PID}/analisis/{AID}/resumen", None),
        ("POST", f"/proyectos/{PID}/reglas/probar", {"regla": "Sin print"}),
    ],
)
def test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo(cliente, metodo, ruta, cuerpo):
    """A14.1: Cada ruta de análisis/IA responde 401 con codigo='sin_sesion' sin token."""
    resp = cliente.request(metodo, ruta, json=cuerpo)
    _exigir_error(resp, 401, "sin_sesion")


@pytest.mark.parametrize(
    "metodo, ruta, cuerpo",
    [
        ("GET", f"/proyectos/{PID}/aceptacion-ia", None),
        ("POST", f"/proyectos/{PID}/aceptacion-ia", None),
        ("DELETE", f"/proyectos/{PID}/aceptacion-ia", None),
        ("POST", f"/proyectos/{PID}/analisis", None),
        ("GET", f"/proyectos/{PID}/analisis/ultimo", None),
        ("POST", f"/proyectos/{PID}/contexto/procesar", None),
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/explicacion", None),
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/correccion", None),
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/alternativas", None),
        ("POST", f"/proyectos/{PID}/analisis/{AID}/resumen", None),
        ("POST", f"/proyectos/{PID}/reglas/probar", {"regla": "Sin print"}),
    ],
)
def test_recorrido_rutas_inexistentes_devuelve_404_con_codigo(cliente, metodo, ruta, cuerpo):
    """A14.1: Cada ruta de análisis/IA responde 404 con codigo='no_encontrado' ante recurso inexistente."""
    resp = cliente.request(metodo, ruta, json=cuerpo, headers=ANA)
    _exigir_error(resp, 404, "no_encontrado")


@pytest.mark.parametrize(
    "ruta, cuerpo",
    [
        (f"/proyectos/{PID}/contexto/procesar", None),
        (f"/proyectos/{PID}/hallazgos/{HID}/explicacion", None),
        (f"/proyectos/{PID}/hallazgos/{HID}/correccion", None),
        (f"/proyectos/{PID}/hallazgos/{HID}/alternativas", None),
        (f"/proyectos/{PID}/analisis/{AID}/resumen", None),
        (f"/proyectos/{PID}/reglas/probar", {"regla": "Sin print"}),
    ],
)
def test_recorrido_rutas_ia_sin_aceptacion_y_cuota_y_fallidas(
    cliente, falso, ruta, cuerpo
):
    """A14.1: Rutas de IA distinguen 403 sin_aceptacion, 429 sin_cuota y 429 ia_intentos_agotados."""
    _preparar_proyecto(falso, con_aceptacion=False)
    falso.contextos[PID] = {"texto": "El sistema valida sesiones.", "updated_at": "2026-11-11T12:00:00Z"}

    # 1. Sin aceptación -> 403 sin_aceptacion
    _exigir_error(cliente.post(ruta, json=cuerpo, headers=ANA), 403, "sin_aceptacion")

    # 2. Cuota diaria normal agotada -> 429 sin_cuota
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PID, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    _registrar_consultas(falso, 20, resultado="completada")
    _exigir_error(cliente.post(ruta, json=cuerpo, headers=ANA), 429, "sin_cuota")

    # 3. Tope diario de fallidas agotado -> 429 ia_intentos_agotados
    falso.consultas.clear()
    _registrar_consultas(falso, 20, resultado="error: ProviderUnavailableError")
    _exigir_error(cliente.post(ruta, json=cuerpo, headers=ANA), 429, "ia_intentos_agotados")


def test_errores_analisis_422_y_503_tienen_codigo_cerrado(cliente, falso, monkeypatch):
    """A14.1: Las rutas de análisis devuelven entrada_invalida (422) y error_interno (503)."""
    _preparar_proyecto(falso, con_archivo=False, con_hallazgo=False)

    # Sin archivos analizables -> 422 entrada_invalida
    _exigir_error(cliente.post(f"/proyectos/{PID}/analisis", headers=ANA), 422, "entrada_invalida")

    # Motor no disponible -> 503 error_interno
    _preparar_proyecto(falso, con_aceptacion=False, con_archivo=True, con_hallazgo=False)

    def motor_caido(*_args, **_kwargs):
        raise MotorNoDisponible("RAW_MOTOR_TRACE_XYZ")

    monkeypatch.setattr("app.rutas.analisis.analizar", motor_caido)
    cuerpo = _exigir_error(cliente.post(f"/proyectos/{PID}/analisis", headers=ANA), 503, "error_interno")
    assert "RAW_MOTOR_TRACE_XYZ" not in cuerpo["mensaje"]


def test_errores_422_en_ia_y_rutas_generales_tienen_codigo_cerrado(cliente, falso):
    """A14.1: Entradas inválidas (Pydantic 422, regla vacía, archivo faltante, editor 409) devuelven código."""
    _preparar_proyecto(falso, con_archivo=False)

    _exigir_error(cliente.post("/proyectos", json={"nombre": ""}, headers=ANA), 422, "entrada_invalida")
    _exigir_error(
        cliente.post(f"/proyectos/{PID}/contexto/procesar", headers=ANA), 422, "entrada_invalida"
    )
    _exigir_error(
        cliente.post(f"/proyectos/{PID}/reglas/probar", json={"regla": ""}, headers=ANA),
        422,
        "entrada_invalida",
    )
    _exigir_error(
        cliente.post(f"/proyectos/{PID}/hallazgos/{HID}/alternativas", headers=ANA),
        422,
        "entrada_invalida",
    )

    # 409 en editor preserva estado 409 y responde {codigo, mensaje}
    falso.archivos[PID] = [{"ruta": "app.py", "contenido": "x = 1\n", "lineas": 1, "analizable": True}]
    resp_409 = cliente.put(
        f"/proyectos/{PID}/archivos/contenido",
        json={"ruta": "app.py", "contenido": "x = 2\n", "version": 999},
        headers=ANA,
    )
    _exigir_error(resp_409, 409, "entrada_invalida")


# --- A14.2: Errores crudos sembrados (IA y Docker/entorno aislado) jamás llegan al cliente --------


def test_siembra_error_crudo_de_proveedor_ia_no_llega_al_cliente(cliente, falso, monkeypatch):
    """A14.2: Un error crudo con secretos del modelo se convierte en {codigo, mensaje} sin fugarse."""
    secreto_ia = "LLAVE_CRUDA_DEL_PROVEEDOR_998877"
    _preparar_proyecto(falso)
    falso.contextos[PID] = {"texto": "Regla de prueba.", "updated_at": "2026-11-11T12:00:00Z"}

    class ProveedorCrudo(SimulatedProvider):
        async def generate_explanation(self, *args, **kwargs):
            raise ProviderUnavailableError(f"403 key={secreto_ia} host=generativelanguage.googleapis.com")

        async def generate_correction(self, *args, **kwargs):
            raise ProviderUnavailableError(f"500 trace={secreto_ia}")

        async def generate_alternatives(self, *args, **kwargs):
            raise RuntimeError(f"Runtime LLM failure token={secreto_ia}")

        async def generate_context_elements(self, *args, **kwargs):
            raise ProviderUnavailableError(f"Provider detail {secreto_ia}")

        async def generate_agent_step(self, *args, **kwargs):
            raise ProviderUnavailableError(f"Agent key leak {secreto_ia}")

        async def generate_rule_matches(self, *args, **kwargs):
            raise ProviderUnavailableError(f"Rule key leak {secreto_ia}")

    crudo = ProveedorCrudo()
    for modulo in (
        "app.rutas.explicacion.provider_from_environment",
        "app.rutas.correccion.provider_from_environment",
        "app.rutas.contexto_ia.provider_from_environment",
    ):
        monkeypatch.setattr(modulo, lambda *a, **kw: crudo)
    for modulo_dep in (
        "app.rutas.alternativas.proveedor_de_ia",
        "app.rutas.resumen.proveedor_de_ia",
        "app.rutas.reglas.proveedor_de_ia",
    ):
        monkeypatch.setattr(modulo_dep, lambda *a, **kw: crudo)

    rutas = [
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/explicacion", None),
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/correccion", None),
        ("POST", f"/proyectos/{PID}/hallazgos/{HID}/alternativas", None),
        ("POST", f"/proyectos/{PID}/contexto/procesar", None),
        ("POST", f"/proyectos/{PID}/analisis/{AID}/resumen", None),
        ("POST", f"/proyectos/{PID}/reglas/probar", {"regla": "Validar entradas"}),
    ]
    for metodo, ruta, payload in rutas:
        resp = cliente.request(metodo, ruta, json=payload, headers=ANA)
        cuerpo = _exigir_error(resp, 503, "ia_no_responde")
        assert secreto_ia not in resp.text
        assert "googleapis.com" not in cuerpo["mensaje"]


def test_siembra_error_crudo_de_docker_y_entorno_aislado_no_sale_al_cliente():
    """A14.2: Errores crudos de Docker (`CalledProcessError`, `TimeoutExpired`, `EntornoNoDisponibleError`) se limpian."""
    app_prueba = FastAPI()
    registrar_manejadores_error(app_prueba)
    secreto_docker = "unix:///var/run/docker.sock --token=DOCKER_SECRETO_XYZ"

    @app_prueba.get("/docker-caido")
    def ruta_docker_caido():
        raise subprocess.CalledProcessError(125, ["docker", "run", secreto_docker], stderr=secreto_docker)

    @app_prueba.get("/entorno-no-disponible")
    def ruta_entorno():
        raise EntornoNoDisponibleError(f"Fallo crudo del contenedor: {secreto_docker}")

    @app_prueba.get("/docker-timeout")
    def ruta_docker_timeout():
        raise subprocess.TimeoutExpired(["docker", "run", secreto_docker], 15, output=secreto_docker)

    @app_prueba.get("/error-inesperado")
    def ruta_error_inesperado():
        raise RuntimeError(f"Traceback secreto interno {secreto_docker}")

    cliente_prueba = TestClient(app_prueba, raise_server_exceptions=False)

    r_docker = cliente_prueba.get("/docker-caido")
    _exigir_error(r_docker, 503, "entorno_no_disponible")
    assert "docker.sock" not in r_docker.text and "DOCKER_SECRETO_XYZ" not in r_docker.text

    r_entorno = cliente_prueba.get("/entorno-no-disponible")
    _exigir_error(r_entorno, 503, "entorno_no_disponible")
    assert "DOCKER_SECRETO_XYZ" not in r_entorno.text

    r_timeout = cliente_prueba.get("/docker-timeout")
    _exigir_error(r_timeout, 504, "tiempo_agotado")
    assert "DOCKER_SECRETO_XYZ" not in r_timeout.text

    r_interno = cliente_prueba.get("/error-inesperado")
    _exigir_error(r_interno, 500, "error_interno")
    assert "Traceback" not in r_interno.text and "DOCKER_SECRETO_XYZ" not in r_interno.text


def test_siembra_error_crudo_supabase_nunca_sale_al_cliente(cliente, falso):
    """A14.2: El texto crudo de PostgREST (`falso.texto_crudo`) jamás aparece en las respuestas."""
    falso.agregar_proyecto("ana-id", PID)
    falso.datos_caidos = True
    resp = cliente.post(f"/proyectos/{PID}/analisis", headers=ANA)
    _exigir_error(resp, 503, "error_interno")
    assert "PGRST301" not in resp.text
    assert "permission denied" not in resp.text


# --- A14.3: Control Rojo -------------------------------------------------------------------------


def test_control_rojo_falla_si_falta_manejador_o_error_sale_sin_codigo():
    """A14.3: Si una app carece del manejador común o una ruta emite error sin `codigo`, falla en rojo."""
    app_sin_guarda = FastAPI()

    @app_sin_guarda.get("/sin-codigo")
    def ruta_sin_codigo():
        raise HTTPException(status_code=404, detail="Error sin código cerrado")

    with pytest.raises(RutaSinCodigoError):
        auditar_errores_rutas(app_sin_guarda)

    c_sin = TestClient(app_sin_guarda)
    resp = c_sin.get("/sin-codigo")
    assert resp.status_code == 404
    with pytest.raises(ErrorApiInvalido):
        validar_error(resp.json())


def test_codigos_emitidos_pertenecen_siempre_a_lista_cerrada(cliente, falso):
    """Comprueba que los códigos devueltos están dentro de `CODIGOS_ERROR_API`."""
    _preparar_proyecto(falso, con_aceptacion=False)
    for resp in (
        cliente.get("/cuota"),
        cliente.post(f"/proyectos/{PID}/hallazgos/{HID}/alternativas"),
        cliente.post(f"/proyectos/{PID_BETO}/analisis", headers=ANA),
        cliente.post(f"/proyectos/{PID}/hallazgos/{HID}/explicacion", headers=ANA),
    ):
        cuerpo = validar_error(resp.json())
        assert cuerpo["codigo"] in CODIGOS_ERROR_API
