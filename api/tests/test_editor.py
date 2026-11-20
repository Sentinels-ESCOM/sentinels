"""Editor de código (SP8-A32.1, S033-P4): leer y guardar archivos con versiones.

GET  /proyectos/{id}/archivos/contenido?ruta=  ·  PUT /proyectos/{id}/archivos/contenido
GET  /proyectos/{id}/versiones  ·  `version` en GET /proyectos/{id}/archivos  ·  `origen` de las cargas.

Sin red ni llave. El SupabaseFalso filtra por dueño como la RLS y emula guardar_archivo_editor y
registrar_carga_codigo de la migración 20261111200000. Los esperados se escriben a mano.
"""

import re
from pathlib import Path

import pytest

from tests.conftest import con_token, hacer_zip

ANA = con_token("token-ana")
BETO = con_token("token-beto")
PA = "aaaaaaaa-0000-4000-8000-000000000001"
PB = "bbbbbbbb-0000-4000-8000-000000000001"

ORIGINAL = "x = 1\n"
NUEVO = "x = 2\ny = 3\n"


def ruta_contenido(pid=PA):
    return f"/proyectos/{pid}/archivos/contenido"


@pytest.fixture
def con_codigo(falso):
    falso.agregar_proyecto("ana-id", PA)
    falso.agregar_proyecto("beto-id", PB)
    falso.reemplazar_archivos("token-ana", "ana-id", PA, [
        {"ruta": "app.py", "contenido": ORIGINAL, "lineas": 1, "analizable": True},
        {"ruta": "notas.txt", "contenido": "hola", "lineas": 1, "analizable": False},
    ])
    falso.reemplazar_archivos("token-beto", "beto-id", PB, [
        {"ruta": "beto.py", "contenido": "secreto = 1\n", "lineas": 1, "analizable": True},
    ])
    return falso


def guardar(cliente, contenido=NUEVO, version=1, ruta="app.py", pid=PA, headers=ANA):
    return cliente.put(ruta_contenido(pid), json={"ruta": ruta, "contenido": contenido, "version": version},
                       headers=headers)


def foto(falso):
    """Lo que puede cambiar un guardado: contenido de archivos, versiones guardadas y versión."""
    return (
        {pid: [(f["ruta"], f["contenido"], f["lineas"]) for f in filas] for pid, filas in falso.archivos.items()},
        list(falso.archivos_versiones),
        {f["id"]: f.get("version_codigo", 1) for f in falso.filas},
    )


# --- Leer ---------------------------------------------------------------------------------------


def test_leer_el_contenido_de_un_archivo_propio(cliente, con_codigo):
    r = cliente.get(ruta_contenido(), params={"ruta": "app.py"}, headers=ANA)

    assert r.status_code == 200
    assert r.json() == {"ruta": "app.py", "contenido": ORIGINAL, "lineas": 1, "analizable": True, "version": 1}


def test_ruta_que_no_es_del_proyecto_da_404(cliente, con_codigo):
    for ruta in ("otro.py", "beto.py"):
        r = cliente.get(ruta_contenido(), params={"ruta": ruta}, headers=ANA)
        assert r.status_code == 404
        assert r.json() == {"codigo": "no_encontrado", "mensaje": "Archivo no encontrado en el proyecto."}


def test_sin_sesion_401(cliente, con_codigo):
    assert cliente.get(ruta_contenido(), params={"ruta": "app.py"}).status_code == 401
    assert cliente.put(ruta_contenido(), json={"ruta": "app.py", "contenido": NUEVO, "version": 1}).status_code == 401


# --- Guardar ------------------------------------------------------------------------------------


