from tests.conftest import con_token


def test_crear_sin_token_da_401(cliente):
    r = cliente.post("/proyectos", json={"nombre": "Mi proyecto"})
    assert r.status_code == 401
    assert r.json() == {"codigo": "sin_sesion", "mensaje": "Inicia sesión para continuar."}


def test_listar_sin_token_da_401(cliente):
    assert cliente.get("/proyectos").status_code == 401


def test_token_invalido_da_401(cliente):
    r = cliente.get("/proyectos", headers=con_token("token-falso"))
    assert r.status_code == 401


def test_esquema_distinto_de_bearer_da_401(cliente):
    r = cliente.get("/proyectos", headers={"Authorization": "Basic abc"})
    assert r.status_code == 401


def test_crear_proyecto_devuelve_201_y_no_expone_owner_id(cliente):
    r = cliente.post(
        "/proyectos",
        json={"nombre": "  Tienda  ", "descripcion": "Prueba"},
        headers=con_token("token-ana"),
    )
    assert r.status_code == 201
    cuerpo = r.json()
    assert cuerpo["nombre"] == "Tienda"
    assert cuerpo["descripcion"] == "Prueba"
    assert cuerpo["id"] == "p1"
    assert "owner_id" not in cuerpo


def test_crear_sin_descripcion_es_valido(cliente):
    r = cliente.post("/proyectos", json={"nombre": "Solo nombre"}, headers=con_token("token-ana"))
    assert r.status_code == 201
    assert r.json()["descripcion"] is None


def test_nombre_vacio_da_422_con_detail_en_texto(cliente):
    r = cliente.post("/proyectos", json={"nombre": "   "}, headers=con_token("token-ana"))
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert isinstance(r.json()["mensaje"], str)
    assert "nombre" in r.json()["mensaje"]


def test_nombre_demasiado_largo_da_422(cliente):
    r = cliente.post("/proyectos", json={"nombre": "x" * 101}, headers=con_token("token-ana"))
    assert r.status_code == 422


def test_listar_vacio(cliente):
    r = cliente.get("/proyectos", headers=con_token("token-ana"))
    assert r.status_code == 200
    assert r.json() == {"proyectos": []}


def test_dos_cuentas_no_ven_los_proyectos_de_la_otra(cliente):
    cliente.post("/proyectos", json={"nombre": "De Ana"}, headers=con_token("token-ana"))
    cliente.post("/proyectos", json={"nombre": "De Beto"}, headers=con_token("token-beto"))
    de_ana = cliente.get("/proyectos", headers=con_token("token-ana")).json()["proyectos"]
    de_beto = cliente.get("/proyectos", headers=con_token("token-beto")).json()["proyectos"]
    assert [p["nombre"] for p in de_ana] == ["De Ana"]
    assert [p["nombre"] for p in de_beto] == ["De Beto"]


def test_listar_devuelve_el_mas_reciente_primero(cliente):
    for nombre in ("Primero", "Segundo"):
        cliente.post("/proyectos", json={"nombre": nombre}, headers=con_token("token-ana"))
    nombres = [
        p["nombre"]
        for p in cliente.get("/proyectos", headers=con_token("token-ana")).json()["proyectos"]
    ]
    assert nombres == ["Segundo", "Primero"]


def test_si_supabase_no_responde_da_503_en_español(cliente, falso):
    falso.caido = True
    r = cliente.get("/proyectos", headers=con_token("token-ana"))
    assert r.status_code == 503
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }
