"""SP10-A19 (RN-05): barrido de autorización con dos cuentas sobre TODAS las rutas de la API.

La lista de rutas sale del propio esquema OpenAPI de la app (lo mismo que sirve /openapi.json), no
de una lista copiada a mano. Lo que sí se escribe a mano, antes de correr, es a qué clase pertenece
cada ruta y qué debe pasar con ella:

- de proyecto (reciben {id} o {proyecto_id}): la dueña pasa; otra cuenta recibe 404 y no cambia
  nada; sin sesión, 401.
- de administración: la administradora pasa; quien no lo es recibe 403 y no cambia nada; sin
  sesión, 401.
- de la propia cuenta (sin proyecto en la ruta): sin sesión, 401; con sesión, cada quien ve solo lo
  suyo.
- públicas: responden sin sesión.

Si alguien agrega una ruta y no la clasifica aquí, test_cada_ruta_del_openapi_esta_clasificada se
pone roja: así el barrido sigue siendo de todas las rutas.

Dos cuentas: Ana (dueña del proyecto y administradora) y Beto (ni una ni otra). Ana tiene datos
reales (zip, una versión guardada en el editor, un análisis con hallazgos y la aceptación de IA),
para que el 404 de Beto demuestre que la API revisa al dueño y no que el dato no existía: la misma
petición con Ana no da 401, 403 ni 404.

Límite: el Supabase de estas pruebas es el falso de conftest.py, que filtra por dueño como la RLS.
Estas pruebas demuestran que la API revisa al dueño; no prueban las políticas RLS de la base real.
"""

import copy
import re

import httpx
import pytest
from fastapi.testclient import TestClient

from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.main import app
from app.rutas.github_cuenta import reloj_github, transporte_github
from tests.conftest import con_token, hacer_zip, subir_zip
from tests.github_falso import GithubFalso
from tests.github_falso import entorno as entorno_github

ANA = con_token("token-ana")
BETO = con_token("token-beto")
TOKEN_FALSO = con_token("token-que-no-existe")
PROYECTO_ANA = "a19a19a1-0000-4000-8000-000000000001"
ARCHIVO = "app/datos.py"
CODIGO = "def leer():\n    try:\n        return 1\n    except:\n        return 0\n"

# --- Clasificación escrita a mano (esperados de A19.1) ---------------------------------------------

RUTAS_DE_PROYECTO = {
    ("GET", "/proyectos/{id}"),
    ("DELETE", "/proyectos/{id}"),
    ("GET", "/proyectos/{id}/contexto/elementos"),
    ("PUT", "/proyectos/{id}/contexto/elementos"),
    ("POST", "/proyectos/{id}/zip"),
    ("POST", "/proyectos/{id}/pegado"),
    ("GET", "/proyectos/{id}/archivos"),
    ("GET", "/proyectos/{id}/contexto"),
    ("PUT", "/proyectos/{id}/contexto"),
    ("GET", "/proyectos/{proyecto_id}/aceptacion-ia"),
    ("POST", "/proyectos/{proyecto_id}/aceptacion-ia"),
    ("DELETE", "/proyectos/{proyecto_id}/aceptacion-ia"),
    ("POST", "/proyectos/{proyecto_id}/contexto/procesar"),
    ("POST", "/proyectos/{id}/hallazgos/{hid}/explicacion"),
    ("POST", "/proyectos/{proyecto_id}/hallazgos/{hid}/correccion"),
    ("POST", "/proyectos/{proyecto_id}/hallazgos/{hid}/alternativas"),
    ("POST", "/proyectos/{id}/analisis"),
    ("GET", "/proyectos/{id}/analisis/ultimo"),
    ("GET", "/proyectos/{id}/analisis/{aid}/reporte"),
    ("POST", "/proyectos/{id}/analisis/{aid}/resumen"),
    ("POST", "/proyectos/{id}/github"),
    ("POST", "/proyectos/{id}/reglas/probar"),
    ("GET", "/proyectos/{id}/archivos/contenido"),
    ("PUT", "/proyectos/{id}/archivos/contenido"),
    ("GET", "/proyectos/{id}/versiones"),
    ("GET", "/proyectos/{id}/versiones/{version}/contenido"),
}

RUTAS_DE_ADMINISTRACION = {
    ("GET", "/admin/configuracion"),
    ("PUT", "/admin/configuracion"),
    # S043-P1: sondea a los proveedores de IA con una llamada real; solo administradores.
    ("GET", "/health/ia"),
}

