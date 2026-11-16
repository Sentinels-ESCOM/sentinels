"""SP5-A10.2 a A10.4: GitHub con la cuenta del usuario (ADR-0010), con GitHub y Supabase simulados.

GitHub es tests/github_falso.py sobre httpx.MockTransport (sin red; pytest-socket está activo) y
Supabase es el SupabaseFalso de conftest.py, que filtra por dueño como la RLS. Los esperados están
escritos a mano.
"""

import base64
import json
import logging
from urllib.parse import parse_qs, urlsplit

import httpx
import jwt
import pytest

from app.main import app
from app.rutas.github_cuenta import reloj_github, transporte_github
from app.supabase import ErrorSupabase
from tests.conftest import con_token, crear_proyecto
from tests.github_falso import (
    AHORA,
    APP_ID,
    CODE_ANA,
    CODE_BETO,
    CODIGO_PRIVADO,
    INST_ANA,
    INST_BETO,
    PRIVADO_ANA,
    PRIVADO_BETO,
    PUBLICO_AJENO,
    SLUG,
    TOKEN_CODELOAD,
    GithubFalso,
    entorno,
    repo,
    secretos,
    token_instalacion,
    zip_de,
)

SIN_CONEXION = "Conecta tu cuenta de GitHub para continuar."
RECONECTAR = "Conecta GitHub de nuevo."
NO_CONFIGURADO = "La conexión con GitHub no está configurada en el servidor."
ESTADO_INVALIDO = (
    "La conexión con GitHub caducó o no es válida. Vuelve a intentarlo desde tu proyecto."
)
REPO_NO_AUTORIZADO = "El repositorio no existe o no lo autorizaste para Sentinels en GitHub."
UNO_DE_LOS_DOS = "Manda «repo» (un repositorio que autorizaste) o «url» (uno público), no los dos."


@pytest.fixture
def gh():
    return GithubFalso()


@pytest.fixture
def api(cliente, gh, monkeypatch):
    """La API con las seis variables de la app y GitHub simulado (conftest limpia los overrides)."""
    for nombre, valor in entorno().items():
        monkeypatch.setenv(nombre, valor)
    app.dependency_overrides[transporte_github] = lambda: httpx.MockTransport(gh)
    app.dependency_overrides[reloj_github] = lambda: gh.ahora
    return cliente


def pedir_state(api, token="token-ana") -> str:
    r = api.get("/github/instalar", headers=con_token(token))
    assert r.status_code == 200, r.text
    return parse_qs(urlsplit(r.json()["url"]).query)["state"][0]


def conectar(api, token="token-ana", code=CODE_ANA, installation_id=INST_ANA, state=None):
    state = pedir_state(api, token) if state is None else state
    return api.post(
        "/github/conexion",
        json={"code": code, "installation_id": str(installation_id), "state": state},
        headers=con_token(token),
    )


def cargar(api, proyecto_id, cuerpo, token="token-ana"):
    return api.post(f"/proyectos/{proyecto_id}/github", json=cuerpo, headers=con_token(token))


# --- GET /github/instalar ------------------------------------------------------------------------


def test_instalar_da_la_direccion_de_la_app_con_un_state(api):
    r = api.get("/github/instalar", headers=con_token("token-ana"))
    assert r.status_code == 200
    url = r.json()["url"]
    inicio = "https://github.com/apps/sentinels-escom-pruebas/installations/new?state="
    assert url.startswith(inicio)
    assert SLUG in url
    assert len(parse_qs(urlsplit(url).query)["state"][0]) > 40


def test_instalar_sin_sesion_401(api, gh):
    assert api.get("/github/instalar").status_code == 401
    assert gh.peticiones == []


# --- 1. GET /github/repos ------------------------------------------------------------------------


def test_conectar_responde_la_cuenta_y_guarda_la_fila_sin_token(api, gh, falso):
    r = conectar(api)
    assert r.status_code == 200
    assert r.json() == {"conectado": True, "cuenta": "ana-gh"}
    fila = falso.conexiones_github["ana-id"]
    assert fila["installation_id"] == 111
    assert fila["github_login"] == "ana-gh"
    assert sorted(fila) == ["creado_en", "firma", "github_login", "installation_id", "owner_id"]
    # El code se cambió con el client secret y la instalación se buscó con el token de Ana.
    assert len(gh.pedidas("github.com", "/login/oauth/access_token")) == 1
    vistas = gh.pedidas("api.github.com", "/user/installations")
    assert vistas[0].headers["Authorization"] == "Bearer ghu_TOKENDEUSUARIOANASIMULADO01"


