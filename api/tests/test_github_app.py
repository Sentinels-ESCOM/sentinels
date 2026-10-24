"""SP5-A10: piezas de app/ingesta/github_app.py y los métodos de github_conexiones del cliente
real de Supabase, sin red (httpx.MockTransport). Los esperados están escritos a mano."""

import hashlib
import hmac
import json
import logging

import httpx
import pytest
from cryptography.hazmat.primitives import serialization

from app.ingesta.github import GitHubNoDisponible
from app.ingesta.github_app import (
    ClienteGithubApp,
    EstadoInvalido,
    GithubNoConfigurado,
    InstalacionRevocada,
    RepoNoAutorizado,
    comprobar_estado,
    conexion_firmada,
    config_desde_entorno,
    firmar_conexion,
    firmar_estado,
    motivo_sin_config,
    repo_valido,
    url_instalacion,
)
from app.supabase import ClienteSupabase, ErrorSupabase
from tests.github_falso import (
    AHORA,
    CLIENT_SECRET,
    INST_ANA,
    PRIVADO_ANA,
    SECRETO_ESTADO,
    GithubFalso,
    entorno,
    llave_rsa,
)

SECRETO = "s" * 32
ANA = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"


# --- state ---------------------------------------------------------------------------------------


def test_state_de_ida_y_vuelta():
    state = firmar_estado(SECRETO, "ana-id", AHORA)
    comprobar_estado(SECRETO, state, "ana-id", AHORA + 599)


def test_dos_states_del_mismo_instante_son_distintos():
    assert firmar_estado(SECRETO, "ana-id", AHORA) != firmar_estado(SECRETO, "ana-id", AHORA)


@pytest.mark.parametrize("desfase, valido", [
    (600, True), (601, False), (-60, True), (-61, False),
], ids=["10-min", "10-min-1s", "60s-adelantado", "61s-adelantado"])
def test_state_caduca_a_los_10_minutos_y_tolera_60_s_de_reloj(desfase, valido):
    state = firmar_estado(SECRETO, "ana-id", AHORA)
    if valido:
        comprobar_estado(SECRETO, state, "ana-id", AHORA + desfase)
    else:
        with pytest.raises(EstadoInvalido):
            comprobar_estado(SECRETO, state, "ana-id", AHORA + desfase)


def test_state_de_otro_usuario_u_otro_secreto_se_rechaza():
    state = firmar_estado(SECRETO, "beto-id", AHORA)
    with pytest.raises(EstadoInvalido):
        comprobar_estado(SECRETO, state, "ana-id", AHORA)
    with pytest.raises(EstadoInvalido):
        comprobar_estado("t" * 32, state, "beto-id", AHORA)


@pytest.mark.parametrize("state", [
    "", ".", "abc", "abc.", ".abc", "a.b.c", "ñandú.ñandú", "eyJ1IjoiYW5hLWlkIn0.AAAA",
])
def test_state_con_forma_rara_se_rechaza(state):
    with pytest.raises(EstadoInvalido):
        comprobar_estado(SECRETO, state, "ana-id", AHORA)


# --- firma de la fila de github_conexiones -------------------------------------------------------


def test_firma_de_conexion_es_hmac_sha256_de_dueno_instalacion_y_login():
    esperada = hmac.new(
        b"s" * 32, b"conexion\nana-id\n111\nana-gh", hashlib.sha256
    ).hexdigest()
    assert firmar_conexion(SECRETO, "ana-id", 111, "ana-gh") == esperada
    assert len(esperada) == 64


def test_conexion_firmada_devuelve_el_id_solo_si_la_firma_coincide():
    fila = {"installation_id": 111, "github_login": "ana-gh",
            "firma": firmar_conexion(SECRETO, "ana-id", 111, "ana-gh")}
    assert conexion_firmada(SECRETO, "ana-id", fila) == 111
    assert conexion_firmada(SECRETO, "beto-id", fila) is None
    assert conexion_firmada("t" * 32, "ana-id", fila) is None
    assert conexion_firmada(SECRETO, "ana-id", dict(fila, installation_id=222)) is None
    assert conexion_firmada(SECRETO, "ana-id", dict(fila, github_login="beto-gh")) is None
    assert conexion_firmada(SECRETO, "ana-id", dict(fila, firma="0" * 64)) is None