# /admin/sesion no da 403: responde {administrador: false} a quien no lo es (la web lo usa para
# decidir si muestra el menú). Por eso es de la propia cuenta y no de administración.
RUTAS_DE_LA_CUENTA = {
    ("GET", "/proyectos"),
    ("POST", "/proyectos"),
    ("GET", "/inicio"),
    ("GET", "/cuota"),
    ("GET", "/admin/sesion"),
    ("GET", "/github/instalar"),
    ("POST", "/github/conexion"),
    ("DELETE", "/github/conexion"),
    ("GET", "/github/repos"),
}

RUTAS_PUBLICAS = {
    ("GET", "/health"),
}

CLASES = {
    "proyecto": RUTAS_DE_PROYECTO,
    "administracion": RUTAS_DE_ADMINISTRACION,
    "cuenta": RUTAS_DE_LA_CUENTA,
    "publica": RUTAS_PUBLICAS,
}

# Lo que debe pasar en cada clase, para la tabla de A19.1: (cuenta dueña, otra cuenta, sin sesión).
ESPERADO_POR_CLASE = {
    "proyecto": ("pasa: ni 401/403/404 ni 5xx", "404, sin cambiar nada", "401"),
    "administracion": ("la administradora pasa", "403 si no es administradora, sin cambiar nada", "401"),
    "cuenta": ("pasa con lo suyo", "solo ve lo suyo (no hay proyecto ajeno en la ruta)", "401"),
    "publica": ("200", "200", "200"),
}

# Cuerpos válidos: así el 404 / 403 no puede venir de un cuerpo mal formado.
CUERPOS = {
    ("POST", "/proyectos"): {"nombre": "Proyecto nuevo"},
    ("PUT", "/proyectos/{id}/contexto/elementos"): {"elementos": []},
    ("POST", "/proyectos/{id}/pegado"): {"nombre_archivo": "otro.py", "codigo": "x = 1\n"},
    ("PUT", "/proyectos/{id}/contexto"): {"texto": "El sistema registra préstamos de libros."},
    ("POST", "/proyectos/{id}/hallazgos/{hid}/explicacion"): {},
    ("POST", "/proyectos/{proyecto_id}/hallazgos/{hid}/correccion"): {},
    ("POST", "/proyectos/{id}/github"): {"url": "https://github.com/equipo-sentinels/demo-publico"},
    ("POST", "/proyectos/{id}/reglas/probar"): {"regla": "Ningún precio puede ser negativo"},
    ("PUT", "/proyectos/{id}/archivos/contenido"): {"ruta": ARCHIVO, "contenido": "x = 2\n", "version": 2},
    ("POST", "/github/conexion"): {"code": "code-falso", "installation_id": "1", "state": "estado-falso"},
    ("PUT", "/admin/configuracion"): {"consultas_ia_por_dia": 5, "reglas_apagadas": [], "proveedor": "gemini"},
}
CONSULTA = {
    ("GET", "/proyectos/{id}/archivos/contenido"): {"ruta": ARCHIVO},
    ("GET", "/proyectos/{id}/versiones/{version}/contenido"): {"ruta": ARCHIVO},
}
ARCHIVOS = {
    ("POST", "/proyectos/{id}/zip"): lambda: {
        "archivo": ("proyecto.zip", hacer_zip({ARCHIVO: CODIGO}), "application/zip")
    },
}


def rutas_del_openapi() -> set[tuple[str, str]]:
    esquema = app.openapi()
    return {(metodo.upper(), ruta) for ruta, ops in esquema["paths"].items() for metodo in ops}


def clase_de(ruta: tuple[str, str]) -> str:
    return next(nombre for nombre, rutas in CLASES.items() if ruta in rutas)


# --- Escenario: Ana con datos reales, Beto sin nada -----------------------------------------------


@pytest.fixture(autouse=True)
def entorno(monkeypatch, falso, cliente):
    """IA simulada y GitHub configurado como en producción, pero simulado (sin red)."""
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.delenv("LLM_CUOTA_DIARIA_POR_USUARIO", raising=False)
    for nombre, valor in entorno_github().items():
        monkeypatch.setenv(nombre, valor)
    gh = GithubFalso()
    app.dependency_overrides[transporte_github] = lambda: httpx.MockTransport(gh)
    app.dependency_overrides[reloj_github] = lambda: gh.ahora
    falso.administradores = {"ana-id"}


