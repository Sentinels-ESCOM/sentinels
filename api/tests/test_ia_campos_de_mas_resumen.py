"""S043-P7 (d): resumen y contexto procesado tampoco se tiran por un campo que el modelo inventa.

Archivo aparte para usar las fixtures de `test_agente_ruta.py` (su `entorno_base` es autouse). Esperados a mano.
"""

import asyncio

import pytest

from app.ia.contracts import ResponseValidationError
from app.ia.contexto import procesar_contexto
from app.ia.simulated import SimulatedProvider
from tests.test_agente_ruta import (  # noqa: F401 (entorno_base es autouse en ese módulo)
    ANA,
    H_ALTA,
    aceptar,
    entorno_base,
    ruta,
    usar,
)


class ProveedorAgente(SimulatedProvider):
    """Paso 1: pide listar_hallazgos. Paso 2: entrega el resumen que se le dé."""

    def __init__(self, resumen):
        super().__init__()
        self._resumen = resumen

    async def generate_agent_step(self, request, max_output_tokens):
        self.calls += 1
        if not request.history:
            return {"herramienta": "listar_hallazgos", "argumentos": {}}
        return dict(self._resumen)


def test_d_resumen_con_un_campo_de_mas_en_prioridad_responde_200(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, ProveedorAgente({
        "resumen": "Hay una contraseña escrita en el código.",
        "prioridad": [{"hallazgo_id": H_ALTA, "razon": "Es un secreto.", "gravedad": "alta"}],
    }))

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200, r.text
    assert r.json()["prioridad"] == [{"hallazgo_id": H_ALTA, "razon": "Es un secreto."}]
    assert "gravedad" not in r.text
    assert len(falso.consultas) == 1


def test_resumen_con_prioridad_sin_razon_sigue_rechazado(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, ProveedorAgente({
        "resumen": "Hay una contraseña escrita en el código.",
        "prioridad": [{"hallazgo_id": H_ALTA, "gravedad": "alta"}],
    }))

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert r.json()["codigo"] == "ia_no_responde"


# --- contexto procesado ------------------------------------------------------------------------


class ProveedorContexto(SimulatedProvider):
    def __init__(self, respuesta):
        super().__init__()
        self._respuesta = respuesta

    async def generate_context_elements(self, context_text, max_output_tokens):
        self.calls += 1
        return self._respuesta


TEXTO = "El cobro mínimo es de 10 pesos."


def test_d_contexto_con_campos_de_mas_arriba_y_en_un_elemento_se_acepta():
    proveedor = ProveedorContexto({
        "elementos": [{
            "id": "E1", "tipo": "regla_negocio", "texto": "Cobro mínimo de 10 pesos.",
            "frase_origen": "El cobro mínimo es de 10 pesos.", "importancia": "alta",
        }],
        "advertencias": [],
        "resumen_extra": "nadie lo pidió",
    })

    respuesta = asyncio.run(procesar_contexto(proveedor, TEXTO))

    assert [e.id for e in respuesta.elementos] == ["E1"]
    assert respuesta.elementos[0].to_mapping() == {
        "id": "E1", "tipo": "regla_negocio", "texto": "Cobro mínimo de 10 pesos.",
        "frase_origen": "El cobro mínimo es de 10 pesos.",
    }


def test_contexto_sin_frase_origen_sigue_rechazado():
    proveedor = ProveedorContexto({
        "elementos": [{"id": "E1", "tipo": "regla_negocio", "texto": "X", "importancia": "alta"}],
        "advertencias": [],
    })

    with pytest.raises(ResponseValidationError):
        asyncio.run(procesar_contexto(proveedor, TEXTO))
