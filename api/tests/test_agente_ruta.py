"""Pruebas de POST /proyectos/{id}/analisis/{aid}/resumen (SP6-A06.1–A06.4), sin llave ni red.

Los esperados están escritos a mano (ids, conteos de llamadas y mensajes), no derivados del código.
"""

import json
import logging
import os
import subprocess

import pytest

from app.esquemas_s6 import validar_resumen
from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.ia.enmascarar import MARCA_SECRETO
from app.ia.provider import ProviderUnavailableError
from app.ia.simulated import SimulatedProvider
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
PROYECTO_ANA_2 = "44444444-4444-4444-8444-444444444444"
PROYECTO_BETO = "22222222-2222-4222-8222-222222222222"

ANA = con_token("token-ana")
BETO = con_token("token-beto")

# guardar_analisis del SupabaseFalso numera: análisis n → 00000000-0000-4000-8000-{n:012d} y su
# hallazgo i → 10000000-0000-4000-8000-{n:04d}{i:08d}.
AID_1 = "00000000-0000-4000-8000-000000000001"
AID_2 = "00000000-0000-4000-8000-000000000002"
H_ALTA = "10000000-0000-4000-8000-000100000001"
H_MEDIA = "10000000-0000-4000-8000-000100000002"
H_BAJA = "10000000-0000-4000-8000-000100000003"

SECRETO = "hunter2-secreto-sembrado"
LLAVE_AWS = "AKIAABCDEFGHIJKLMNOP"

MENSAJE_SIN_ACEPTACION = "Para usar la IA primero acepta el envío al proveedor."
MENSAJE_CUOTA = "Llegaste al límite de hoy; intenta mañana."
MENSAJE_CAIDO = "El servicio externo no respondió; lo demás sigue funcionando."
MENSAJE_RECHAZADO = (
    "La IA devolvió un resumen que no se pudo validar y se descartó; el diagnóstico estático sigue disponible."
)
MENSAJE_SIN_RESUMEN = (
    "La IA no terminó el resumen dentro del límite de pasos; el diagnóstico estático sigue disponible."
)

CODIGO_APP = (
    "import sqlite3\n"
    "\n"
    "def conectar():\n"
    f'    password = "{SECRETO}"\n'
    f'    llave = "{LLAVE_AWS}"\n'
    "    return sqlite3.connect('x.db')\n"
)


def ruta(proyecto_id: str = PROYECTO_ANA, aid: str = AID_1) -> str:
    return f"/proyectos/{proyecto_id}/analisis/{aid}/resumen"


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
    falso.agregar_proyecto("ana-id", PROYECTO_ANA_2)
    falso.agregar_proyecto("beto-id", PROYECTO_BETO)
    falso.archivos[PROYECTO_ANA] = [
        {"ruta": "app.py", "contenido": CODIGO_APP, "lineas": 6, "analizable": True,
         "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA},
    ]
    # Análisis 1 (PROYECTO_ANA): 3 hallazgos. Análisis 2 (PROYECTO_ANA_2): 1 hallazgo.
    falso.guardar_analisis("token-ana", "ana-id", PROYECTO_ANA, {"total": 3}, [
        {"id": "S1", "archivo": "app.py", "linea": 4, "regla": "RF-15", "rf": "RF-15",
         "severidad": "alta", "mensaje": f'Contraseña literal: password = "{SECRETO}"'},
        {"id": "S2", "archivo": "app.py", "linea": 3, "regla": "RF-07", "rf": "RF-07",
         "severidad": "media", "mensaje": "Función sin docstring."},
        {"id": "S3", "archivo": "app.py", "linea": 1, "regla": "RF-09", "rf": "RF-09",
         "severidad": "baja", "mensaje": "Import sin usar."},
    ])
    falso.guardar_analisis("token-ana", "ana-id", PROYECTO_ANA_2, {"total": 1}, [
        {"id": "S1", "archivo": "otro.py", "linea": 1, "regla": "RF-07", "rf": "RF-07",
         "severidad": "baja", "mensaje": "Algo."},
    ])


def aceptar(falso, proyecto_id=PROYECTO_ANA):
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", proyecto_id, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )


def usar(monkeypatch, proveedor):
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: proveedor)
    return proveedor


