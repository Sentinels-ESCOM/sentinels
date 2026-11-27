"""SP9-A04 (RF-28): administración de la cuota de IA, las reglas activas y el proveedor del modelo.

Dos cuentas: Ana es administradora y Beto no. El Supabase simulado aplica la misma RLS que la
migración 20261121120000_sp9_a04_administracion.sql (Beto no ve ni escribe la configuración). Los
esperados están escritos a mano antes de correr (R5).
"""

import pytest

from app import configuracion
from app.ia.simulated import SimulatedProvider
from app.rutas.contexto_ia import proveedor_de_ia
from tests.conftest import con_token, crear_proyecto, hacer_zip, subir_zip

ANA = con_token("token-ana")
BETO = con_token("token-beto")
PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"

# Dos defectos escritos a mano: línea 1 sin docstring del módulo (ruff D100) y línea 2 de 131
# caracteres (ruff E501).
CODIGO_CON_LINEA_LARGA = "x = 1\nMENSAJE = '" + "a" * 120 + "'\n"

CONFIG_VALIDA = {"consultas_ia_por_dia": 5, "reglas_apagadas": [], "proveedor": "gemini"}


@pytest.fixture(autouse=True)
def entorno(monkeypatch, falso):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.delenv("LLM_CUOTA_DIARIA_POR_USUARIO", raising=False)

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    falso.administradores = {"ana-id"}


def guardar(cliente, cuerpo, headers=ANA):
    return cliente.put("/admin/configuracion", json=cuerpo, headers=headers)


# --- Quién es administrador: dos cuentas ----------------------------------------------------------


def test_sin_sesion_da_401(cliente):
    assert cliente.get("/admin/configuracion").status_code == 401
    assert cliente.put("/admin/configuracion", json=CONFIG_VALIDA).status_code == 401


def test_una_cuenta_que_no_es_administradora_recibe_403_sin_permiso(cliente, falso):
    r = cliente.get("/admin/configuracion", headers=BETO)
    assert r.status_code == 403
    assert r.json() == {
        "codigo": "sin_permiso",
        "mensaje": "Solo una cuenta administradora puede ver y cambiar la configuración.",
    }

    r = guardar(cliente, CONFIG_VALIDA, headers=BETO)
    assert r.status_code == 403
    assert r.json()["codigo"] == "sin_permiso"
    assert falso.configuracion is None  # no cambió nada


def test_la_administradora_lee_y_guarda(cliente, falso):
    r = cliente.get("/admin/configuracion", headers=ANA)
    assert r.status_code == 200
    antes = r.json()
    assert antes["origen"] == "entorno"
    assert antes["consultas_ia_por_dia"] == 20
    assert antes["reglas_apagadas"] == []
    assert antes["proveedor"] == "gemini"  # «simulado» del entorno no se ofrece; se muestra gemini
    assert antes["proveedores_disponibles"] == ["gemini", "claude"]
    assert "ruff E501" in antes["reglas_disponibles"]

    r = guardar(
        cliente,
        {"consultas_ia_por_dia": 7, "reglas_apagadas": ["ruff E501"], "proveedor": "claude"},
    )
    assert r.status_code == 200
    despues = r.json()
    assert despues["origen"] == "administrador"
    assert despues["consultas_ia_por_dia"] == 7
    assert despues["reglas_apagadas"] == ["ruff E501"]
    assert despues["proveedor"] == "claude"
    assert falso.configuracion["consultas_ia_por_dia"] == 7


def test_lo_que_guarda_la_administradora_no_lo_lee_otra_cuenta(cliente, falso):
    """La prueba de dos cuentas contando filas: Beto lee 0 filas aunque la fila exista."""
    assert guardar(cliente, CONFIG_VALIDA).status_code == 200
    assert falso.leer_configuracion("token-ana") is not None  # 1 fila para Ana
    assert falso.leer_configuracion("token-beto") is None  # 0 filas para Beto
    assert cliente.get("/admin/configuracion", headers=BETO).status_code == 403


def test_admin_sesion_dice_quien_es_administrador(cliente):
    assert cliente.get("/admin/sesion", headers=ANA).json() == {"administrador": True}
    assert cliente.get("/admin/sesion", headers=BETO).json() == {"administrador": False}


@pytest.mark.parametrize(
    "cuerpo",
    [
        {"consultas_ia_por_dia": 1001, "reglas_apagadas": [], "proveedor": "gemini"},
        {"consultas_ia_por_dia": -1, "reglas_apagadas": [], "proveedor": "gemini"},
        {"consultas_ia_por_dia": 5, "reglas_apagadas": ["ruff X999"], "proveedor": "gemini"},
        {"consultas_ia_por_dia": 5, "reglas_apagadas": [], "proveedor": "simulado"},
    ],
)
def test_valores_invalidos_dan_422_y_no_se_guardan(cliente, falso, cuerpo):
    r = guardar(cliente, cuerpo)
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert falso.configuracion is None


# --- Apagar una regla: el siguiente análisis ya no la reporta -------------------------------------


