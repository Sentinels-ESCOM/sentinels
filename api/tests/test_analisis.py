"""POST/GET del análisis con motor simulado y dos cuentas (SP4-A19.3 y A19.4)."""

from collections import Counter
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

import app.servicio_analisis as modulo_analisis
from app import motor_provisional
from app.analisis_repo import get_repositorio_analisis
from app.hallazgos import SEVERIDADES, validar_hallazgo
from app.main import app
from app.servicio_analisis import MotorReal, construir_motor, get_motor
from tests.analisis_falsos import MotorMalo, MotorSimulado, RepoAnalisisFalso
from tests.conftest import con_token, crear_proyecto, hacer_zip, subir_zip

CODIGO = "def CalcularTotal(x):\n    return x\n\nCalcularTotal(1)\n"


@pytest.fixture(autouse=True)
def sin_motor_provisional(monkeypatch):
    """Que la variable de tu terminal no cambie el resultado de las pruebas."""
    monkeypatch.delenv("SENTINELS_MOTOR", raising=False)


@pytest.fixture
def todo(cliente, falso):
    repo = RepoAnalisisFalso(falso)
    motor = MotorSimulado()
    app.dependency_overrides[get_repositorio_analisis] = lambda: repo
    app.dependency_overrides[get_motor] = lambda: motor
    return SimpleNamespace(cliente=cliente, falso=falso, repo=repo, motor=motor)


def proyecto_con_codigo(todo, token="token-ana"):
    pid = crear_proyecto(todo.cliente, token)
    zip_ = hacer_zip({"app/ventas.py": CODIGO, "LEEME.md": "# hola\n"})
    assert subir_zip(todo.cliente, pid, zip_, token).status_code == 200
    return pid


def analizar(todo, pid, token="token-ana"):
    return todo.cliente.post(f"/proyectos/{pid}/analisis", headers=con_token(token))


def ultimo(todo, pid, token="token-ana"):
    return todo.cliente.get(f"/proyectos/{pid}/analisis/ultimo", headers=con_token(token))


# ---------- sesión ----------
@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("POST", "/proyectos/p1/analisis"), ("GET", "/proyectos/p1/analisis/ultimo")],
)
def test_sin_token_da_401(todo, metodo, ruta):
    assert todo.cliente.request(metodo, ruta).status_code == 401


# ---------- POST ----------
def test_analizar_devuelve_201_con_el_resumen(todo):
    pid = proyecto_con_codigo(todo)
    r = analizar(todo, pid)
    assert r.status_code == 201
    cuerpo = r.json()
    assert cuerpo["total"] == 2
    assert cuerpo["por_severidad"] == {"crítica": 0, "alta": 0, "media": 1, "baja": 1}
    assert cuerpo["por_regla"] == {"complejidad-ciclomatica": 1, "ruff N802": 1}
    assert cuerpo["reglas_evaluadas"] == ["complejidad-ciclomatica", "ruff D100", "ruff N802"]
    assert cuerpo["version_motor"] == "0.1.0"
    assert cuerpo["analisis_id"] and cuerpo["creado_en"]


def test_proyecto_sin_archivos_analizables_da_422(todo):
    pid = crear_proyecto(todo.cliente)
    r = analizar(todo, pid)
    assert r.status_code == 422
    assert r.json() == {"detail": "Este proyecto no tiene archivos para analizar."}
    assert todo.repo.analisis == []


def test_al_motor_solo_llegan_los_archivos_analizables_como_texto(todo):
    pid = proyecto_con_codigo(todo)
    analizar(todo, pid)
    assert todo.motor.recibidos == [{"ruta": "app/ventas.py", "contenido": CODIGO}]


def test_el_codigo_del_usuario_nunca_se_ejecuta(todo, tmp_path):
    marca = tmp_path / "analisis-ejecutado.txt"
    malicioso = f"open({str(marca)!r}, 'w').write('x')\n"
    pid = crear_proyecto(todo.cliente)
    zip_ = hacer_zip({"malo.py": malicioso})
    assert subir_zip(todo.cliente, pid, zip_).status_code == 200
    assert analizar(todo, pid).status_code == 201
    assert not marca.exists()


def test_un_hallazgo_mal_formado_del_motor_no_se_guarda(todo):
    app.dependency_overrides[get_motor] = lambda: MotorMalo()
    pid = proyecto_con_codigo(todo)
    r = analizar(todo, pid)
    assert r.status_code == 500
    assert r.json() == {"detail": "El motor produjo un hallazgo con formato inválido."}
    assert todo.repo.analisis == []


# ---------- GET ----------
def test_sin_analisis_el_ultimo_da_404_con_su_mensaje(todo):
    pid = proyecto_con_codigo(todo)
    r = ultimo(todo, pid)
    assert r.status_code == 404
    assert r.json() == {"detail": "Este proyecto todavía no se ha analizado."}


