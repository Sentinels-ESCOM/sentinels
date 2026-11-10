"""Pruebas sin red de `medir_alternativas.correr` (S030-P2): qué detiene la corrida y el tope.

El servicio de alternativas se sustituye por uno falso que sí pasa por el proveedor contado (así
cuenta las llamadas) y luego responde, lanza una falla de contrato o una falla del proveedor.

Correr: & "$env:USERPROFILE\\v312s029\\Scripts\\python.exe" -m pytest herramientas/sp07 -q
"""

import asyncio
import importlib.util
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "api"))

from app.esquemas_s7 import AlternativasInvalida  # noqa: E402
from app.ia.provider import ProviderUnavailableError  # noqa: E402

_spec = importlib.util.spec_from_file_location("medir_alternativas", AQUI / "medir_alternativas.py")
medir = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(medir)


class ProveedorFalso:
    name = "falso"
    model = "falso-v1"

    async def generate_alternatives(self, request, max_output_tokens):
        return {}


def _casos(n):
    return [
        {"id": f"c{i}", "archivo": "a.py", "linea": 1, "regla": "r", "severidad": "media",
         "funcion": "def f():\n    pass\n", "contenido": "def f():\n    pass\n",
         "inicio": 1, "fin": 2, "archivos": [], "titulo": f"c{i}", "conjunto": "A"}
        for i in range(1, n + 1)
    ]


def _servicio_falso(fallas):
    """`fallas[n]` = excepción que lanza el caso n (1-based) después de llamar al proveedor."""
    class Resultado:
        def __init__(self, i):
            self.respuesta = {"caso": i}

    class Servicio:
        def __init__(self, provider):
            self.provider = provider
            self.llamados = []

        async def propose_alternatives(self, solicitud, archivos, hallazgo):
            await self.provider.generate_alternatives(solicitud, 1)
            i = int(solicitud.finding_id[1:])
            self.llamados.append(i)
            if i in fallas:
                raise fallas[i]
            return Resultado(i)

    return Servicio


def _correr(monkeypatch, n, fallas):
    import app.ia.service_alternativas as servicio_real

    monkeypatch.setattr(servicio_real, "AlternativesService", _servicio_falso(fallas))
    proveedor = medir.ProveedorContado(ProveedorFalso())
    casos = _casos(n)
    asyncio.run(medir.correr(proveedor, casos))
    return proveedor, casos


def test_falla_de_contrato_no_detiene_la_corrida(monkeypatch):
    proveedor, casos = _correr(
        monkeypatch, 3, {2: AlternativasInvalida(["alternativas: [] should be non-empty"])}
    )
    assert proveedor.llamadas == 3  # el caso 3 sí se llamó
    assert "respuesta" in casos[0] and "respuesta" in casos[2]
    assert casos[1]["error"].startswith("sin respuesta válida:")


@pytest.mark.parametrize("falla", [
    ProviderUnavailableError("Gemini rechazó la solicitud (HTTP 503).", http_status=503),
    ProviderUnavailableError("Gemini rechazó la solicitud (HTTP 429).", http_status=429),
    TimeoutError(),
])
def test_falla_del_proveedor_detiene_la_corrida(monkeypatch, falla):
    proveedor, casos = _correr(monkeypatch, 3, {2: falla})
    assert proveedor.llamadas == 2  # el caso 3 NO se llamó
    assert "respuesta" not in casos[2]
    assert "no se corrió" in casos[2]["error"]


def test_con_siete_casos_se_hacen_seis_llamadas(monkeypatch):
    proveedor, casos = _correr(monkeypatch, 7, {})
    assert proveedor.llamadas == 6
    assert all("respuesta" in c for c in casos[:6])
    assert "respuesta" not in casos[6]
