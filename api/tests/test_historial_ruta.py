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
    fechas = [a["created_at"] for a in r.json()]
    assert len(fechas) == 2
    assert fechas == sorted(fechas, reverse=True)


def test_la_cuenta_b_no_ve_la_lista_de_a(cliente, falso):
    pid = crear_proyecto(cliente, token="token-ana")
    subir_zip(cliente, pid, hacer_zip({"app.py": CON_DEFECTOS}))
    assert _analizar(cliente, pid).status_code == 201

    assert _listar(cliente, pid, token="token-beto").status_code == 404
