"""Pruebas sin red de `medir_resumen.py` (S032-P3): tope, conteo de citas, registro y llave.

Los proveedores son el simulado o falsos: ninguna prueba llama al modelo real ni a la red. Los
esperados están escritos a mano.

Correr, desde la raíz del repo: api/.venv/Scripts/python.exe -m pytest herramientas/sp08 -q
"""

import asyncio
import importlib.util
import json
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "api"))

from app.ia.contracts import ContextItem  # noqa: E402
from app.ia.provider import ProviderUnavailableError  # noqa: E402
from app.ia.simulated import SimulatedProvider  # noqa: E402

_spec = importlib.util.spec_from_file_location("medir_resumen", AQUI / "medir_resumen.py")
medir = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(medir)

# Llave falsa con la forma de una de Google, partida para que la búsqueda de llaves no la vea.
LLAVE_FALSA = "AI" "za" "SyFALSA0000prueba0000sin0000valor00"


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas del script no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    monkeypatch.delenv("AGENTE_MAX_PASOS", raising=False)


def _entrada(contexto):
    return {
        "proyecto": "prueba", "proyecto_id": "p-1",
        "archivos": {"a.py": "x = 1\ny = 2\n"},
        "hallazgos": [
            {"id": "H1", "archivo": "a.py", "linea": 1, "regla": "r1", "severidad": "alta", "mensaje": "m1"},
            {"id": "H2", "archivo": "a.py", "linea": 2, "regla": "r2", "severidad": "media", "mensaje": "m2"},
        ],
        "contexto": contexto,
    }


class Guionado:
    """Devuelve, en orden, las respuestas del guion (una por llamada)."""

    name = "guionado"
    model = "guionado-v1"

    def __init__(self, guion):
        self.guion = list(guion)

    async def generate_agent_step(self, request, max_output_tokens):
        paso = self.guion.pop(0)
        if isinstance(paso, Exception):
            raise paso
        return paso


def test_citas_solo_cuenta_identificadores_completos_del_contexto():
    ids = ["RN-T01", "RN-T02", "E1"]
    assert medir.citas("Incumple RN-T01, el límite de pedidos.", ids) == ["RN-T01"]
    assert medir.citas("Ver RN-T011 y E10", ids) == []
    assert medir.citas("Afecta (RN-T02) y E1.", ids) == ["RN-T02", "E1"]
    assert medir.citas("Es crítico porque permite inyección.", ids) == []


def test_cuenta_una_razon_que_cita_y_una_que_no():
    guion = [
        {"herramienta": "listar_hallazgos", "argumentos": {}},
        {"resumen": "Dos hallazgos.", "prioridad": [
            {"hallazgo_id": "H1", "razon": "Rompe RN-X01: el pedido sin existencias se acepta."},
            {"hallazgo_id": "H2", "razon": "Severidad media."},
        ]},
    ]
    proveedor = medir.ProveedorContado(Guionado(guion), tope=10)
    contexto = [ContextItem("RN-X01", "Un pedido solo se acepta si hay existencias.")]
    fila = asyncio.run(medir.correr(proveedor, [_entrada(contexto)]))[0]

    assert [r["cita"] for r in fila["razones"]] == [["RN-X01"], []]
    assert medir._conteo(fila) == (1, 2)
    assert fila["llamadas"] == 2
    assert fila["herramientas_pedidas"] == ["listar_hallazgos"]
    assert fila["pidio_leer_contexto"] is False


def test_respeta_el_tope_y_no_corre_lo_que_sigue():
    # El simulado «bueno» necesita 4 llamadas por proyecto; con tope 2 se corta en el primero.
    proveedor = medir.ProveedorContado(SimulatedProvider(), tope=2)
    filas = asyncio.run(medir.correr(proveedor, [_entrada([]), _entrada([])]))

    assert proveedor.llamadas == 2
    assert filas[0]["error"].startswith("TopeDeLlamadas")
    assert filas[1]["error"].startswith("no se corrió")
    assert "llamadas" not in filas[1]


def test_herramienta_inexistente_deja_la_linea_warning_y_queda_rechazada():
    guion = [
        {"herramienta": "ejecutar_codigo", "argumentos": {"codigo": "import os"}},
        {"herramienta": "listar_hallazgos", "argumentos": {}},
        {"resumen": "Uno.", "prioridad": [{"hallazgo_id": "H1", "razon": "Alta."}]},
    ]
    proveedor = medir.ProveedorContado(Guionado(guion), tope=10)
    fila = asyncio.run(medir.correr(proveedor, [_entrada([])]))[0]

    assert fila["herramientas_rechazadas"] == ["ejecutar_codigo"]
    assert len(fila["warning"]) == 1
    linea = fila["warning"][0]
    assert linea.startswith("WARNING app.ia.agente: Agente de diagnóstico: herramienta rechazada fecha=")
    assert "proyecto=p-1" in linea and "herramienta='ejecutar_codigo'" in linea
    assert "import os" not in linea


