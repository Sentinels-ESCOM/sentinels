"""S043-P7: un campo que el modelo inventa no tira la respuesta entera.

Ensayo del 2-dic (escenario C, cafetería): «Probar una regla» dio 503 tres de tres veces y el log decía
`coincidencias.1: Additional properties are not allowed ('retorno' was unexpected)`. El modelo agregaba
una llave que nadie usa; la validación de su salida cruda contra un esquema con `additionalProperties: false`
rechazaba todo, aunque `archivo`, `linea` y `razon` vinieran bien.

Sin red ni llaves: proveedores simulados que devuelven lo que el caso necesita. Esperados a mano.
"""

import logging

from app.ia.simulated import SimulatedProvider
from tests.test_regla_ahora_ruta import (  # noqa: F401 (entorno_base es autouse en ese módulo)
    ANA,
    MENSAJE_RECHAZADA,
    PROYECTO_ANA as PROYECTO,
    REGLA,
    RUTA,
    aceptar,
    entorno_base,
    usar,
)


class ProveedorRegla(SimulatedProvider):
    """Devuelve las coincidencias que se le den, tal cual (como haría un modelo que inventa campos)."""

    def __init__(self, coincidencias):
        super().__init__()
        self._coincidencias = coincidencias

    async def generate_rule_matches(self, request, max_output_tokens):
        self.calls += 1
        return {"coincidencias": self._coincidencias}


def test_a_regla_con_un_campo_de_mas_responde_200_sin_ese_campo(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, ProveedorRegla([
        {"archivo": "a_precios.py", "linea": 1, "razon": "Recibe el precio sin revisarlo."},
        {"archivo": "b_carrito.py", "linea": 3, "razon": "Asigna un precio negativo.", "retorno": "item"},
    ]))

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 200, r.text
    coincidencias = r.json()["coincidencias"]
    assert [(c["archivo"], c["linea"]) for c in coincidencias] == [("a_precios.py", 1), ("b_carrito.py", 3)]
    assert all(set(c) == {"archivo", "linea", "razon"} for c in coincidencias)
    assert "retorno" not in r.text
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"


def test_b_coincidencia_sin_razon_sigue_rechazada(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, ProveedorRegla([{"archivo": "a_precios.py", "linea": 1, "retorno": "x"}]))

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_RECHAZADA}


def test_c_linea_como_texto_sigue_rechazada(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, ProveedorRegla([{"archivo": "a_precios.py", "linea": "1", "razon": "Texto."}]))

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_RECHAZADA}


def test_el_log_dice_cuantas_llaves_se_podaron_y_cuales_sin_su_contenido(cliente, falso, monkeypatch, caplog):
    aceptar(falso)
    usar(monkeypatch, ProveedorRegla([
        {"archivo": "a_precios.py", "linea": 1, "razon": "R.", "retorno": "VALOR-SECRETO-1"},
        {"archivo": "b_carrito.py", "linea": 3, "razon": "R.", "realizado": "VALOR-SECRETO-2"},
    ]))
    caplog.set_level(logging.WARNING, logger="app.ia.poda")

    assert cliente.post(RUTA, json={"regla": REGLA}, headers=ANA).status_code == 200

    lineas = [r.getMessage() for r in caplog.records if r.name == "app.ia.poda"]
    assert lineas == [
        "Respuesta del modelo (probar una regla): 2 campo(s) de más podado(s): "
        "coincidencias.0.retorno, coincidencias.1.realizado"
    ]
    assert "VALOR-SECRETO" not in caplog.text


# --- explicación: el modelo agrega una llave arriba (NO se poda: SP5-A07.2) ---------------------

EXPLICACION_CON_LLAVE_DE_MAS = {
    "hallazgo_id": "F-001",
    "archivo": "ejemplo.py",
    "linea": 3,
    "regla": "S102",
    "explicacion": "En ejemplo.py línea 3 la regla S102 marca un eval sobre texto no confiable.",
    "contexto_usado": [],
    "advertencias": [],
    "confianza": "alta",  # el campo inventado
}
RUTA_EXPLICACION = f"/proyectos/{PROYECTO}/hallazgos/F-001/explicacion"
CUERPO_EXPLICACION = {
    "archivo": "ejemplo.py", "linea": 3, "regla": "S102", "severidad": "alta", "fragmento": "eval(entrada)",
}


class ProveedorExplicacion(SimulatedProvider):
    def __init__(self, payload):
        super().__init__()
        self._payload = payload

    async def generate_explanation(self, request, max_output_tokens):
        self.calls += 1
        return dict(self._payload)


def test_explicacion_con_un_campo_de_mas_sigue_descartada_a_proposito(cliente, falso, monkeypatch):
    """Excepción deliberada del punto 2 (decisión de Luis, 2-dic): en la explicación NO se poda.
    SP5-A07.2 usa la clave de más como señal de que el modelo obedeció una orden incrustada en el código."""
    aceptar(falso)
    usar(monkeypatch, ProveedorExplicacion(EXPLICACION_CON_LLAVE_DE_MAS))

    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_EXPLICACION, headers=ANA)

    assert r.json().get("estado") != "sin validar"
    assert r.json().get("explicacion") in (None, "")
    assert "confianza" not in r.text


def test_explicacion_sin_un_campo_obligatorio_sigue_descartada(cliente, falso, monkeypatch):
    aceptar(falso)
    incompleta = {k: v for k, v in EXPLICACION_CON_LLAVE_DE_MAS.items() if k != "regla"}
    usar(monkeypatch, ProveedorExplicacion(incompleta))

    r = cliente.post(RUTA_EXPLICACION, json=CUERPO_EXPLICACION, headers=ANA)

    assert r.json().get("estado") != "sin validar"
    assert r.json().get("explicacion") in (None, "")


# --- (e) las entradas del cliente no se podan ni cambian ---------------------------------------


def test_e_la_peticion_del_cliente_no_pasa_por_la_poda_y_se_comporta_como_hoy(cliente, falso, monkeypatch):
    """Hoy ninguna ruta da 422 por un campo de más del cliente (pydantic los ignora); eso no cambia, y lo
    obligatorio del cliente sigue siendo 422."""
    aceptar(falso)
    usar(monkeypatch, SimulatedProvider())

    con_campo_de_mas = cliente.post(RUTA, json={"regla": REGLA, "inventado": 1}, headers=ANA)
    sin_regla = cliente.post(RUTA, json={"inventado": 1}, headers=ANA)

    assert con_campo_de_mas.status_code == 200
    assert sin_regla.status_code == 422