def test_repos_con_conexion_solo_los_de_la_instalacion(api):
    assert conectar(api).status_code == 200
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.status_code == 200
    assert r.json() == [
        {"nombre": "equipo-sentinels/demo-publico", "privado": False,
         "actualizado": "2026-10-20T10:00:00Z"},
        {"nombre": "equipo-sentinels/sentinels-privado-prueba", "privado": True,
         "actualizado": "2026-10-23T18:00:00Z"},
    ]


def test_repos_sin_conexion_401_en_espanol_sin_tocar_github(api, gh):
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.status_code == 401
    assert r.json() == {
        "codigo": "sin_sesion",
        "mensaje": "Conecta tu cuenta de GitHub para continuar.",
    }
    assert gh.peticiones == []


def test_repos_sin_sesion_401(api):
    assert api.get("/github/repos").status_code == 401


def test_repos_se_leen_de_100_en_100(api, gh):
    gh.repos[INST_ANA] = [
        repo(f"equipo-sentinels/r{n:03d}", n % 2 == 0, "2026-10-01T00:00:00Z") for n in range(150)
    ]
    assert conectar(api).status_code == 200
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.status_code == 200
    assert len(r.json()) == 150
    assert r.json()[0] == {"nombre": "equipo-sentinels/r000", "privado": True,
                           "actualizado": "2026-10-01T00:00:00Z"}
    paginas = [p.url.params["page"] for p in gh.pedidas("api.github.com", "/installation/")]
    assert paginas == ["1", "2"]


# --- 2. POST /proyectos/{id}/github con {repo} ---------------------------------------------------


def test_cargar_repo_privado_autorizado(api, gh, falso):
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    r = cargar(api, pid, {"repo": "equipo-sentinels/sentinels-privado-prueba"})
    assert r.status_code == 200
    assert r.json() == {"archivos": [{
        "ruta": "equipo-sentinels-sentinels-privado-prueba-1a2b3c4/main.py",
        "lineas": 2, "analizable": True,
    }]}
    guardado = falso.archivos[pid][0]
    assert guardado["contenido"] == "def saludar():\n    return 'hola'\n"
    assert guardado["owner_id"] == "ana-id"
    # El token de instalación fue a api.github.com y no siguió la redirección a codeload.
    (zipball,) = gh.pedidas("api.github.com", "/repos/")
    assert zipball.headers["Authorization"] == "Bearer ghs_TOKENDEINSTALACION111SIMULADO"
    (codeload,) = gh.pedidas("codeload.github.com")
    assert "Authorization" not in codeload.headers


def test_cargar_respeta_mayusculas_distintas_del_nombre(api, falso):
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    r = cargar(api, pid, {"repo": "Equipo-Sentinels/Sentinels-Privado-Prueba"})
    assert r.status_code == 200
    assert falso.archivos[pid][0]["contenido"] == CODIGO_PRIVADO


@pytest.mark.parametrize("nombre", [PUBLICO_AJENO, "equipo-sentinels/no-existe", PRIVADO_BETO])
def test_cargar_repo_no_autorizado_404_y_0_archivos(api, gh, falso, nombre):
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    r = cargar(api, pid, {"repo": nombre})
    assert r.status_code == 404
    assert r.json() == {"codigo": "no_encontrado", "mensaje": REPO_NO_AUTORIZADO}
    assert pid not in falso.archivos
    # GitHub sí entregaría el zip del público: no se le llegó a pedir.
    assert gh.pedidas("api.github.com", "/repos/") == []


def test_cargar_repo_por_encima_del_limite_de_bytes_422(api, falso, monkeypatch):
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    monkeypatch.setenv("SENTINELS_MAX_ZIP_SIZE_BYTES", "10")
    r = cargar(api, pid, {"repo": PRIVADO_ANA})
    assert r.status_code == 422
    assert r.json() == {
        "codigo": "entrada_invalida",
        "mensaje": "El repositorio supera el límite de 10 bytes.",
    }
    assert pid not in falso.archivos