def test_guardar_sube_la_version_y_la_anterior_queda_en_archivos_versiones(cliente, con_codigo):
    r = guardar(cliente)

    assert r.status_code == 200
    assert r.json() == {"ruta": "app.py", "lineas": 2, "version": 2}
    leido = cliente.get(ruta_contenido(), params={"ruta": "app.py"}, headers=ANA).json()
    assert (leido["contenido"], leido["lineas"], leido["version"]) == (NUEVO, 2, 2)
    assert [(v["version"], v["ruta"], v["contenido"], v["lineas"], v["owner_id"])
            for v in con_codigo.archivos_versiones] == [(1, "app.py", ORIGINAL, 1, "ana-id")]


def test_dos_guardados_seguidos_y_la_lista_de_versiones(cliente, con_codigo):
    assert guardar(cliente, version=1).status_code == 200
    assert guardar(cliente, contenido="x = 3\n", version=2).status_code == 200

    r = cliente.get(f"/proyectos/{PA}/versiones", headers=ANA)

    assert r.status_code == 200
    datos = r.json()
    assert datos["version_actual"] == 3
    assert [(v["version"], v["archivos"]) for v in datos["versiones"]] == [(2, ["app.py"]), (1, ["app.py"])]
    assert all(v["guardado_en"] for v in datos["versiones"])


def test_version_vieja_da_409_y_nada_cambia(cliente, con_codigo):
    assert guardar(cliente, version=1).status_code == 200
    antes = foto(con_codigo)

    r = guardar(cliente, contenido="x = 99\n", version=1)

    assert r.status_code == 409
    assert r.json() == {
        "codigo": "entrada_invalida",
        "mensaje": "Alguien guardó otra versión de este código mientras editabas. Recarga para ver la última antes de guardar.",
    }
    assert foto(con_codigo) == antes


@pytest.mark.parametrize(
    "ruta, contenido, mensaje",
    [
        ("app.py", "a" * (200 * 1024 + 1), "El archivo pesa más de 200 KB."),
        ("app.py", "x = 1\x00\n", "El código contiene caracteres no permitidos."),
        ("notas.txt", "hola\n", "Solo se pueden editar archivos .py."),
        ("nuevo.py", "x = 1\n", "La ruta no es un archivo del proyecto."),
    ],
    ids=["mas_de_200_kb", "byte_nulo", "no_es_py", "ruta_inexistente"],
)
def test_422_y_nada_cambia(cliente, con_codigo, ruta, contenido, mensaje):
    antes = foto(con_codigo)

    r = guardar(cliente, contenido=contenido, ruta=ruta)

    assert r.status_code == 422
    assert r.json() == {"codigo": "entrada_invalida", "mensaje": mensaje}
    assert foto(con_codigo) == antes


def test_exactamente_200_kb_si_se_guarda(cliente, con_codigo):
    assert guardar(cliente, contenido="a" * (200 * 1024)).status_code == 200


# --- Leer una versión anterior (SP9-A20.2) ------------------------------------------------------


def ruta_version(version, pid=PA):
    return f"/proyectos/{pid}/versiones/{version}/contenido"


def test_el_dueno_lee_la_version_1_tras_un_guardado(cliente, con_codigo):
    assert guardar(cliente).status_code == 200

    r = cliente.get(ruta_version(1), params={"ruta": "app.py"}, headers=ANA)

    assert r.status_code == 200
    assert r.json() == {
        "version": 1, "ruta": "app.py", "contenido": ORIGINAL, "lineas": 1,
        "guardado_en": "2026-11-11T20:00:00Z",
    }


def test_cada_version_devuelve_lo_que_habia_en_ella(cliente, con_codigo):
    assert guardar(cliente, contenido=NUEVO, version=1).status_code == 200
    assert guardar(cliente, contenido="x = 3\n", version=2).status_code == 200

    v1 = cliente.get(ruta_version(1), params={"ruta": "app.py"}, headers=ANA).json()
    v2 = cliente.get(ruta_version(2), params={"ruta": "app.py"}, headers=ANA).json()

    assert (v1["contenido"], v1["lineas"]) == (ORIGINAL, 1)
    assert (v2["contenido"], v2["lineas"]) == (NUEVO, 2)