@pytest.mark.parametrize("fila", [
    {}, {"installation_id": "x", "github_login": "a", "firma": "f"},
    {"installation_id": 0, "github_login": "a", "firma": "f"},
    {"installation_id": None, "github_login": "a", "firma": "f"},
])
def test_conexion_firmada_con_fila_rota_da_none(fila):
    assert conexion_firmada(SECRETO, "ana-id", fila) is None


# --- configuración -------------------------------------------------------------------------------


@pytest.fixture
def con_entorno(monkeypatch):
    for nombre, valor in entorno().items():
        monkeypatch.setenv(nombre, valor)
    return monkeypatch


def test_config_con_las_seis_variables(con_entorno):
    config = config_desde_entorno()
    assert (config.app_id, config.slug, config.client_id) == (
        "424242", "sentinels-escom-pruebas", "Iv23liClienteSimulado01")
    assert config.llave_privada.startswith("-----BEGIN RSA PRIVATE KEY-----\n")


def test_repr_de_la_config_no_muestra_secretos(con_entorno):
    texto = repr(config_desde_entorno())
    assert CLIENT_SECRET not in texto
    assert SECRETO_ESTADO not in texto
    assert "PRIVATE KEY" not in texto


def test_config_sin_una_variable_es_none_y_el_motivo_nombra_solo_la_variable(con_entorno):
    con_entorno.setenv("GITHUB_APP_CLIENT_SECRET", "   ")
    assert config_desde_entorno() is None
    assert motivo_sin_config() == "faltan GITHUB_APP_CLIENT_SECRET"


def test_config_con_secreto_corto_es_none(con_entorno):
    con_entorno.setenv("GITHUB_ESTADO_SECRETO", "x" * 31)
    assert config_desde_entorno() is None
    assert motivo_sin_config() == "GITHUB_ESTADO_SECRETO tiene menos de 32 caracteres"


def test_llave_en_una_linea_con_barra_n_se_normaliza(con_entorno):
    pem = entorno()["GITHUB_APP_PRIVATE_KEY"]
    con_entorno.setenv("GITHUB_APP_PRIVATE_KEY", pem.replace("\n", "\\n"))
    assert config_desde_entorno().llave_privada == pem  # el .pem original, con su salto final


def test_httpx_y_httpcore_quedan_en_warning():
    assert logging.getLogger("httpx").level == logging.WARNING
    assert logging.getLogger("httpcore").level == logging.WARNING


@pytest.mark.parametrize("repo, valido", [
    ("equipo-sentinels/sentinels-privado-prueba", True), ("o/r.py", True), ("o/r_1-2", True),
    ("o", False), ("o/r/x", False), ("../r", False), ("o/..", False), ("./r", False),
    ("o/r ", False), ("o/r%2F", False), ("", False),
])
def test_repo_valido(repo, valido):
    assert repo_valido(repo) is valido


def test_url_de_instalacion():
    assert url_instalacion("mi-app", "abc.d_e-f") == (
        "https://github.com/apps/mi-app/installations/new?state=abc.d_e-f"
    )


# --- Cliente de GitHub ---------------------------------------------------------------------------


def _cliente(con_entorno, handler, **cambios):
    for nombre, valor in cambios.items():
        con_entorno.setenv(nombre, valor)
    return ClienteGithubApp(
        config_desde_entorno(), transporte=httpx.MockTransport(handler), reloj=lambda: AHORA
    )


def _pem_publica() -> str:
    return llave_rsa().public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()


@pytest.mark.parametrize("llave", ["no es una llave", "publica", "-----BEGIN RSA PRIVATE KEY-----"])
def test_llave_que_no_firma_da_no_configurado(con_entorno, llave):
    texto = _pem_publica() if llave == "publica" else llave
    c = _cliente(con_entorno, GithubFalso(), GITHUB_APP_PRIVATE_KEY=texto)
    with pytest.raises(GithubNoConfigurado):
        c.listar_repos(INST_ANA)


