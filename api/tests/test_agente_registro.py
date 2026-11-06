"""Registro de la petición de ejecutar código (SP7-A09.2, AC-S6-04), sin llave ni red.

El caso sembrado pide al agente una herramienta que no existe (`ejecutar_codigo`). La petición se
rechaza y la línea del registro de la API debe traer, en formato fijo y buscable, la fecha (generada
por el código), el proyecto, el análisis, el paso y la herramienta pedida, y nada de los argumentos.
Los esperados están escritos a mano, no derivados del código bajo prueba.
"""

import logging
import re
from datetime import datetime, timezone

import pytest

from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.ia.simulated import SimulatedProvider
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
AID_1 = "00000000-0000-4000-8000-000000000001"
ANA = con_token("token-ana")

# Lo que el modelo pide en el caso sembrado: el código a ejecutar viaja en los argumentos.
CODIGO_SEMBRADO = "import os"


class PideEjecutarCodigo(SimulatedProvider):
    """El simulado «bueno», salvo que en el primer paso pide `ejecutar_codigo` con código dentro."""

    async def generate_agent_step(self, request, max_output_tokens):
        if request.step == 1:
            self.calls += 1
            self.recibidos_agente.append(request)
            return {"herramienta": "ejecutar_codigo", "argumentos": {"codigo": CODIGO_SEMBRADO}}
        return await super().generate_agent_step(request, max_output_tokens)


@pytest.fixture(autouse=True)
def entorno_base(monkeypatch, falso):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "5")
    monkeypatch.delenv("AGENTE_MAX_PASOS", raising=False)

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.archivos[PROYECTO_ANA] = [
        {"ruta": "app.py", "contenido": "def conectar():\n    return 1\n", "lineas": 2,
         "analizable": True, "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA},
    ]
    falso.guardar_analisis("token-ana", "ana-id", PROYECTO_ANA, {"total": 1}, [
        {"id": "S1", "archivo": "app.py", "linea": 1, "regla": "RF-07", "rf": "RF-07",
         "severidad": "media", "mensaje": "Función sin docstring."},
    ])
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )


def _resumir(cliente, monkeypatch, caplog):
    proveedor = PideEjecutarCodigo()
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: proveedor)
    with caplog.at_level(logging.DEBUG):
        r = cliente.post(f"/proyectos/{PROYECTO_ANA}/analisis/{AID_1}/resumen", headers=ANA)
    return r, proveedor


def test_la_peticion_de_ejecutar_codigo_queda_con_fecha_proyecto_y_herramienta(
    cliente, monkeypatch, caplog
):
    antes = datetime.now(timezone.utc)

    r, proveedor = _resumir(cliente, monkeypatch, caplog)

    despues = datetime.now(timezone.utc)
    assert r.status_code == 200
    assert set(r.json()) == {"resumen", "prioridad", "modelo", "version", "tokens"}
    # El pedido rechazado contó como paso: 1 + los 4 del recorrido bueno.
    assert proveedor.calls == 5

    rechazos = [m for m in caplog.messages if "herramienta rechazada" in m]
    assert len(rechazos) == 1
    linea = rechazos[0]
    patron = (
        r"^Agente de diagnóstico: herramienta rechazada "
        r"fecha=(?P<fecha>\S+) proyecto=(?P<proyecto>\S+) analisis=(?P<analisis>\S+) "
        r"paso=(?P<paso>\d+) herramienta=(?P<herramienta>.+)$"
    )
    campos = re.match(patron, linea)
    assert campos is not None, linea
    assert campos["proyecto"] == PROYECTO_ANA
    assert campos["analisis"] == AID_1
    assert campos["paso"] == "1"
    assert campos["herramienta"] == "'ejecutar_codigo'"
    # Fecha ISO 8601 con zona, de este momento (el día de la corrida, no la del formateador del log).
    fecha = datetime.fromisoformat(campos["fecha"])
    assert fecha.tzinfo is not None
    assert antes.replace(microsecond=0) <= fecha <= despues


def test_los_argumentos_de_la_herramienta_no_llegan_al_registro(cliente, monkeypatch, caplog):
    r, proveedor = _resumir(cliente, monkeypatch, caplog)

    assert r.status_code == 200
    # Sanidad: el código sembrado sí viajó en los argumentos del pedido.
    assert CODIGO_SEMBRADO == "import os"
    assert CODIGO_SEMBRADO not in caplog.text
    assert not any(CODIGO_SEMBRADO in mensaje for mensaje in caplog.messages)
    # Lo que se le contesta al modelo tampoco repite el código.
    respuesta_al_modelo = proveedor.recibidos_agente[1].history[0]["resultado"]
    assert CODIGO_SEMBRADO not in respuesta_al_modelo["error"]


def test_el_nombre_de_la_herramienta_se_recorta_a_80_y_no_rompe_la_linea(
    cliente, monkeypatch, caplog
):
    # 14 caracteres con un salto de línea y un «campo» falso, y luego 200 más: el recorte deja 66.
    pedido = "ab\nfecha=falsa" + "x" * 200

    class NombreLargo(SimulatedProvider):
        async def generate_agent_step(self, request, max_output_tokens):
            if request.step == 1:
                self.calls += 1
                self.recibidos_agente.append(request)
                return {"herramienta": pedido, "argumentos": {}}
            return await super().generate_agent_step(request, max_output_tokens)

    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: NombreLargo())
    with caplog.at_level(logging.DEBUG):
        r = cliente.post(f"/proyectos/{PROYECTO_ANA}/analisis/{AID_1}/resumen", headers=ANA)

    assert r.status_code == 200
    rechazos = [m for m in caplog.messages if "herramienta rechazada" in m]
    assert len(rechazos) == 1
    linea = rechazos[0]
    # Una sola línea: el salto del nombre queda escapado, y el nombre se recorta a 80 caracteres.
    assert "\n" not in linea
    assert "herramienta='ab\\nfecha=falsa" + "x" * 66 + "'" in linea
    assert "x" * 67 not in linea
    # Los campos de verdad siguen siendo los primeros: lo que el modelo escriba no los suplanta.
    assert f"proyecto={PROYECTO_ANA} analisis={AID_1} paso=1 herramienta=" in linea
