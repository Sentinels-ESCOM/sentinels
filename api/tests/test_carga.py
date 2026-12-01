"""Zip, pegado y lista de archivos (SP3-A01.4, A01.5 y A03.1). Sin red: Supabase es simulado."""

import pytest

from tests.conftest import con_token, crear_proyecto, hacer_zip, subir_zip

CODIGO = "def saludar():\n    return 'hola'\n\nsaludar()\n"


# ---------- zip ----------
def test_zip_limpio_se_acepta_y_se_guarda_como_texto(cliente, falso):
    pid = crear_proyecto(cliente)
    r = subir_zip(cliente, pid, hacer_zip({"app/main.py": CODIGO, "LEEME.md": "# hola\n"}))
    assert r.status_code == 200
    archivos = {a["ruta"]: a for a in r.json()["archivos"]}
    assert archivos["app/main.py"] == {"ruta": "app/main.py", "lineas": 4, "analizable": True}
    assert archivos["LEEME.md"]["analizable"] is False
    guardado = {f["ruta"]: f for f in falso.archivos[pid]}
    assert guardado["app/main.py"]["contenido"] == CODIGO
    assert guardado["app/main.py"]["owner_id"] == "ana-id"


def test_zip_con_ruta_peligrosa_da_422_y_no_guarda_nada(cliente, falso):
    pid = crear_proyecto(cliente)
    r = subir_zip(cliente, pid, hacer_zip({"../evil.py": "print('x')\n"}))
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert isinstance(r.json()["mensaje"], str) and r.json()["mensaje"]
    assert pid not in falso.archivos


def test_archivo_que_no_es_zip_da_422(cliente):
    pid = crear_proyecto(cliente)
    assert subir_zip(cliente, pid, b"esto no es un zip").status_code == 422


def test_zip_mas_grande_que_el_limite_da_422(cliente, monkeypatch):
    monkeypatch.setenv("SENTINELS_MAX_ZIP_SIZE_BYTES", "100")
    pid = crear_proyecto(cliente)
    r = subir_zip(cliente, pid, hacer_zip({"a.py": "x = 1\n" * 500}))
    assert r.status_code == 422


def test_subir_otro_zip_reemplaza_el_codigo_anterior(cliente, falso):
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"a.py": "a = 1\n", "b.py": "b = 2\n"}))
    subir_zip(cliente, pid, hacer_zip({"c.py": "c = 3\n"}))
    assert [f["ruta"] for f in falso.archivos[pid]] == ["c.py"]


def test_el_codigo_del_zip_nunca_se_ejecuta(cliente, tmp_path):
    marca = tmp_path / "ejecutado.txt"
    malicioso = f"open({str(marca)!r}, 'w').write('x')\n"
    pid = crear_proyecto(cliente)
    r = subir_zip(cliente, pid, hacer_zip({"malo.py": malicioso}))
    assert r.status_code == 200
    assert not marca.exists()


def test_zip_a_proyecto_ajeno_da_404(cliente, falso):
    pid = crear_proyecto(cliente, "token-ana")
    r = subir_zip(cliente, pid, hacer_zip({"a.py": "a = 1\n"}), token="token-beto")
    assert r.status_code == 404
    assert pid not in falso.archivos


def test_zip_sin_token_da_401(cliente):
    r = cliente.post(
        "/proyectos/p1/zip", files={"archivo": ("p.zip", hacer_zip({"a.py": "a = 1\n"}))}
    )
    assert r.status_code == 401


# ---------- archivos ----------
def test_listar_archivos_no_trae_el_contenido_y_va_ordenado(cliente):
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"z.py": "z = 1\n", "a.py": "a = 1\n"}))
    r = cliente.get(f"/proyectos/{pid}/archivos", headers=con_token("token-ana"))
    assert r.status_code == 200
    lista = r.json()["archivos"]
    assert [a["ruta"] for a in lista] == ["a.py", "z.py"]
    assert set(lista[0]) == {"ruta", "lineas", "analizable"}


def test_proyecto_sin_codigo_lista_vacia(cliente):
    pid = crear_proyecto(cliente)
    r = cliente.get(f"/proyectos/{pid}/archivos", headers=con_token("token-ana"))
    # S033-P4: campo nuevo `version` (un proyecto nuevo está en la versión 1).
    assert r.json() == {"archivos": [], "version": 1}


# ---------- dos cuentas ----------
def test_una_cuenta_no_ve_ni_borra_lo_de_la_otra(cliente, falso):
    pid = crear_proyecto(cliente, "token-ana", "De Ana")
    subir_zip(cliente, pid, hacer_zip({"a.py": "a = 1\n"}))

    ver = cliente.get(f"/proyectos/{pid}/archivos", headers=con_token("token-beto"))
    assert ver.status_code == 404
    borrar = cliente.delete(f"/proyectos/{pid}", headers=con_token("token-beto"))
    assert borrar.status_code == 404

    de_ana = cliente.get("/proyectos", headers=con_token("token-ana")).json()["proyectos"]
    assert [p["id"] for p in de_ana] == [pid]
    assert len(falso.archivos[pid]) == 1