@pytest.mark.parametrize(
    "version, ruta",
    [(99, "app.py"), (1, "otro.py"), (1, "notas.txt"), (3, "app.py"), (0, "app.py")],
    ids=["version_inexistente", "ruta_inexistente", "ruta_sin_copia", "version_actual_sin_copia", "version_cero"],
)
def test_version_o_ruta_inexistente_da_404(cliente, con_codigo, version, ruta):
    guardar(cliente, version=1)
    guardar(cliente, contenido="x = 3\n", version=2)

    r = cliente.get(ruta_version(version), params={"ruta": ruta}, headers=ANA)

    assert r.status_code == 404
    assert r.json() == {"codigo": "no_encontrado", "mensaje": "Esa versión del archivo no existe en el proyecto."}


def test_leer_una_version_sin_sesion_da_401_y_sin_ruta_422(cliente, con_codigo):
    assert cliente.get(ruta_version(1), params={"ruta": "app.py"}).status_code == 401
    assert cliente.get(ruta_version(1), headers=ANA).status_code == 422
    assert cliente.get(ruta_version("abc"), params={"ruta": "app.py"}, headers=ANA).status_code == 422


def test_leer_una_version_no_cambia_ninguna_fila(cliente, con_codigo):
    guardar(cliente)
    antes = foto(con_codigo)

    cliente.get(ruta_version(1), params={"ruta": "app.py"}, headers=ANA)

    assert foto(con_codigo) == antes


# --- Negativa con dos cuentas -------------------------------------------------------------------


def test_negativa_beto_no_lee_ni_guarda_en_el_proyecto_de_ana_y_no_cambia_ninguna_fila(cliente, con_codigo):
    antes = foto(con_codigo)

    leer = cliente.get(ruta_contenido(PA), params={"ruta": "app.py"}, headers=BETO)
    escribir = guardar(cliente, contenido="robado = 1\n", version=1, pid=PA, headers=BETO)
    versiones = cliente.get(f"/proyectos/{PA}/versiones", headers=BETO)

    assert (leer.status_code, escribir.status_code, versiones.status_code) == (404, 404, 404)
    assert "x = 1" not in leer.text
    assert foto(con_codigo) == antes
    # Contado: las filas de Ana siguen iguales y no hay ninguna versión nueva.
    assert con_codigo.archivos[PA][0]["contenido"] == ORIGINAL
    assert len(con_codigo.archivos_versiones) == 0


def test_beto_tampoco_lo_logra_saltandose_la_ruta(con_codigo):
    """Aunque la API no revisara el dueño, la función de la base no ve el proyecto ajeno."""
    from app.supabase import ArchivoEditorNoEncontrado

    with pytest.raises(ArchivoEditorNoEncontrado):
        con_codigo.guardar_archivo_editor("token-beto", PA, "app.py", "robado = 1\n", 1, 1)
    assert con_codigo.archivos[PA][0]["contenido"] == ORIGINAL
    assert con_codigo.archivos_versiones == []


def test_negativa_beto_pide_la_version_del_proyecto_de_ana_y_da_404_sin_cambiar_nada(cliente, con_codigo):
    assert guardar(cliente).status_code == 200  # Ana guarda: existe la copia de la versión 1
    antes = foto(con_codigo)

    r = cliente.get(ruta_version(1, PA), params={"ruta": "app.py"}, headers=BETO)
    # El mismo mensaje que una versión inexistente de su propio proyecto: no revela que exista.
    propia = cliente.get(ruta_version(99, PB), params={"ruta": "beto.py"}, headers=BETO)

    assert r.status_code == 404
    assert r.json()["codigo"] == "no_encontrado"
    assert "x = 1" not in r.text
    assert propia.status_code == 404
    assert foto(con_codigo) == antes
    assert len(con_codigo.archivos_versiones) == 1  # la copia de Ana sigue ahí, intacta
    assert con_codigo.archivos_versiones[0]["contenido"] == ORIGINAL