@pytest.fixture
def escenario(cliente, falso, monkeypatch):
    # Las mismas dos piezas que usan test_github_ruta.py y test_contexto_ia.py: la descarga pública
    # de GitHub sin red y la lectura del contexto guardado, con el filtro por dueño de la RLS.
    monkeypatch.setattr(
        "app.rutas.github.descargar_zip_github", lambda url: hacer_zip({ARCHIVO: CODIGO})
    )

    def contexto_guardado(token, proyecto_id):
        if not falso.proyecto_visible(token, proyecto_id):
            return None
        return falso.contextos.get(proyecto_id, {}).get("texto")

    falso.contexto_guardado = contexto_guardado
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    r = cliente.put(f"/proyectos/{PROYECTO_ANA}/contexto", headers=ANA,
                    json={"texto": "El sistema registra préstamos de libros y sus multas."})
    assert r.status_code == 200, r.text
    assert subir_zip(cliente, PROYECTO_ANA, hacer_zip({ARCHIVO: CODIGO})).status_code == 200
    # Un guardado en el editor deja la versión 1 en archivos_versiones (para /versiones/1/...).
    r = cliente.put(
        f"/proyectos/{PROYECTO_ANA}/archivos/contenido",
        json={"ruta": ARCHIVO, "contenido": CODIGO + "\n", "version": 1},
        headers=ANA,
    )
    assert r.status_code == 200, r.text
    assert cliente.post(f"/proyectos/{PROYECTO_ANA}/analisis", headers=ANA).status_code == 201
    ultimo = cliente.get(f"/proyectos/{PROYECTO_ANA}/analisis/ultimo", headers=ANA).json()
    assert ultimo["hallazgos"], "el análisis de Ana necesita al menos un hallazgo"
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    return {
        "{id}": PROYECTO_ANA,
        "{proyecto_id}": PROYECTO_ANA,
        "{hid}": str(ultimo["hallazgos"][0]["id"]),
        "{aid}": str(ultimo["analisis_id"]),
        "{version}": "1",
    }


def pedir(cliente, ruta: tuple[str, str], valores: dict, headers: dict | None):
    metodo, plantilla = ruta
    url = re.sub(r"\{[a-z_]+\}", lambda m: valores[m.group(0)], plantilla)
    opciones = {"headers": headers or {}, "params": CONSULTA.get(ruta)}
    if ruta in ARCHIVOS:
        opciones["files"] = ARCHIVOS[ruta]()
    elif ruta in CUERPOS:
        opciones["json"] = CUERPOS[ruta]
    return cliente.request(metodo, url, **opciones)


def estado(falso) -> dict:
    """Todo lo que guarda el Supabase falso, para comprobar que una petición ajena no cambió nada."""
    return copy.deepcopy({k: v for k, v in vars(falso).items() if k != "texto_crudo"})


# --- A19.1: todas las rutas del OpenAPI están clasificadas -----------------------------------------


def test_cada_ruta_del_openapi_esta_clasificada():
    clasificadas = set().union(*CLASES.values())
    assert rutas_del_openapi() - clasificadas == set(), "ruta nueva sin clasificar en el barrido"
    assert clasificadas - rutas_del_openapi() == set(), "ruta clasificada que ya no existe"
    assert sum(len(r) for r in CLASES.values()) == len(clasificadas)  # ninguna en dos clases
    assert (len(RUTAS_DE_PROYECTO), len(RUTAS_DE_ADMINISTRACION), len(RUTAS_DE_LA_CUENTA),
            len(RUTAS_PUBLICAS)) == (26, 3, 9, 1)


def test_las_rutas_de_proyecto_son_las_que_reciben_un_proyecto():
    con_proyecto = {r for r in rutas_del_openapi() if "{id}" in r[1] or "{proyecto_id}" in r[1]}
    assert con_proyecto == RUTAS_DE_PROYECTO


# --- A19.2: rutas de proyecto ----------------------------------------------------------------------

PROYECTO = sorted(RUTAS_DE_PROYECTO)


@pytest.mark.parametrize("ruta", PROYECTO, ids=[f"{m} {p}" for m, p in PROYECTO])
def test_otra_cuenta_recibe_404_y_no_cambia_nada(cliente, falso, escenario, ruta):
    antes = estado(falso)
    r = pedir(cliente, ruta, escenario, BETO)
    assert r.status_code == 404, r.text
    assert set(r.json()) == {"codigo", "mensaje"}  # nada del proyecto de Ana en la respuesta
    assert PROYECTO_ANA not in r.text
    assert estado(falso) == antes