def test_cargar_repo_con_mas_archivos_que_el_limite_422(api, gh, falso, monkeypatch):
    gh.zips[PRIVADO_ANA] = zip_de({"r/a.py": "a = 1\n", "r/b.py": "b = 2\n"})
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    monkeypatch.setenv("SENTINELS_MAX_FILES", "1")
    r = cargar(api, pid, {"repo": PRIVADO_ANA})
    assert r.status_code == 422
    assert r.json() == {
        "codigo": "entrada_invalida",
        "mensaje": "Demasiados archivos en el ZIP (máximo 1).",
    }
    assert pid not in falso.archivos


def test_cargar_repo_con_ruta_peligrosa_422(api, gh, falso):
    gh.zips[PRIVADO_ANA] = zip_de({"../fuera.py": "x = 1\n"})
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    r = cargar(api, pid, {"repo": PRIVADO_ANA})
    assert r.status_code == 422
    assert r.json() == {
        "codigo": "entrada_invalida",
        "mensaje": "El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).",
    }
    assert pid not in falso.archivos


@pytest.mark.parametrize("cuerpo", [
    {"repo": PRIVADO_ANA, "url": "https://github.com/o/r"},
    {},
    {"repo": None, "url": None},
], ids=["los-dos", "ninguno", "los-dos-nulos"])
def test_repo_y_url_a_la_vez_o_ninguno_422(api, gh, falso, cuerpo):
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    antes = len(gh.peticiones)
    r = cargar(api, pid, cuerpo)
    assert r.status_code == 422
    assert r.json() == {"codigo": "entrada_invalida", "mensaje": UNO_DE_LOS_DOS}
    assert pid not in falso.archivos
    assert len(gh.peticiones) == antes


@pytest.mark.parametrize("nombre", ["sin-barra", "a/b/c", "../x", "o/..", "o/ r", "", "o/r?x=1"])
def test_repo_con_forma_invalida_422(api, falso, nombre):
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    r = cargar(api, pid, {"repo": nombre})
    assert r.status_code == 422
    assert r.json() == {
        "codigo": "entrada_invalida",
        "mensaje": "El repositorio debe tener la forma dueño/repositorio.",
    }
    assert pid not in falso.archivos


def test_la_url_publica_sigue_igual_con_github_configurado(api, falso, monkeypatch):
    monkeypatch.setattr(
        "app.rutas.github.descargar_zip_github", lambda url: zip_de({"o-r-1/m.py": "z = 3\n"})
    )
    pid = crear_proyecto(api)
    r = cargar(api, pid, {"url": "https://github.com/o/r"})
    assert r.status_code == 200
    assert falso.archivos[pid][0]["contenido"] == "z = 3\n"


# --- 3. Dos cuentas (la negativa) ----------------------------------------------------------------


def test_cuenta_b_no_carga_en_el_proyecto_de_a_404_y_0_archivos(api, falso):
    assert conectar(api).status_code == 200
    pid_ana = crear_proyecto(api)
    assert cargar(api, pid_ana, {"repo": PRIVADO_ANA}).status_code == 200
    antes = [dict(f) for f in falso.archivos[pid_ana]]
    assert conectar(api, "token-beto", CODE_BETO, INST_BETO).status_code == 200

    for nombre in (PRIVADO_ANA, PRIVADO_BETO):
        r = cargar(api, pid_ana, {"repo": nombre}, token="token-beto")
        assert r.status_code == 404
        assert r.json() == {"codigo": "no_encontrado", "mensaje": "Proyecto no encontrado."}
    assert falso.archivos[pid_ana] == antes


def test_b_sin_conexion_no_ve_ni_usa_la_instalacion_de_a_401(api, gh, falso):
    assert conectar(api).status_code == 200
    pid_beto = crear_proyecto(api, token="token-beto")
    tokens_antes = len(gh.pedidas("api.github.com", "/app/installations/"))

    r = api.get("/github/repos", headers=con_token("token-beto"))
    assert r.status_code == 401
    assert r.json() == {"codigo": "sin_sesion", "mensaje": SIN_CONEXION}
    r = cargar(api, pid_beto, {"repo": PRIVADO_ANA}, token="token-beto")
    assert r.status_code == 401
    assert pid_beto not in falso.archivos
    # Ninguna petición de Beto pidió un token para la instalación de Ana.
    assert len(gh.pedidas("api.github.com", "/app/installations/")) == tokens_antes