def test_beto_tampoco_lee_la_version_de_ana_saltandose_la_ruta(cliente, con_codigo):
    """Aunque la API no revisara el dueño, el filtro por dueño de la RLS no le deja ver la copia."""
    guardar(cliente)

    assert con_codigo.leer_version_archivo("token-beto", PA, 1, "app.py") is None
    assert con_codigo.leer_version_archivo("token-ana", PA, 1, "app.py")["contenido"] == ORIGINAL


# --- El análisis lee lo guardado ----------------------------------------------------------------


def test_el_analisis_despues_de_guardar_lee_el_contenido_nuevo(cliente, con_codigo):
    con_eval = "def f(x):\n    return eval(x)\n"
    antes = cliente.post(f"/proyectos/{PA}/analisis", headers=ANA)
    assert antes.status_code == 201
    assert "regla propia eval-dato-externo" not in antes.json()["por_regla"]

    assert guardar(cliente, contenido=con_eval).status_code == 200
    despues = cliente.post(f"/proyectos/{PA}/analisis", headers=ANA)

    assert despues.status_code == 201
    assert despues.json()["por_regla"]["regla propia eval-dato-externo"] == 1


# --- Lista de archivos, cargas y origen ---------------------------------------------------------


def test_la_lista_de_archivos_trae_la_version_del_proyecto(cliente, con_codigo):
    guardar(cliente)
    r = cliente.get(f"/proyectos/{PA}/archivos", headers=ANA)

    assert r.status_code == 200
    assert r.json()["version"] == 2
    assert [a["ruta"] for a in r.json()["archivos"]] == ["app.py", "notas.txt"]


def test_el_pegado_guarda_el_origen_y_solo_sube_la_version_si_ya_habia_codigo(cliente, falso):
    falso.agregar_proyecto("ana-id", PA)

    primero = cliente.post(f"/proyectos/{PA}/pegado", json={"nombre_archivo": "tarea.py", "codigo": "a = 1\n"},
                           headers=ANA)
    assert primero.status_code == 200
    proyecto = next(f for f in falso.filas if f["id"] == PA)
    assert (proyecto["origen"], proyecto["version_codigo"]) == ("tarea.py", 1)

    segundo = cliente.post(f"/proyectos/{PA}/pegado", json={"nombre_archivo": "otra.py", "codigo": "b = 2\n"},
                           headers=ANA)
    assert segundo.status_code == 200
    assert (proyecto["origen"], proyecto["version_codigo"]) == ("otra.py", 2)


def test_el_zip_guarda_su_nombre_como_origen(cliente, falso):
    falso.agregar_proyecto("ana-id", PA)

    r = cliente.post(f"/proyectos/{PA}/zip", files={"archivo": ("punto-de-venta.zip", hacer_zip({"a.py": "a = 1\n"}))},
                     headers=ANA)

    assert r.status_code == 200
    assert next(f for f in falso.filas if f["id"] == PA)["origen"] == "punto-de-venta.zip"


@pytest.mark.parametrize(
    "repo, url, esperado",
    [
        ("o/r", None, "o/r"),
        (None, "https://github.com/luis/bot-insc", "luis/bot-insc"),
        (None, "https://github.com/luis/bot-insc.git", "luis/bot-insc"),
        (None, "https://github.com/luis/bot-insc/tree/main", "luis/bot-insc"),
    ],
)
def test_el_origen_de_github_es_owner_repo(repo, url, esperado):
    from app.rutas.github import origen_github

    assert origen_github(repo, url) == esperado


def test_el_inicio_devuelve_el_origen(cliente, falso):
    falso.agregar_proyecto("ana-id", PA)
    cliente.post(f"/proyectos/{PA}/pegado", json={"nombre_archivo": "grafos.py", "codigo": "a = 1\n"}, headers=ANA)

    proyecto = cliente.get("/inicio", headers=ANA).json()["proyectos"][0]

    assert proyecto["origen"] == "grafos.py"


