"""Contexto en lenguaje natural (SP3-A03.2). Sin red: Supabase es simulado."""

import pytest

from tests.conftest import con_token, crear_proyecto


def test_proyecto_sin_contexto_devuelve_texto_vacio(cliente):
    pid = crear_proyecto(cliente)
    r = cliente.get(f"/proyectos/{pid}/contexto", headers=con_token("token-ana"))
    assert r.status_code == 200
    assert r.json() == {"texto": "", "actualizado_en": None}


def test_el_proyecto_funciona_igual_sin_contexto(cliente):
    pid = crear_proyecto(cliente)
    assert cliente.get("/proyectos", headers=con_token("token-ana")).status_code == 200
    r = cliente.get(f"/proyectos/{pid}/archivos", headers=con_token("token-ana"))
    assert r.status_code == 200


def test_guardar_y_leer_el_contexto(cliente):
    pid = crear_proyecto(cliente)
    texto = "Los pedidos de más de 500 pesos llevan envío gratis."
    guardado = cliente.put(
        f"/proyectos/{pid}/contexto", json={"texto": texto}, headers=con_token("token-ana")
    )
    assert guardado.status_code == 200
    assert guardado.json()["texto"] == texto
    assert guardado.json()["actualizado_en"]
    leido = cliente.get(f"/proyectos/{pid}/contexto", headers=con_token("token-ana"))
    assert leido.json()["texto"] == texto


def test_guardar_de_nuevo_reemplaza_el_contexto(cliente):
    pid = crear_proyecto(cliente)
    for texto in ("primero", "segundo"):
        cliente.put(
            f"/proyectos/{pid}/contexto", json={"texto": texto}, headers=con_token("token-ana")
        )
    r = cliente.get(f"/proyectos/{pid}/contexto", headers=con_token("token-ana"))
    assert r.json()["texto"] == "segundo"


def test_contexto_de_20000_caracteres_se_acepta(cliente):
    pid = crear_proyecto(cliente)
    r = cliente.put(
        f"/proyectos/{pid}/contexto", json={"texto": "a" * 20000}, headers=con_token("token-ana")
    )
    assert r.status_code == 200


@pytest.mark.parametrize("texto", ["a" * 20001, "hola\x00mundo"])
def test_contexto_invalido_da_422_con_detail_en_texto(cliente, texto):
    pid = crear_proyecto(cliente)
    r = cliente.put(
        f"/proyectos/{pid}/contexto", json={"texto": texto}, headers=con_token("token-ana")
    )
    assert r.status_code == 422
    assert isinstance(r.json()["detail"], str)


def test_contexto_de_proyecto_ajeno_da_404(cliente):
    pid = crear_proyecto(cliente, "token-ana")
    leer = cliente.get(f"/proyectos/{pid}/contexto", headers=con_token("token-beto"))
    poner = cliente.put(
        f"/proyectos/{pid}/contexto", json={"texto": "x"}, headers=con_token("token-beto")
    )
    assert leer.status_code == 404
    assert poner.status_code == 404


@pytest.mark.parametrize("metodo", ["GET", "PUT"])
def test_contexto_sin_token_da_401(cliente, metodo):
    extra = {"json": {"texto": "x"}} if metodo == "PUT" else {}
    assert cliente.request(metodo, "/proyectos/p1/contexto", **extra).status_code == 401