def test_b_conectado_no_carga_un_repo_de_la_instalacion_de_a_404(api, falso):
    assert conectar(api).status_code == 200
    assert conectar(api, "token-beto", CODE_BETO, INST_BETO).status_code == 200
    pid_beto = crear_proyecto(api, token="token-beto")
    r = cargar(api, pid_beto, {"repo": PRIVADO_ANA}, token="token-beto")
    assert r.status_code == 404
    assert pid_beto not in falso.archivos
    r = api.get("/github/repos", headers=con_token("token-beto"))
    assert [x["nombre"] for x in r.json()] == ["beto-gh/tarea-privada"]


@pytest.mark.parametrize("firma", ["inventada", "copiada-de-ana"])
def test_fila_escrita_a_mano_con_la_instalacion_de_a_no_sirve(api, gh, falso, firma):
    """Beto escribe su fila directo en la Data API (puede: la RLS solo exige que sea suya)."""
    assert conectar(api).status_code == 200
    fila_ana = falso.conexiones_github["ana-id"]
    falso.conexiones_github["beto-id"] = {
        "owner_id": "beto-id", "installation_id": INST_ANA, "github_login": "ana-gh",
        "firma": "0" * 64 if firma == "inventada" else fila_ana["firma"],
        "creado_en": "2026-10-24T12:00:00Z",
    }
    tokens_antes = len(gh.pedidas("api.github.com", "/app/installations/"))
    pid_beto = crear_proyecto(api, token="token-beto")

    r = api.get("/github/repos", headers=con_token("token-beto"))
    assert r.status_code == 401
    assert r.json() == {"codigo": "sin_sesion", "mensaje": RECONECTAR}
    assert "beto-id" not in falso.conexiones_github
    r = cargar(api, pid_beto, {"repo": PRIVADO_ANA}, token="token-beto")
    assert r.status_code == 401
    assert pid_beto not in falso.archivos
    assert len(gh.pedidas("api.github.com", "/app/installations/")) == tokens_antes
    assert falso.conexiones_github["ana-id"] == fila_ana


# --- 4. state e installation_id ------------------------------------------------------------------


def _b64(datos: bytes) -> str:
    return base64.urlsafe_b64encode(datos).rstrip(b"=").decode()


def _state_alterado(api, gh):
    """El state de Beto con la carga cambiada a Ana y la firma de Beto."""
    cuerpo, firma = pedir_state(api, "token-beto").split(".")
    carga = json.loads(base64.urlsafe_b64decode(cuerpo + "=" * (-len(cuerpo) % 4)))
    carga["u"] = "ana-id"
    return _b64(json.dumps(carga, separators=(",", ":")).encode()) + "." + firma


def _state_firma_cambiada(api, gh):
    state = pedir_state(api)
    return state[:-1] + ("A" if state[-1] != "A" else "B")


def _state_caducado(api, gh):
    state = pedir_state(api)
    gh.ahora += 601
    return state


def _state_de_otro_usuario(api, gh):
    return pedir_state(api, "token-beto")


def _state_basura(api, gh):
    return "no-es-un-state"


@pytest.mark.parametrize("hacer_state", [
    _state_alterado, _state_firma_cambiada, _state_caducado, _state_de_otro_usuario, _state_basura,
], ids=["alterado", "firma-cambiada", "caducado", "de-otro-usuario", "basura"])
def test_state_rechazado_no_toca_github_ni_guarda(api, gh, falso, hacer_state):
    state = hacer_state(api, gh)
    r = conectar(api, state=state)
    assert r.status_code == 400
    assert r.json() == {"codigo": "entrada_invalida", "mensaje": ESTADO_INVALIDO}
    assert falso.conexiones_github == {}
    assert gh.pedidas("github.com", "/login/oauth/") == []


def test_state_a_los_10_minutos_justos_sigue_valiendo(api, gh):
    state = pedir_state(api)
    gh.ahora += 600
    assert conectar(api, state=state).status_code == 200