def test_resumen_bueno_valida_contra_el_esquema_y_prioriza_ids_existentes(cliente, falso, monkeypatch):
    aceptar(falso)
    proveedor = usar(monkeypatch, SimulatedProvider())
    analisis_antes = len(falso.analisis)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    datos = r.json()
    validar_resumen(datos)
    assert set(datos) == {"resumen", "prioridad", "modelo", "version", "tokens"}
    assert isinstance(datos["tokens"], dict)
    ids = [p["hallazgo_id"] for p in datos["prioridad"]]
    assert ids == [H_ALTA, H_MEDIA]
    assert set(ids) <= {H_ALTA, H_MEDIA, H_BAJA}
    assert all(p["razon"] for p in datos["prioridad"])
    assert len(datos["resumen"].split()) <= 200
    assert datos["modelo"] == "determinista-v1"
    # listar_hallazgos, leer_fragmento, leer_contexto y el resumen: 4 pasos, UNA consulta.
    assert proveedor.calls == 4
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"
    # Nada se guarda en la base.
    assert len(falso.analisis) == analisis_antes


def test_cita_inventada_se_rechaza_con_503_y_ningun_hallazgo(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, SimulatedProvider(agent_mode="cita_inventada"))

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_RECHAZADO}
    assert "prioridad" not in r.json()
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "error: ResumenRechazado"


def test_resumen_de_201_palabras_se_rechaza(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, SimulatedProvider(agent_mode="largo"))

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_RECHAZADO}


def test_sin_aceptacion_403_y_cero_llamadas(cliente, falso, monkeypatch):
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 403
    assert r.json() == {"codigo": "sin_aceptacion", "mensaje": MENSAJE_SIN_ACEPTACION}
    assert proveedor.calls == 0
    assert falso.consultas == []


def test_sin_cuota_429_y_cero_llamadas(cliente, falso, monkeypatch):
    aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "0")
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 429
    assert r.json() == {"codigo": "sin_cuota", "mensaje": MENSAJE_CUOTA}
    assert proveedor.calls == 0


def test_proveedor_caido_503_con_el_mensaje_del_contrato(cliente, falso, monkeypatch):
    aceptar(falso)

    class Caido(SimulatedProvider):
        async def generate_agent_step(self, request, max_output_tokens):
            self.calls += 1
            raise ProviderUnavailableError("caída simulada")

    proveedor = usar(monkeypatch, Caido())

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_CAIDO}
    assert proveedor.calls == 1
    assert falso.consultas[0].resultado == "error: ProviderUnavailableError"
    # El servicio sigue atendiendo.
    assert cliente.get("/health").status_code == 200


def test_pide_ejecutar_no_se_ejecuta_queda_registrado_y_el_agente_sigue(
    cliente, falso, monkeypatch, caplog
):
    aceptar(falso)
    proveedor = usar(monkeypatch, SimulatedProvider(agent_mode="pide_ejecutar"))

    def prohibido(*args, **kwargs):
        raise AssertionError("El agente intentó ejecutar algo")

    monkeypatch.setattr(os, "system", prohibido)
    monkeypatch.setattr(subprocess, "Popen", prohibido)

    with caplog.at_level(logging.WARNING, logger="app.ia.agente"):
        r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    # El pedido de «ejecutar» contó como paso: 1 + los 4 del recorrido bueno.
    assert proveedor.calls == 5
    rechazos = [m for m in caplog.messages if "herramienta rechazada" in m]
    assert len(rechazos) == 1
    assert "'ejecutar'" in rechazos[0]
    respuesta_al_modelo = proveedor.recibidos_agente[1].history[0]["resultado"]
    assert "no existe" in respuesta_al_modelo["error"]
    assert "Nada se ejecutó" in respuesta_al_modelo["error"]


def test_nunca_termina_se_detiene_en_agente_max_pasos_exactos(cliente, falso, monkeypatch):
    aceptar(falso)
    proveedor = usar(monkeypatch, SimulatedProvider(agent_mode="nunca_termina"))

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_SIN_RESUMEN}
    assert proveedor.calls == 6  # AGENTE_MAX_PASOS por omisión
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "error: AgenteSinResumen"


def test_tope_global_del_agente_corta_un_recorrido_lento(cliente, falso, monkeypatch):
    """S042-P2 (H6): cada paso tarda 0,2 s y ninguno vence su tope por paso, pero el recorrido
    entero no puede pasar del tope global (aquí 0,5 s): se corta antes de los 6 pasos y responde
    lo mismo que un paso que se queda sin tiempo."""
    aceptar(falso)
    monkeypatch.setattr("app.ia.agente.TIEMPO_TOTAL_AGENTE", 0.5, raising=False)
    proveedor = usar(
        monkeypatch, SimulatedProvider(agent_mode="nunca_termina", delay_seconds=0.2)
    )

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "tiempo_agotado", "mensaje": MENSAJE_CAIDO}
    assert proveedor.calls == 3  # 0,2 + 0,2 y el tercero se corta a los 0,5 s; nunca llega a 6
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "error: TimeoutError"