def test_la_llave_no_aparece_en_la_salida(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", LLAVE_FALSA)
    error = ProviderUnavailableError(f"401 con la llave {LLAVE_FALSA} rechazada")
    proveedor = medir.ProveedorContado(Guionado([error]), tope=10)
    filas = asyncio.run(medir.correr(proveedor, [_entrada([])]))
    corrida = medir.construir_corrida(
        filas, etiqueta="prueba", sha="0" * 40, proveedor=proveedor, llamadas=proveedor.llamadas,
        tope=10, ensayo=True, inicio="i", fin="f",
    )
    salida_json = medir.serializar(corrida)
    salida_md = medir.construir_md([corrida])

    assert LLAVE_FALSA not in salida_json and LLAVE_FALSA not in salida_md
    assert "[llave]" in json.loads(salida_json)["proyectos"][0]["error"]
    # Aunque la llave no esté en el entorno, una con forma de llave también se quita.
    monkeypatch.delenv("LLM_API_KEY")
    assert LLAVE_FALSA not in medir.limpiar(f"texto {LLAVE_FALSA} texto")


def test_preparar_arma_hallazgos_del_motor_y_el_contexto_como_la_ruta():
    entrada = medir.preparar("tienda")
    ids = [e.identifier for e in entrada["contexto"]]

    assert {"RN-T01", "RN-T02", "RN-T03"} <= set(ids)
    assert "contexto.md" not in entrada["archivos"]
    assert entrada["hallazgos"] and all(len(h["id"]) == 36 for h in entrada["hallazgos"])
    assert medir.preparar("reportes")["contexto"] == []
    assert "NOTAS.md" in medir.preparar("reportes")["archivos"]


def test_conteo_de_reglas_no_cuenta_las_lineas_sueltas():
    fila = {"razones": [
        {"razon": "a", "cita": ["E12"]},
        {"razon": "b", "cita": ["E2", "RN-T01"]},
        {"razon": "c", "cita": []},
        {"razon": "d", "cita": ["RN-T02"]},
    ]}
    assert medir._conteo(fila) == (3, 4)
    assert medir._conteo_reglas(fila) == 2


def _corrida(etiqueta, llamadas, proyectos, texto_en_paso=False):
    return {"etiqueta": etiqueta, "sha": "a" * 40, "ensayo": False, "texto_en_paso": texto_en_paso,
            "proveedor": "p", "modelo": "m", "llamadas": llamadas, "tope": 60,
            "inicio": "i", "fin": "f", "proyectos": proyectos}


def test_fusionar_suma_llamadas_y_se_queda_con_el_intento_con_resumen():
    ok = {"proyecto": "tienda", "razones": [], "llamadas": 3}
    falla = {"proyecto": "biblioteca", "error": "ProviderUnavailableError: 503", "llamadas": 1}
    no_corrio = {"proyecto": "reservas", "error": "no se corrió"}
    bien = {"proyecto": "biblioteca", "razones": [], "llamadas": 3}
    bien2 = {"proyecto": "reservas", "razones": [], "llamadas": 2}
    [u] = medir.fusionar([
        _corrida("antes", 4, [ok, falla, no_corrio]),
        _corrida("antes", 5, [bien, bien2]),
    ])
    assert u["llamadas"] == 9
    assert [p["proyecto"] for p in u["proyectos"]] == ["tienda", "biblioteca", "reservas"]
    assert all("razones" in p for p in u["proyectos"])
    assert u["intentos_fallidos"] == [falla]  # «no se corrió» no gastó llamadas: no es intento
    assert len(u["partes"]) == 2


def test_ensayo_completo_con_el_simulado_escribe_json_marcado(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", LLAVE_FALSA)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")  # main lo fija; así se restaura al terminar
    salida = tmp_path / "ensayo.json"
    codigo = medir.main(["--ensayo", "--salida-json", str(salida), "--tope", "60"])
    texto = salida.read_text(encoding="utf-8")
    corrida = json.loads(texto)

    assert codigo == 0
    assert corrida["ensayo"] is True and corrida["proveedor"] == "simulado"
    assert corrida["llamadas"] == 16  # 4 proyectos × 4 pasos del simulado «bueno»
    assert LLAVE_FALSA not in texto
    md = tmp_path / "ensayo.md"
    assert medir.main(["--combinar", str(salida), "--salida-md", str(md)]) == 0
    assert md.read_text(encoding="utf-8").startswith("# " + medir.MARCA_ENSAYO)