@pytest.mark.parametrize("sin_sesion", [None, TOKEN_FALSO], ids=["sin token", "token falso"])
@pytest.mark.parametrize("ruta", PROYECTO, ids=[f"{m} {p}" for m, p in PROYECTO])
def test_ruta_de_proyecto_sin_sesion_da_401(cliente, falso, escenario, ruta, sin_sesion):
    antes = estado(falso)
    r = pedir(cliente, ruta, escenario, sin_sesion)
    assert r.status_code == 401, r.text
    assert r.json()["codigo"] == "sin_sesion"
    assert estado(falso) == antes


@pytest.mark.parametrize("ruta", PROYECTO, ids=[f"{m} {p}" for m, p in PROYECTO])
def test_control_la_duena_pasa_la_autorizacion(falso, escenario, ruta):
    """Si con Ana también diera 404, el 404 de Beto no probaría nada."""
    cliente = TestClient(app, raise_server_exceptions=False)
    r = pedir(cliente, ruta, escenario, ANA)
    assert r.status_code not in (401, 403, 404), r.text
    assert r.status_code < 500, r.text  # un 5xx no probaría que la ruta funciona para la dueña


# --- A19.2: rutas de administración ----------------------------------------------------------------

ADMIN = sorted(RUTAS_DE_ADMINISTRACION)


@pytest.mark.parametrize("ruta", ADMIN, ids=[f"{m} {p}" for m, p in ADMIN])
def test_quien_no_es_administrador_recibe_403_y_no_cambia_nada(cliente, falso, ruta):
    antes = estado(falso)
    r = pedir(cliente, ruta, {}, BETO)
    assert r.status_code == 403, r.text
    assert r.json()["codigo"] == "sin_permiso"
    assert estado(falso) == antes


@pytest.mark.parametrize("sin_sesion", [None, TOKEN_FALSO], ids=["sin token", "token falso"])
@pytest.mark.parametrize("ruta", ADMIN, ids=[f"{m} {p}" for m, p in ADMIN])
def test_administracion_sin_sesion_da_401(cliente, falso, ruta, sin_sesion):
    antes = estado(falso)
    r = pedir(cliente, ruta, {}, sin_sesion)
    assert r.status_code == 401, r.text
    assert estado(falso) == antes


@pytest.mark.parametrize("ruta", ADMIN, ids=[f"{m} {p}" for m, p in ADMIN])
def test_control_la_administradora_pasa(cliente, ruta):
    r = pedir(cliente, ruta, {}, ANA)
    assert r.status_code == 200, r.text


# --- A19.2: rutas de la propia cuenta y públicas ---------------------------------------------------

CUENTA = sorted(RUTAS_DE_LA_CUENTA)


@pytest.mark.parametrize("sin_sesion", [None, TOKEN_FALSO], ids=["sin token", "token falso"])
@pytest.mark.parametrize("ruta", CUENTA, ids=[f"{m} {p}" for m, p in CUENTA])
def test_ruta_de_la_cuenta_sin_sesion_da_401(cliente, falso, ruta, sin_sesion):
    antes = estado(falso)
    r = pedir(cliente, ruta, {}, sin_sesion)
    assert r.status_code == 401, r.text
    assert estado(falso) == antes


def test_beto_no_ve_el_proyecto_de_ana_en_sus_listas(cliente, escenario):
    proyectos = cliente.get("/proyectos", headers=BETO)
    assert proyectos.status_code == 200
    assert proyectos.json() == [] or PROYECTO_ANA not in proyectos.text
    inicio = cliente.get("/inicio", headers=BETO)
    assert inicio.status_code == 200
    assert PROYECTO_ANA not in inicio.text
    # Control: Ana sí lo ve en las mismas dos rutas.
    assert PROYECTO_ANA in cliente.get("/proyectos", headers=ANA).text
    assert PROYECTO_ANA in cliente.get("/inicio", headers=ANA).text


def test_admin_sesion_dice_quien_es_administrador_sin_403(cliente):
    assert cliente.get("/admin/sesion", headers=ANA).json() == {"administrador": True}
    r = cliente.get("/admin/sesion", headers=BETO)
    assert r.status_code == 200
    assert r.json() == {"administrador": False}


def test_health_es_publica(cliente):
    assert cliente.get("/health").status_code == 200