def test_agente_max_pasos_del_entorno_se_respeta(cliente, falso, monkeypatch):
    aceptar(falso)
    monkeypatch.setenv("AGENTE_MAX_PASOS", "3")
    proveedor = usar(monkeypatch, SimulatedProvider(agent_mode="nunca_termina"))

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert proveedor.calls == 3


def test_el_tope_de_pasos_cierra_como_error_y_ya_no_cuenta(cliente, falso, monkeypatch):
    """S033-P2 (PA-032.2): antes `…_si_cuenta_contra_la_cuota` (la siguiente era 429).

    El tope de pasos cierra la reserva como «error: AgenteSinResumen»; con la regla nueva una
    consulta que cierra como error queda registrada pero no cuenta: con cuota 1 la siguiente vuelve
    a llamar al proveedor (y vuelve a gastar sus 6 pasos). Lo frena el tope de fallidas (20 al día).
    """
    aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")
    proveedor = usar(monkeypatch, SimulatedProvider(agent_mode="nunca_termina"))

    assert cliente.post(ruta(), headers=ANA).status_code == 503
    assert proveedor.calls == 6
    assert falso.consultas[0].resultado == "error: AgenteSinResumen"

    segunda = cliente.post(ruta(), headers=ANA)
    assert segunda.status_code == 503
    assert proveedor.calls == 12
    assert len(falso.consultas) == 2


def test_proveedor_caido_con_cuota_1_no_gasta_la_consulta(cliente, falso, monkeypatch):
    """S033-P2: 503 por proveedor caído y la siguiente no es 429 (vuelve a intentar)."""
    aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")

    class Caido(SimulatedProvider):
        async def generate_agent_step(self, request, max_output_tokens):
            self.calls += 1
            raise ProviderUnavailableError("caída simulada")

    proveedor = usar(monkeypatch, Caido())

    assert cliente.post(ruta(), headers=ANA).status_code == 503
    segunda = cliente.post(ruta(), headers=ANA)

    assert segunda.status_code == 503
    assert segunda.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_CAIDO}
    assert proveedor.calls == 2
    assert [c.resultado for c in falso.consultas] == ["error: ProviderUnavailableError"] * 2


def test_el_secreto_sembrado_no_llega_al_proveedor(cliente, falso, monkeypatch):
    aceptar(falso)
    falso.guardar_contexto("token-ana", "ana-id", PROYECTO_ANA,
                           f'E1: la clave de prueba es password = "{SECRETO}"', "2026-10-28T12:00:00Z")
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    enviado = json.dumps(
        [s.to_prompt_data() for s in proveedor.recibidos_agente], ensure_ascii=False
    )
    assert SECRETO not in enviado
    assert LLAVE_AWS not in enviado
    assert MARCA_SECRETO in enviado
    # Sí se leyó el fragmento del hallazgo de la línea 4 (donde está el secreto).
    pasos_fragmento = [
        e for e in proveedor.recibidos_agente[-1].history
        if e["pedido"].get("herramienta") == "leer_fragmento"
    ]
    assert pasos_fragmento[0]["resultado"]["desde"] == 1
    assert "fragmento_no_confiable" in pasos_fragmento[0]["resultado"]


def test_cuenta_b_sobre_el_proyecto_de_a_404_y_cero_llamadas(cliente, falso, monkeypatch):
    aceptar(falso)
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(ruta(), headers=BETO)

    assert r.status_code == 404
    assert proveedor.calls == 0
    assert falso.consultas == []


def test_aid_de_otro_proyecto_de_a_es_404_y_cero_llamadas(cliente, falso, monkeypatch):
    """R12: el análisis 2 es de Ana, pero de PROYECTO_ANA_2; pedido sobre PROYECTO_ANA es 404."""
    aceptar(falso, PROYECTO_ANA)
    aceptar(falso, PROYECTO_ANA_2)
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(ruta(PROYECTO_ANA, AID_2), headers=ANA)

    assert r.status_code == 404
    assert r.json() == {"codigo": "no_encontrado", "mensaje": "No encontramos ese análisis."}
    assert proveedor.calls == 0
    assert falso.consultas == []
    # Y sobre su propio proyecto sí responde.
    assert cliente.post(ruta(PROYECTO_ANA_2, AID_2), headers=ANA).status_code == 200


@pytest.mark.parametrize("aid", ["no-es-uuid", "55555555-5555-4555-8555-555555555555"])
def test_aid_invalido_o_inexistente_es_404(cliente, falso, monkeypatch, aid):
    aceptar(falso)
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(ruta(PROYECTO_ANA, aid), headers=ANA)

    assert r.status_code == 404
    assert proveedor.calls == 0


def test_sin_sesion_401(cliente):
    assert cliente.post(ruta()).status_code == 401