@pytest.mark.parametrize("installation_id", [INST_BETO, 999999])
def test_installation_id_que_github_no_devuelve_se_rechaza(api, gh, falso, installation_id):
    r = conectar(api, installation_id=installation_id)
    assert r.status_code == 403
    assert r.json() == {
        "codigo": "sin_permiso",
        "mensaje": "Esa instalación de GitHub no está disponible para tu cuenta.",
    }
    assert falso.conexiones_github == {}
    assert len(gh.pedidas("api.github.com", "/user/installations")) == 1


def test_installation_id_en_la_segunda_pagina_se_encuentra(api, gh, falso):
    gh.usuarios["ghu_TOKENDEUSUARIOANASIMULADO01"]["instalaciones"] = [*range(5000, 5120), INST_ANA]
    assert conectar(api).status_code == 200
    assert falso.conexiones_github["ana-id"]["installation_id"] == INST_ANA


def test_code_rechazado_por_github_400(api, falso):
    r = conectar(api, code="code-viejo")
    assert r.status_code == 400
    assert r.json() == {
        "codigo": "entrada_invalida",
        "mensaje": "GitHub no aceptó la autorización. Vuelve a conectar GitHub desde tu proyecto.",
    }
    assert falso.conexiones_github == {}


def test_installation_id_con_letras_422(api, falso):
    r = conectar(api, installation_id="12x")
    assert r.status_code == 422
    assert r.json() == {"codigo": "entrada_invalida", "mensaje": "Datos no válidos: installation_id."}
    assert falso.conexiones_github == {}


def test_installation_id_como_numero_se_acepta(api, falso):
    state = pedir_state(api)
    r = api.post(
        "/github/conexion",
        json={"code": CODE_ANA, "installation_id": 111, "state": state},
        headers=con_token("token-ana"),
    )
    assert r.status_code == 200
    assert falso.conexiones_github["ana-id"]["installation_id"] == 111


def test_conexion_sin_sesion_401(api, gh):
    r = api.post("/github/conexion", json={"code": "c", "installation_id": "1", "state": "s"})
    assert r.status_code == 401
    assert gh.peticiones == []


# --- 5. Ningún token en respuestas, filas ni logs ------------------------------------------------


def _recorrido_completo(api, gh) -> list[httpx.Response]:
    """Todas las rutas de la cuenta, con éxito y con error, como las usaría la web."""
    respuestas = [api.get("/github/instalar", headers=con_token("token-ana"))]
    respuestas.append(conectar(api))
    respuestas.append(conectar(api, "token-beto", CODE_BETO, INST_BETO))
    respuestas.append(api.get("/github/repos", headers=con_token("token-ana")))
    pid = crear_proyecto(api)
    respuestas.append(cargar(api, pid, {"repo": PRIVADO_ANA}))
    respuestas.append(cargar(api, pid, {"repo": PUBLICO_AJENO}))
    respuestas.append(conectar(api, installation_id=INST_BETO))
    respuestas.append(conectar(api, code="code-viejo"))
    respuestas.append(api.get("/github/repos", headers=con_token("token-beto")))
    gh.revocadas.add(INST_ANA)
    respuestas.append(api.get("/github/repos", headers=con_token("token-ana")))
    respuestas.append(api.delete("/github/conexion", headers=con_token("token-beto")))
    return respuestas


def test_ningun_token_aparece_en_respuestas_filas_ni_logs(api, gh, falso, caplog):
    caplog.set_level(logging.DEBUG)
    respuestas = _recorrido_completo(api, gh)
    assert [r.status_code for r in respuestas] == [
        200, 200, 200, 200, 200, 404, 403, 400, 200, 401, 204]

    # Antes de buscar: cada valor sí pasó por la API (si no, el 0 no probaría nada).
    usados = "\n".join(
        f"{p.url}\n{dict(p.headers)}\n{p.content.decode(errors='replace')}" for p in gh.peticiones
    )
    for valor in ("ghu_TOKENDEUSUARIOANASIMULADO01", "ghu_TOKENDEUSUARIOBETOSIMULADO2",
                  "SECRETO-DE-CLIENTE-SIMULADO-7f3a9c", TOKEN_CODELOAD,
                  token_instalacion(INST_ANA), token_instalacion(INST_BETO)):
        assert valor in usados, valor
    assert gh.jwts, "la API debió firmar al menos un JWT"

    textos = {
        "respuestas": "\n".join(f"{r.status_code} {dict(r.headers)} {r.text}" for r in respuestas),
        "filas guardadas": json.dumps(vars(falso), default=str, ensure_ascii=False),
        "logs": caplog.text + "\n".join(repr(vars(rec)) for rec in caplog.records),
    }
    apariciones = {
        (donde, nombre): texto.count(valor)
        for donde, texto in textos.items()
        for nombre, valor in secretos(gh).items()
    }
    assert {k: n for k, n in apariciones.items() if n} == {}
    assert len(apariciones) >= 3 * 10