# --- §5.1: el código editado es dato ------------------------------------------------------------

PELIGROSAS = re.compile(
    r"\b(exec|eval|compile|__import__|importlib|runpy|subprocess|ast\.parse|os\.system)\b"
)
IMPORTS_PERMITIDOS = {"typing", "fastapi", "pydantic", "app.auth", "app.deps", "app.modelos", "app.supabase",
                      "app.rutas.carga"}


def lineas_peligrosas(texto: str) -> list[str]:
    """Las líneas que interpretarían el contenido: llamadas peligrosas o imports fuera de la lista."""
    malas = []
    for linea in texto.splitlines():
        limpia = linea.split("#", 1)[0]
        if PELIGROSAS.search(limpia):
            malas.append(linea.strip())
            continue
        m = re.match(r"\s*(?:from\s+(\S+)\s+import|import\s+(\S+))", limpia)
        if m and (m.group(1) or m.group(2)) not in IMPORTS_PERMITIDOS:
            malas.append(linea.strip())
    return malas


def test_control_positivo_el_grep_si_encuentra_lo_sembrado():
    sembrado = "contenido = cuerpo.contenido\nexec(contenido)\nimport importlib\nimport os\n"

    assert lineas_peligrosas(sembrado) == ["exec(contenido)", "import importlib", "import os"]


def test_editor_py_no_importa_ni_ejecuta_el_contenido():
    fuente = Path(__file__).resolve().parents[1] / "app" / "rutas" / "editor.py"

    assert lineas_peligrosas(fuente.read_text(encoding="utf-8")) == []


def test_lo_nuevo_de_supabase_py_no_ejecuta_el_contenido():
    import inspect

    from app.supabase import ClienteSupabase

    for nombre in ("version_codigo", "guardar_archivo_editor", "registrar_carga_codigo", "listar_versiones",
                   "leer_version_archivo"):
        assert lineas_peligrosas(inspect.getsource(getattr(ClienteSupabase, nombre))) == [], nombre


# --- Peticiones reales del cliente (sin red) ----------------------------------------------------


def _cliente(respuesta, vistas):
    import httpx

    from app.supabase import ClienteSupabase

    def guardar_peticion(peticion):
        vistas.append(peticion)
        return respuesta(peticion)

    return ClienteSupabase("https://ejemplo.supabase.co", "llave-anon", transporte=httpx.MockTransport(guardar_peticion))


def test_guardar_llama_a_la_rpc_con_el_token_y_el_cuerpo_exacto():
    import json

    import httpx

    vistas = []
    c = _cliente(lambda r: httpx.Response(200, json=4), vistas)

    assert c.guardar_archivo_editor("tok-ana", PA, "app.py", NUEVO, 2, 3) == 4
    p = vistas[0]
    assert (p.method, p.url.path) == ("POST", "/rest/v1/rpc/guardar_archivo_editor")
    assert p.headers["Authorization"] == "Bearer tok-ana"
    assert json.loads(p.content) == {
        "p_proyecto_id": PA, "p_ruta": "app.py", "p_contenido": NUEVO, "p_lineas": 2, "p_version_esperada": 3,
    }


@pytest.mark.parametrize("codigo, error", [("PT409", "VersionCodigoCambio"), ("PT404", "ArchivoEditorNoEncontrado")])
def test_guardar_traduce_los_sqlstate_de_la_funcion(codigo, error):
    import httpx

    import app.supabase as modulo

    c = _cliente(lambda r: httpx.Response(int(codigo[2:]), json={"code": codigo, "message": "x"}), [])

    with pytest.raises(getattr(modulo, error)):
        c.guardar_archivo_editor("tok", PA, "app.py", NUEVO, 2, 1)