def _analizar_y_leer(cliente, pid, headers=ANA):
    assert cliente.post(f"/proyectos/{pid}/analisis", headers=headers).status_code == 201
    return cliente.get(f"/proyectos/{pid}/analisis/ultimo", headers=headers).json()


def _reglas(analisis):
    return [h["regla"] for h in analisis["hallazgos"]]


def test_apagar_una_regla_la_quita_del_siguiente_analisis_y_encenderla_la_regresa(cliente):
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"app.py": CODIGO_CON_LINEA_LARGA}))

    antes = _analizar_y_leer(cliente, pid)
    assert _reglas(antes).count("ruff E501") == 1
    assert "ruff E501" in antes["reglas_evaluadas"]

    guardar(cliente, {**CONFIG_VALIDA, "reglas_apagadas": ["ruff E501"]})
    apagada = _analizar_y_leer(cliente, pid)
    assert "ruff E501" not in _reglas(apagada)
    assert "ruff E501" not in apagada["reglas_evaluadas"]
    assert "ruff D100" in _reglas(apagada)  # las demás reglas siguen
    assert apagada["total"] == antes["total"] - 1 == len(apagada["hallazgos"])
    assert apagada["por_regla"].get("ruff E501") is None

    guardar(cliente, {**CONFIG_VALIDA, "reglas_apagadas": []})
    encendida = _analizar_y_leer(cliente, pid)
    assert _reglas(encendida).count("ruff E501") == 1
    assert encendida["total"] == antes["total"]


def test_la_regla_apagada_aplica_a_otra_cuenta_aunque_su_proceso_no_tenga_cache(cliente):
    guardar(cliente, {**CONFIG_VALIDA, "reglas_apagadas": ["ruff E501"]})
    configuracion.olvidar()  # como otro proceso de la API: lee de la base con el token de Beto

    pid = crear_proyecto(cliente, token="token-beto")
    subir_zip(cliente, pid, hacer_zip({"app.py": CODIGO_CON_LINEA_LARGA}), token="token-beto")
    analisis = _analizar_y_leer(cliente, pid, headers=BETO)

    assert "ruff E501" not in _reglas(analisis)
    assert "ruff E501" not in analisis["reglas_evaluadas"]


def test_sin_configuracion_el_analisis_evalua_todas_las_reglas(cliente):
    from app.motor import REGLAS_EVALUADAS

    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"app.py": CODIGO_CON_LINEA_LARGA}))
    assert _analizar_y_leer(cliente, pid)["reglas_evaluadas"] == list(REGLAS_EVALUADAS)


# --- Cuota M: la consulta M + 1 no llega al proveedor ---------------------------------------------


def test_con_cuota_2_la_tercera_consulta_no_llega_al_proveedor(cliente, falso):
    simulado = SimulatedProvider()
    cliente.app.dependency_overrides[proveedor_de_ia] = lambda: simulado
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.contextos = {PROYECTO_ANA: "Cada socio puede tener como máximo tres préstamos.\n"}
    falso.contexto_guardado = lambda token, pid: falso.contextos.get(pid)

    assert guardar(cliente, {**CONFIG_VALIDA, "consultas_ia_por_dia": 2}).status_code == 200
    assert cliente.post(f"/proyectos/{PROYECTO_ANA}/aceptacion-ia", headers=ANA).status_code == 201

    ruta = f"/proyectos/{PROYECTO_ANA}/contexto/procesar"
    codigos = [cliente.post(ruta, headers=ANA).status_code for _ in range(3)]

    assert codigos == [200, 200, 429]
    assert simulado.calls == 2  # la tercera (M + 1) nunca llegó al proveedor
    assert cliente.get("/cuota", headers=ANA).json() == {"usadas": 2, "limite": 2, "restantes": 0}


def test_sin_configuracion_la_cuota_es_la_del_entorno(cliente):
    assert cliente.get("/cuota", headers=BETO).json() == {"usadas": 0, "limite": 20, "restantes": 20}


# --- Cambiar el modelo -----------------------------------------------------------------------------


def test_cambiar_el_proveedor_cambia_el_que_se_usa_y_el_que_se_acepta(cliente, falso):
    falso.agregar_proyecto("beto-id", "22222222-2222-4222-8222-222222222222")
    assert cliente.get("/health").json()["ia"]["proveedor"] == "simulado"

    guardar(cliente, {**CONFIG_VALIDA, "proveedor": "claude"})

    assert cliente.get("/health").json()["ia"]["proveedor"] == "claude"
    assert cliente.get("/health").json()["ia"]["modelo"] == "claude-haiku-5-5"
    # Beto (no es administrador) ve que lo que se le pide aceptar ya es Claude.
    r = cliente.get("/proyectos/22222222-2222-4222-8222-222222222222/aceptacion-ia", headers=BETO)
    assert r.json()["proveedor"] == "claude"


def test_simulado_guardado_a_mano_en_la_base_se_ignora():
    """Aunque alguien escribiera «simulado» directo en la tabla, la API no lo usa (SP7-A08)."""
    leida = configuracion.desde_fila(
        {"consultas_ia_por_dia": 3, "reglas_apagadas": [], "proveedor": "simulado"}
    )
    assert leida.proveedor is None
    assert leida.consultas_ia_por_dia == 3