def test_control_rojo_con_httpx_en_info_el_token_de_codeload_si_se_ve(api, caplog):
    """Control de la búsqueda de arriba: con httpx en INFO (como sin la línea de ADR-0010),
    la dirección de codeload con su token sí llega a los logs."""
    caplog.set_level(logging.DEBUG)
    registro_httpx = logging.getLogger("httpx")
    assert registro_httpx.level == logging.WARNING
    try:
        registro_httpx.setLevel(logging.INFO)
        assert conectar(api).status_code == 200
        pid = crear_proyecto(api)
        assert cargar(api, pid, {"repo": PRIVADO_ANA}).status_code == 200
    finally:
        registro_httpx.setLevel(logging.WARNING)
    assert TOKEN_CODELOAD in caplog.text


# --- 6. Instalación revocada y GitHub caído ------------------------------------------------------


def test_instalacion_revocada_401_y_se_borra_la_fila(api, gh, falso):
    assert conectar(api).status_code == 200
    gh.revocadas.add(INST_ANA)
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.status_code == 401
    assert r.json() == {"codigo": "sin_sesion", "mensaje": "Conecta GitHub de nuevo."}
    assert falso.conexiones_github == {}
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.json() == {"codigo": "sin_sesion", "mensaje": SIN_CONEXION}


def test_instalacion_revocada_al_cargar_401_y_0_archivos(api, gh, falso):
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    gh.revocadas.add(INST_ANA)
    r = cargar(api, pid, {"repo": PRIVADO_ANA})
    assert r.status_code == 401
    assert r.json() == {"codigo": "sin_sesion", "mensaje": RECONECTAR}
    assert pid not in falso.archivos
    assert falso.conexiones_github == {}


def test_github_caido_503_en_las_tres_rutas(api, gh, falso):
    assert conectar(api).status_code == 200
    pid = crear_proyecto(api)
    gh.caido = True
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.status_code == 503
    assert r.json() == {"codigo": "error_interno", "mensaje": "No se pudo conectar con GitHub."}
    r = cargar(api, pid, {"repo": PRIVADO_ANA})
    assert r.status_code == 503
    assert r.json() == {"codigo": "error_interno", "mensaje": "No se pudo conectar con GitHub."}
    assert pid not in falso.archivos
    del falso.conexiones_github["ana-id"]
    r = conectar(api)
    assert r.status_code == 503
    assert falso.conexiones_github == {}


def test_github_limitado_503_y_la_fila_se_conserva(api, gh, falso):
    assert conectar(api).status_code == 200
    gh.limitado = True
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.status_code == 503
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "GitHub limitó las consultas. Intenta de nuevo más tarde.",
    }
    assert "ana-id" in falso.conexiones_github


def test_supabase_caido_al_guardar_503(api, falso):
    def caido(*args, **kwargs):
        raise ErrorSupabase("caído")

    falso.guardar_conexion_github = caido
    r = conectar(api)
    assert r.status_code == 503
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }


# --- Sin configuración ---------------------------------------------------------------------------


VARIABLES = ["GITHUB_APP_ID", "GITHUB_APP_SLUG", "GITHUB_APP_CLIENT_ID",
             "GITHUB_APP_CLIENT_SECRET", "GITHUB_APP_PRIVATE_KEY", "GITHUB_ESTADO_SECRETO"]