def test_guardar_con_otro_error_de_la_base_es_error_supabase_sin_texto_crudo():
    import httpx

    from app.supabase import ErrorSupabase

    c = _cliente(lambda r: httpx.Response(500, text='{"code":"XX000","message":"detalle interno"}'), [])

    with pytest.raises(ErrorSupabase) as error:
        c.guardar_archivo_editor("tok", PA, "app.py", NUEVO, 2, 1)
    assert "detalle interno" not in str(error.value)


def test_registrar_carga_y_leer_version_y_versiones():
    import json
    from urllib.parse import parse_qsl

    import httpx

    def responder(p):
        if p.url.path.endswith("/rpc/registrar_carga_codigo"):
            return httpx.Response(200, json=2)
        if p.url.path == "/rest/v1/proyectos":
            return httpx.Response(200, json=[{"version_codigo": 5}])
        return httpx.Response(200, json=[{"version": 4, "ruta": "a.py", "guardado_en": "2026-11-11T20:00:00Z"}])

    vistas = []
    c = _cliente(responder, vistas)

    assert c.registrar_carga_codigo("tok", PA, "x.zip") == 2
    assert json.loads(vistas[0].content) == {"p_proyecto_id": PA, "p_origen": "x.zip"}
    assert c.version_codigo("tok", PA) == 5
    assert dict(parse_qsl(vistas[1].url.query.decode())) == {"id": f"eq.{PA}", "select": "version_codigo"}
    assert c.listar_versiones("tok", PA) == [{"version": 4, "ruta": "a.py", "guardado_en": "2026-11-11T20:00:00Z"}]
    assert vistas[2].url.path == "/rest/v1/archivos_versiones"
    assert dict(parse_qsl(vistas[2].url.query.decode())) == {
        "proyecto_id": f"eq.{PA}", "select": "version,ruta,guardado_en", "order": "version.desc,ruta.asc",
    }


def test_control_positivo_el_grep_ve_una_lectura_de_version_que_ejecuta_el_contenido():
    """La ruta nueva se vigila con el mismo grep: una variante que interpretara el texto sí sale."""
    sembrado = (
        "def leer_version(version, ruta):\n"
        "    fila = supabase.leer_version_archivo(t, p, version, ruta)\n"
        "    return eval(fila['contenido'])\n"
    )

    assert lineas_peligrosas(sembrado) == ["return eval(fila['contenido'])"]


def test_leer_version_archivo_pide_version_y_ruta_con_el_token_del_usuario():
    from urllib.parse import parse_qsl

    import httpx

    vistas = []
    fila = {"version": 1, "ruta": "app.py", "contenido": ORIGINAL, "lineas": 1, "guardado_en": "2026-11-11T20:00:00Z"}
    c = _cliente(lambda r: httpx.Response(200, json=[fila]), vistas)

    assert c.leer_version_archivo("tok-ana", PA, 1, "app.py") == fila
    p = vistas[0]
    assert (p.method, p.url.path) == ("GET", "/rest/v1/archivos_versiones")
    assert p.headers["Authorization"] == "Bearer tok-ana"
    assert dict(parse_qsl(p.url.query.decode())) == {
        "proyecto_id": f"eq.{PA}", "version": "eq.1", "ruta": "eq.app.py",
        "select": "version,ruta,contenido,lineas,guardado_en", "limit": "1",
    }


def test_leer_version_archivo_sin_filas_es_none_y_con_otro_error_es_error_supabase():
    import httpx

    from app.supabase import ErrorSupabase

    assert _cliente(lambda r: httpx.Response(200, json=[]), []).leer_version_archivo("tok", PA, 1, "app.py") is None
    with pytest.raises(ErrorSupabase) as error:
        _cliente(lambda r: httpx.Response(500, text="detalle interno"), []).leer_version_archivo("tok", PA, 1, "a.py")
    assert "detalle interno" not in str(error.value)