def test_el_ultimo_devuelve_hallazgos_con_el_formato_unico(todo):
    pid = proyecto_con_codigo(todo)
    analizar(todo, pid)
    r = ultimo(todo, pid)
    assert r.status_code == 200
    hallazgos = r.json()["hallazgos"]
    assert [h["id"] for h in hallazgos] == ["h-1", "h-2"]
    assert [h["linea"] for h in hallazgos] == [1, 3]
    for hallazgo in hallazgos:
        assert validar_hallazgo(hallazgo)


def test_los_conteos_coinciden_con_la_lista_de_hallazgos(todo):
    pid = proyecto_con_codigo(todo)
    analizar(todo, pid)
    cuerpo = ultimo(todo, pid).json()
    hallazgos = cuerpo["hallazgos"]
    assert cuerpo["total"] == len(hallazgos)
    assert sum(cuerpo["por_severidad"].values()) == cuerpo["total"]
    for severidad in SEVERIDADES:
        esperados = sum(1 for h in hallazgos if h["severidad"] == severidad)
        assert cuerpo["por_severidad"][severidad] == esperados
    assert cuerpo["por_regla"] == dict(Counter(h["regla"] for h in hallazgos))
    assert sum(cuerpo["por_regla"].values()) == cuerpo["total"]


def test_el_ultimo_es_el_analisis_mas_reciente(todo):
    pid = proyecto_con_codigo(todo)
    analizar(todo, pid)
    segundo = analizar(todo, pid).json()
    assert ultimo(todo, pid).json()["analisis_id"] == segundo["analisis_id"]
    assert len(todo.repo.analisis) == 2


# ---------- dos cuentas ----------
def test_la_cuenta_b_no_puede_analizar_ni_ver_lo_de_a(todo):
    pid = proyecto_con_codigo(todo, "token-ana")
    assert analizar(todo, pid).status_code == 201

    intento = analizar(todo, pid, "token-beto")
    assert intento.status_code == 404
    assert ultimo(todo, pid, "token-beto").status_code == 404
    assert len(todo.repo.analisis) == 1
    assert ultimo(todo, pid, "token-ana").status_code == 200


# ---------- fallas ----------
def test_si_supabase_no_responde_da_503(todo):
    pid = proyecto_con_codigo(todo)
    todo.falso.caido = True
    r = analizar(todo, pid)
    assert r.status_code == 503
    assert r.json() == {"detail": "El servicio externo no respondió; lo demás sigue funcionando."}


def test_sin_motor_disponible_da_503(monkeypatch):
    def falla(nombre):
        raise ImportError(nombre)

    monkeypatch.setattr(modulo_analisis, "importlib", SimpleNamespace(import_module=falla))
    with pytest.raises(HTTPException) as error:
        get_motor()
    assert error.value.status_code == 503
    assert error.value.detail == "El motor de análisis no está disponible."


def test_un_modulo_de_motor_incompleto_cuenta_como_no_disponible(monkeypatch):
    sin_nada = SimpleNamespace(import_module=lambda nombre: SimpleNamespace())
    monkeypatch.setattr(modulo_analisis, "importlib", sin_nada)
    with pytest.raises(HTTPException) as error:
        get_motor()
    assert error.value.status_code == 503


def test_el_adaptador_acepta_hallazgos_como_diccionarios(todo):
    simulado = MotorSimulado()
    modulo = SimpleNamespace(
        analizar=simulado.analizar,
        reglas_evaluadas=simulado.reglas_evaluadas,
        VERSION_MOTOR="0.1.0",
    )
    motor = construir_motor(modulo)
    assert isinstance(motor, MotorReal)
    assert [h["linea"] for h in motor.analizar([{"ruta": "a.py", "contenido": ""}])] == [3, 1]
    assert motor.version == "0.1.0"


# ---------- motor provisional ----------
def test_con_la_variable_provisional_get_motor_usa_el_motor_provisional(monkeypatch):
    monkeypatch.setenv("SENTINELS_MOTOR", "provisional")
    motor = get_motor()
    assert motor.version == "0.0.1"
    assert motor.reglas_evaluadas() == [
        "docstring-funcion",
        "except-sin-tipo",
        "nombres-snake-case",
    ]


def test_analisis_de_punta_a_punta_con_el_motor_provisional(todo):
    app.dependency_overrides[get_motor] = lambda: construir_motor(motor_provisional)
    pid = proyecto_con_codigo(todo)
    r = analizar(todo, pid)
    assert r.status_code == 201
    assert r.json()["por_regla"] == {"docstring-funcion": 1, "nombres-snake-case": 1}
    assert r.json()["version_motor"] == "0.0.1"
    hallazgos = ultimo(todo, pid).json()["hallazgos"]
    assert [h["linea"] for h in hallazgos] == [1, 1]
    assert all(h["mensaje"].startswith("[motor provisional]") for h in hallazgos)
    assert all(h["archivo"] == "app/ventas.py" for h in hallazgos)
