"""Pruebas del endpoint PUT /proyectos/{id}/contexto/elementos (SP3-A09.3)."""

from tests.conftest import con_token, crear_proyecto


def test_guardar_elementos_valido(cliente):
    pid = crear_proyecto(cliente)
    payload = {
        "elementos": [
            {
                "id": "E1",
                "tipo": "regla_negocio",
                "texto": "Un texto de prueba",
                "frase_origen": "frase origen de prueba",
            }
        ]
    }
    r = cliente.put(
        f"/proyectos/{pid}/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code == 200
    assert r.json() == payload


def test_guardar_elementos_vacio(cliente):
    pid = crear_proyecto(cliente)
    payload = {"elementos": []}
    r = cliente.put(
        f"/proyectos/{pid}/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code == 200
    assert r.json() == payload


def test_guardar_elementos_sin_token_da_401(cliente):
    pid = crear_proyecto(cliente)
    r = cliente.put(f"/proyectos/{pid}/contexto/elementos", json={"elementos": []})
    assert r.status_code == 401


def test_guardar_elementos_payload_invalido_da_422(cliente):
    pid = crear_proyecto(cliente)
    payload = {
        "elementos": [
            {
                "id": "E1",
                "tipo": "regla_negocio",
            }
        ]
    }
    r = cliente.put(
        f"/proyectos/{pid}/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert "elementos" in r.json()["mensaje"]


def test_guardar_elementos_tipo_invalido_da_422(cliente):
    pid = crear_proyecto(cliente)
    payload = {
        "elementos": [
            {
                "id": "E2",
                "tipo": "otro_tipo_no_valido",
                "texto": "Un texto",
                "frase_origen": "una frase",
            }
        ]
    }
    r = cliente.put(
        f"/proyectos/{pid}/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert "tipo" in r.json()["mensaje"] or "elementos" in r.json()["mensaje"]


def test_guardar_elementos_proyecto_ajeno_da_404(cliente):
    """Verifica que un usuario no pueda guardar elementos en un proyecto ajeno."""
    pid = crear_proyecto(cliente, token="token-ana")
    payload = {
        "elementos": [
            {
                "id": "E1",
                "tipo": "regla_negocio",
                "texto": "Texto",
                "frase_origen": "Frase",
            }
        ]
    }
    r = cliente.put(
        f"/proyectos/{pid}/contexto/elementos", json=payload, headers=con_token("token-beto")
    )
    assert r.status_code in (403, 404)


def test_guardar_elementos_proyecto_inexistente_da_404(cliente):
    """Verifica que falle si el proyecto no existe."""
    payload = {"elementos": []}
    r = cliente.put(
        "/proyectos/p999/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code in (403, 404)
