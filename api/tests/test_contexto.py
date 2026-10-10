from tests.conftest import con_token


def test_guardar_elementos_valido(cliente):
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
        "/proyectos/p1/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code == 200
    assert r.json() == payload


def test_guardar_elementos_vacio(cliente):
    payload = {"elementos": []}
    r = cliente.put(
        "/proyectos/p1/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code == 200
    assert r.json() == payload


def test_guardar_elementos_sin_token_da_401(cliente):
    r = cliente.put("/proyectos/p1/contexto/elementos", json={"elementos": []})
    assert r.status_code == 401


def test_guardar_elementos_payload_invalido_da_422(cliente):
    # Faltan campos requeridos como 'texto' y 'frase_origen'
    payload = {
        "elementos": [
            {
                "id": "E1",
                "tipo": "regla_negocio",
            }
        ]
    }
    r = cliente.put(
        "/proyectos/p1/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code == 422
    assert "elementos" in r.json()["detail"]


def test_guardar_elementos_tipo_invalido_da_422(cliente):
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
        "/proyectos/p1/contexto/elementos", json=payload, headers=con_token("token-ana")
    )
    assert r.status_code == 422
    assert "tipo" in r.json()["detail"] or "elementos" in r.json()["detail"]