@pytest.mark.parametrize("falta", VARIABLES)
def test_sin_una_variable_las_rutas_de_la_cuenta_503(api, gh, monkeypatch, falta):
    monkeypatch.delenv(falta)
    t = con_token("token-ana")
    respuestas = [
        api.get("/github/instalar", headers=t),
        api.post("/github/conexion", json={"code": "c", "installation_id": "1", "state": "s"},
                 headers=t),
        api.get("/github/repos", headers=t),
        api.delete("/github/conexion", headers=t),
    ]
    assert [r.status_code for r in respuestas] == [503, 503, 503, 503]
    assert {r.json()["codigo"] for r in respuestas} == {"error_interno"}
    assert {r.json()["mensaje"] for r in respuestas} == {NO_CONFIGURADO}
    assert gh.peticiones == []


def test_sin_configuracion_la_url_publica_sigue_y_repo_da_503(api, falso, monkeypatch):
    for nombre in VARIABLES:
        monkeypatch.delenv(nombre)
    monkeypatch.setattr(
        "app.rutas.github.descargar_zip_github", lambda url: zip_de({"o-r-1/m.py": "z = 3\n"})
    )
    pid = crear_proyecto(api)
    r = cargar(api, pid, {"repo": PRIVADO_ANA})
    assert r.status_code == 503
    assert r.json() == {"codigo": "error_interno", "mensaje": NO_CONFIGURADO}
    r = cargar(api, pid, {"url": "https://github.com/o/r"})
    assert r.status_code == 200
    assert falso.archivos[pid][0]["contenido"] == "z = 3\n"


def test_secreto_del_state_corto_503(api, monkeypatch):
    monkeypatch.setenv("GITHUB_ESTADO_SECRETO", "corto-de-31-caracteres-xxxxxxxx")
    r = api.get("/github/instalar", headers=con_token("token-ana"))
    assert r.status_code == 503
    assert r.json() == {"codigo": "error_interno", "mensaje": NO_CONFIGURADO}


def test_llave_privada_que_no_sirve_503_sin_borrar_la_fila(api, falso, monkeypatch):
    assert conectar(api).status_code == 200
    monkeypatch.setenv("GITHUB_APP_PRIVATE_KEY", "-----BEGIN RSA PRIVATE KEY-----\nAAAA\n-----END")
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.status_code == 503
    assert r.json() == {"codigo": "error_interno", "mensaje": NO_CONFIGURADO}
    assert "ana-id" in falso.conexiones_github


def test_llave_privada_en_una_sola_linea_con_barra_n(api, monkeypatch):
    monkeypatch.setenv("GITHUB_APP_PRIVATE_KEY", entorno()["GITHUB_APP_PRIVATE_KEY"].replace(
        "\n", "\\n"))
    assert conectar(api).status_code == 200
    assert api.get("/github/repos", headers=con_token("token-ana")).status_code == 200


# --- DELETE /github/conexion ---------------------------------------------------------------------


def test_desconectar_borra_solo_la_fila_propia(api, falso):
    assert conectar(api).status_code == 200
    assert conectar(api, "token-beto", CODE_BETO, INST_BETO).status_code == 200
    fila_ana = dict(falso.conexiones_github["ana-id"])

    r = api.delete("/github/conexion", headers=con_token("token-beto"))
    assert r.status_code == 204
    assert falso.conexiones_github == {"ana-id": fila_ana}

    assert api.delete("/github/conexion", headers=con_token("token-ana")).status_code == 204
    assert falso.conexiones_github == {}
    r = api.get("/github/repos", headers=con_token("token-ana"))
    assert r.json() == {"codigo": "sin_sesion", "mensaje": SIN_CONEXION}
    assert api.delete("/github/conexion", headers=con_token("token-ana")).status_code == 204


def test_desconectar_sin_sesion_401(api):
    assert api.delete("/github/conexion").status_code == 401


# --- El JWT de la app ----------------------------------------------------------------------------


def test_el_token_de_instalacion_se_pide_con_un_jwt_rs256_de_la_app(api, gh):
    assert conectar(api).status_code == 200
    assert api.get("/github/repos", headers=con_token("token-ana")).status_code == 200
    (firmado,) = gh.jwts
    assert jwt.get_unverified_header(firmado)["alg"] == "RS256"
    claims = jwt.decode(firmado, gh.llave_publica, algorithms=["RS256"],
                        options={"verify_exp": False, "verify_iat": False})
    assert claims == {"iat": 1792843140, "exp": 1792843740, "iss": "424242"}
    assert AHORA == 1792843200.0
    assert APP_ID == "424242"