# ---------- borrar ----------
def test_borrar_proyecto_borra_archivos_y_contexto(cliente, falso):
    pid = crear_proyecto(cliente)
    subir_zip(cliente, pid, hacer_zip({"a.py": "a = 1\n"}))
    cliente.put(
        f"/proyectos/{pid}/contexto", json={"texto": "regla"}, headers=con_token("token-ana")
    )
    r = cliente.delete(f"/proyectos/{pid}", headers=con_token("token-ana"))
    assert r.status_code == 204
    assert r.content == b""
    assert pid not in falso.archivos and pid not in falso.contextos
    assert cliente.get("/proyectos", headers=con_token("token-ana")).json() == {"proyectos": []}


def test_borrar_proyecto_inexistente_da_404(cliente):
    r = cliente.delete("/proyectos/no-existe", headers=con_token("token-ana"))
    assert r.status_code == 404


# ---------- pegado ----------
def test_pegado_guarda_un_py_con_su_conteo_de_lineas(cliente, falso):
    pid = crear_proyecto(cliente)
    r = cliente.post(
        f"/proyectos/{pid}/pegado",
        json={"nombre_archivo": "login.py", "codigo": CODIGO},
        headers=con_token("token-ana"),
    )
    assert r.status_code == 200
    assert r.json() == {"archivos": [{"ruta": "login.py", "lineas": 4, "analizable": True}]}
    assert falso.archivos[pid][0]["contenido"] == CODIGO


@pytest.mark.parametrize(
    "cuerpo",
    [
        {"nombre_archivo": "login.py", "codigo": ""},
        {"nombre_archivo": "login.py", "codigo": "   \n  "},
        {"nombre_archivo": "login.py", "codigo": "x" * (200 * 1024 + 1)},
        {"nombre_archivo": "login.txt", "codigo": CODIGO},
        {"nombre_archivo": "../login.py", "codigo": CODIGO},
        {"nombre_archivo": "carpeta/login.py", "codigo": CODIGO},
        {"nombre_archivo": "login.py", "codigo": "a = 1\x00\n"},
    ],
)
def test_pegado_invalido_da_422_con_detail_en_texto(cliente, cuerpo):
    pid = crear_proyecto(cliente)
    r = cliente.post(f"/proyectos/{pid}/pegado", json=cuerpo, headers=con_token("token-ana"))
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert isinstance(r.json()["mensaje"], str)


def test_pegado_justo_en_el_limite_se_acepta(cliente):
    pid = crear_proyecto(cliente)
    codigo = "x" * (200 * 1024)
    r = cliente.post(
        f"/proyectos/{pid}/pegado",
        json={"nombre_archivo": "grande.py", "codigo": codigo},
        headers=con_token("token-ana"),
    )
    assert r.status_code == 200


def test_el_codigo_pegado_nunca_se_ejecuta(cliente, tmp_path):
    marca = tmp_path / "pegado-ejecutado.txt"
    pid = crear_proyecto(cliente)
    r = cliente.post(
        f"/proyectos/{pid}/pegado",
        json={"nombre_archivo": "malo.py", "codigo": f"open({str(marca)!r}, 'w').write('x')\n"},
        headers=con_token("token-ana"),
    )
    assert r.status_code == 200
    assert not marca.exists()


def test_pegado_a_proyecto_ajeno_da_404(cliente, falso):
    pid = crear_proyecto(cliente, "token-ana")
    r = cliente.post(
        f"/proyectos/{pid}/pegado",
        json={"nombre_archivo": "a.py", "codigo": CODIGO},
        headers=con_token("token-beto"),
    )
    assert r.status_code == 404
    assert pid not in falso.archivos


# ---------- sin sesión ----------
@pytest.mark.parametrize(
    ("metodo", "ruta", "extra"),
    [
        ("GET", "/proyectos/p1/archivos", {}),
        ("DELETE", "/proyectos/p1", {}),
        ("POST", "/proyectos/p1/pegado", {"json": {"nombre_archivo": "a.py", "codigo": "x"}}),
    ],
)
def test_rutas_de_carga_sin_token_dan_401(cliente, metodo, ruta, extra):
    assert cliente.request(metodo, ruta, **extra).status_code == 401


def test_si_supabase_no_responde_el_zip_da_503(cliente, falso):
    pid = crear_proyecto(cliente)
    falso.caido = True
    r = subir_zip(cliente, pid, hacer_zip({"a.py": "a = 1\n"}))
    assert r.status_code == 503
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }
