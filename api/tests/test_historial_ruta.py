"""GET /proyectos/{id}/analisis: lista de análisis del más nuevo al más viejo (SP9-A03.1).

Sin red ni llaves: Supabase simulado en memoria (fixture `falso`). Escrito en la S017.
"""

from tests.conftest import con_token, crear_proyecto, hacer_zip, subir_zip

CON_DEFECTOS = "def leer():\n    try:\n        return 1\n    except:\n        return 0\n"


def _analizar(cliente, pid, token="token-ana"):
    return cliente.post(f"/proyectos/{pid}/analisis", headers=con_token(token))


def _listar(cliente, pid, token="token-ana"):
    return cliente.get(f"/proyectos/{pid}/analisis", headers=con_token(token))


def test_la_lista_va_del_mas_nuevo_al_mas_viejo(cliente, falso):
    pid = crear_proyecto(cliente, token="token-ana")
    subir_zip(cliente, pid, hacer_zip({"app.py": CON_DEFECTOS}))
    assert _analizar(cliente, pid).status_code == 201
    assert _analizar(cliente, pid).status_code == 201

    r = _listar(cliente, pid)
    assert r.status_code == 200
    fechas = [a["creado_en"] for a in r.json()]
    assert len(fechas) == 2
    assert fechas == sorted(fechas, reverse=True)


def test_la_cuenta_b_no_ve_la_lista_de_a(cliente, falso):
    pid = crear_proyecto(cliente, token="token-ana")
    subir_zip(cliente, pid, hacer_zip({"app.py": CON_DEFECTOS}))
    assert _analizar(cliente, pid).status_code == 201

    assert _listar(cliente, pid, token="token-beto").status_code == 404


DOS_DEFECTOS = CON_DEFECTOS + "\ndef otra():\n    try:\n        return 2\n    except:\n        return 3\n"


def _comparar(cliente, pid, a, b, token="token-ana"):
    return cliente.get(f"/proyectos/{pid}/analisis/comparar?a={a}&b={b}", headers=con_token(token))


def test_comparar_dos_analisis_devuelve_nuevos_resueltos_y_persistentes(cliente, falso):
    pid = crear_proyecto(cliente, token="token-ana")
    subir_zip(cliente, pid, hacer_zip({"app.py": CON_DEFECTOS}))
    a = _analizar(cliente, pid).json()["analisis_id"]
    subir_zip(cliente, pid, hacer_zip({"app.py": DOS_DEFECTOS}))
    b = _analizar(cliente, pid).json()["analisis_id"]

    r = _comparar(cliente, pid, a, b)
    assert r.status_code == 200
    cuerpo = r.json()
    assert len(cuerpo["nuevos"]) >= 1
    assert cuerpo["resueltos"] == []
    assert len(cuerpo["persistentes"]) >= 1


def test_comparar_un_analisis_consigo_mismo_da_cero_nuevos_y_cero_resueltos(cliente, falso):
    pid = crear_proyecto(cliente, token="token-ana")
    subir_zip(cliente, pid, hacer_zip({"app.py": CON_DEFECTOS}))
    a = _analizar(cliente, pid).json()["analisis_id"]

    cuerpo = _comparar(cliente, pid, a, a).json()
    assert cuerpo["nuevos"] == []
    assert cuerpo["resueltos"] == []


def test_un_analisis_de_otro_proyecto_da_404(cliente, falso):
    p1 = crear_proyecto(cliente, token="token-ana")
    subir_zip(cliente, p1, hacer_zip({"app.py": CON_DEFECTOS}))
    a = _analizar(cliente, p1).json()["analisis_id"]
    p2 = crear_proyecto(cliente, token="token-ana")
    subir_zip(cliente, p2, hacer_zip({"app.py": CON_DEFECTOS}))
    b = _analizar(cliente, p2).json()["analisis_id"]

    assert _comparar(cliente, p1, a, b).status_code == 404