def test_github_lento_da_no_disponible_con_mensaje_fijo(con_entorno):
    def lento(request):
        raise httpx.ReadTimeout("lento", request=request)

    with pytest.raises(GitHubNoDisponible, match="GitHub no respondió en 15 segundos."):
        _cliente(con_entorno, lento).listar_repos(INST_ANA)


def test_credenciales_del_cliente_rechazadas_dan_no_configurado(con_entorno):
    c = _cliente(con_entorno, GithubFalso(), GITHUB_APP_CLIENT_SECRET="otro-secreto")
    with pytest.raises(GithubNoConfigurado):
        c.verificar_instalacion("code-de-ana", INST_ANA)


@pytest.mark.parametrize("estado, error", [
    (404, InstalacionRevocada), (401, InstalacionRevocada),
    (403, GitHubNoDisponible), (500, GitHubNoDisponible),
])
def test_respuestas_al_pedir_el_token_de_instalacion(con_entorno, estado, error):
    c = _cliente(con_entorno, lambda request: httpx.Response(estado, json={"message": "x"}))
    with pytest.raises(error):
        c.listar_repos(INST_ANA)


def test_zip_que_github_ya_no_encuentra_es_no_autorizado(con_entorno):
    """El repositorio se quitó de la instalación entre la lista y la descarga."""
    gh = GithubFalso()
    gh._zipball = lambda nombre, token: httpx.Response(404, json={"message": "Not Found"})
    with pytest.raises(RepoNoAutorizado):
        _cliente(con_entorno, gh).descargar_repo(INST_ANA, PRIVADO_ANA)


# --- Cliente real de Supabase: github_conexiones -------------------------------------------------


URL = "https://ejemplo.supabase.co"


def _supabase(handler):
    return ClienteSupabase(URL, "llave-anon", transporte=httpx.MockTransport(handler))


def test_leer_conexion_filtra_por_dueno_con_el_token_del_usuario():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=[{"installation_id": 111, "github_login": "ana-gh",
                                          "firma": "f" * 64}])

    fila = _supabase(handler).leer_conexion_github("tok-ana", ANA)
    assert fila == {"installation_id": 111, "github_login": "ana-gh", "firma": "f" * 64}
    (peticion,) = vistas
    assert peticion.method == "GET"
    assert peticion.url.path == "/rest/v1/github_conexiones"
    assert peticion.url.params["owner_id"] == f"eq.{ANA}"
    assert peticion.url.params["select"] == "installation_id,github_login,firma"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"
    assert peticion.headers["apikey"] == "llave-anon"


def test_leer_conexion_sin_fila_es_none_y_dueno_no_uuid_no_consulta():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=[])

    assert _supabase(handler).leer_conexion_github("tok", ANA) is None
    assert _supabase(handler).leer_conexion_github("tok", "no-es-uuid") is None
    assert len(vistas) == 1


def test_guardar_conexion_hace_upsert_solo_con_las_cuatro_columnas():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(201)

    _supabase(handler).guardar_conexion_github("tok-ana", ANA, 111, "ana-gh", "f" * 64)
    (peticion,) = vistas
    assert peticion.method == "POST"
    assert peticion.url.params["on_conflict"] == "owner_id"
    assert peticion.headers["Prefer"] == "resolution=merge-duplicates,return=minimal"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"
    assert json.loads(peticion.content) == {
        "owner_id": ANA, "installation_id": 111, "github_login": "ana-gh", "firma": "f" * 64,
    }


def test_guardar_conexion_rechazada_por_la_rls_es_error_supabase():
    c = _supabase(lambda request: httpx.Response(403, json={"code": "42501"}))
    with pytest.raises(ErrorSupabase):
        c.guardar_conexion_github("tok", ANA, 111, "ana-gh", "f" * 64)


def test_borrar_conexion_cuenta_las_filas_borradas():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=[{"owner_id": ANA}] if len(vistas) == 1 else [])

    c = _supabase(handler)
    assert c.borrar_conexion_github("tok-ana", ANA) == 1
    assert c.borrar_conexion_github("tok-ana", ANA) == 0
    assert vistas[0].method == "DELETE"
    assert vistas[0].url.params["owner_id"] == f"eq.{ANA}"
