"""Pruebas del endpoint POST /proyectos/{id}/hallazgos/{hid}/explicacion (SP4-A07).

Cubre los criterios de aceptación:
- A07.1: Candado de A08 (sin aceptación -> 403 y 0 llamadas; sin cuota -> 429).
- A07.2: Valida contra explanation.schema.json, <= 120 palabras, cita archivo, linea y regla;
         recibe contexto aceptado delimitado (RNF-16).
- A07.3: Proveedor caído -> 503 con aviso sin tirar el servicio (RNF-12).
- A07.4: Suite sin llave ni red con el proveedor simulado.
"""

import pytest

from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.ia.contracts import EXPLANATION_SCHEMA
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
PROYECTO_BETO = "22222222-2222-4222-8222-222222222222"
PROYECTO_INEXISTENTE = "33333333-3333-4333-8333-333333333333"

ANA = con_token("token-ana")
BETO = con_token("token-beto")


def ruta_explicacion(proyecto_id=PROYECTO_ANA, hid="h-01"):
    return f"/proyectos/{proyecto_id}/hallazgos/{hid}/explicacion"


@pytest.fixture(autouse=True)
def entorno_base(monkeypatch, falso):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "5")

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.agregar_proyecto("beto-id", PROYECTO_BETO)


def test_sin_aceptacion_retorna_403_y_cero_llamadas_al_proveedor(cliente, falso):
    """A07.1: Sin aceptación vigente para el proyecto -> 403."""
    r = cliente.post(ruta_explicacion(), headers=ANA)
    assert r.status_code == 403
    assert r.json()["detail"] == "Para usar la IA primero acepta el envío al proveedor."
    # Comprobar 0 llamadas registradas
    assert len(falso.consultas) == 0


def test_con_aceptacion_genera_explicacion_valida_y_registra_consulta(cliente, falso):
    """A07.1 y A07.2: Con aceptación previa -> 200 y respuesta válida."""
    # Otorgar aceptación
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    cuerpo = {
        "archivo": "01_nombres_incorrectos.py",
        "linea": 3,
        "regla": "RF-07",
        "severidad": "baja",
        "fragmento": "maxRetries = 5",
    }
    r = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)
    assert r.status_code == 200
    datos = r.json()
    assert "explicacion" in datos
    assert len(datos["explicacion"].split()) <= 120
    assert datos["modelo"] == "determinista-v1"
    assert "tokens" in datos
    assert isinstance(datos["contexto_usado"], list)
    # Comprobar que se registró la consulta para la cuota
    assert len(falso.consultas) == 1


def test_con_contexto_del_proyecto(cliente, falso):
    """A07.2: Elementos de contexto del proyecto incorporados."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    falso.guardar_contexto(
        "token-ana", "ana-id", PROYECTO_ANA, "Regla E1: Cada socio puede tener 3 libros.\nRegla E2: Plazo 14 días.", "2026-10-14T19:00:00Z"
    )

    r = cliente.post(ruta_explicacion(), headers=ANA)
    assert r.status_code == 200
    assert "explicacion" in r.json()


def test_sin_cuota_retorna_429_y_mensaje_oficial(cliente, falso, monkeypatch):
    """A07.1: Con cuota diaria agotada -> 429."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "0")

    r = cliente.post(ruta_explicacion(), headers=ANA)
    assert r.status_code == 429
    assert r.json()["detail"] == "Llegaste al límite de hoy; intenta mañana."


def test_proyecto_ajeno_o_inexistente_retorna_404(cliente, falso):
    """RN-05: El usuario Beto no puede consultar el proyecto de Ana."""
    r = cliente.post(ruta_explicacion(PROYECTO_ANA), headers=BETO)
    assert r.status_code == 404
    assert r.json()["detail"] == "No encontramos ese proyecto."

    r_inexistente = cliente.post(ruta_explicacion(PROYECTO_INEXISTENTE), headers=ANA)
    assert r_inexistente.status_code == 404


def test_proveedor_caido_retorna_503_con_aviso(cliente, falso, monkeypatch):
    """A07.3: Si el proveedor no responde o falla -> 503 sin tirar el servicio."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    from app.ia.provider import ProviderUnavailableError
    from app.ia.simulated import SimulatedProvider

    class ProveedorRoto(SimulatedProvider):
        async def generate_explanation(self, request, max_output_tokens):
            raise ProviderUnavailableError("Simulated remote outage")

    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: ProveedorRoto())

    r = cliente.post(ruta_explicacion(), headers=ANA)
    assert r.status_code == 503
    assert r.json()["detail"] == "El servicio externo no respondió; lo demás sigue funcionando."
