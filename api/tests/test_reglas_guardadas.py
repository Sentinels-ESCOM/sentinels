"""SP6-A21: GET /proyectos/{id} y las reglas del contexto guardadas en Supabase.

La prueba obligatoria es la negativa con dos cuentas: la cuenta B no ve ni cambia las reglas de A.
"""

import json

import httpx

from app.supabase import ClienteSupabase
from tests.conftest import con_token, crear_proyecto

R1 = {
    "id": "R1",
    "tipo": "regla_negocio",
    "texto": "Ninguna credencial vive en el repositorio; se leen de variables de entorno.",
    "frase_origen": "las llaves nunca se suben al repo, van en el .env",
}
Q1 = {
    "id": "Q1",
    "tipo": "requerimiento",
    "texto": "El agente responde en menos de 10 segundos.",
    "frase_origen": "el agente no debe tardar más de 10 segundos en contestar",
}


def guardar(cliente, pid, elementos, token="token-ana"):
    return cliente.put(
        f"/proyectos/{pid}/contexto/elementos",
        json={"elementos": elementos},
        headers=con_token(token),
    )


def leer(cliente, pid, token="token-ana"):
    return cliente.get(f"/proyectos/{pid}/contexto/elementos", headers=con_token(token))


# --- GET /proyectos/{id} -------------------------------------------------------------------------


def test_leer_proyecto_propio_devuelve_nombre_y_descripcion(cliente):
    r = cliente.post(
        "/proyectos",
        json={"nombre": "Prueba 2", "descripcion": "Proyecto creado como Prueba 2"},
        headers=con_token("token-ana"),
    )
    pid = r.json()["id"]

    r = cliente.get(f"/proyectos/{pid}", headers=con_token("token-ana"))

    assert r.status_code == 200
    assert r.json()["nombre"] == "Prueba 2"
    assert r.json()["descripcion"] == "Proyecto creado como Prueba 2"
    assert "owner_id" not in r.json()


def test_leer_proyecto_de_otra_cuenta_da_404_sin_datos(cliente):
    pid = crear_proyecto(cliente, token="token-ana", nombre="Secreto de Ana")

    r = cliente.get(f"/proyectos/{pid}", headers=con_token("token-beto"))

    assert r.status_code == 404
    assert "Secreto de Ana" not in r.text


def test_leer_proyecto_inexistente_da_404(cliente):
    r = cliente.get("/proyectos/p999", headers=con_token("token-ana"))
    assert r.status_code == 404


def test_leer_proyecto_sin_token_da_401(cliente):
    pid = crear_proyecto(cliente)
    assert cliente.get(f"/proyectos/{pid}").status_code == 401


# --- GET y PUT /proyectos/{id}/contexto/elementos ---------------------------------------------------


def test_sin_reglas_guardadas_devuelve_lista_vacia(cliente):
    pid = crear_proyecto(cliente)

    r = leer(cliente, pid)

    assert r.status_code == 200
    assert r.json() == {"elementos": [], "actualizado_en": None}


def test_lo_guardado_se_lee_igual_y_en_el_mismo_orden(cliente):
    pid = crear_proyecto(cliente)
    assert guardar(cliente, pid, [Q1, R1]).status_code == 200

    r = leer(cliente, pid)

    assert r.status_code == 200
    assert r.json()["elementos"] == [Q1, R1]
    assert r.json()["actualizado_en"] == "2026-10-31T20:00:00+00:00"


def test_guardar_otra_vez_reemplaza_la_lista(cliente):
    pid = crear_proyecto(cliente)
    guardar(cliente, pid, [R1, Q1])

    guardar(cliente, pid, [Q1])

    assert leer(cliente, pid).json()["elementos"] == [Q1]


def test_guardar_lista_vacia_borra_las_reglas(cliente):
    pid = crear_proyecto(cliente)
    guardar(cliente, pid, [R1])

    guardar(cliente, pid, [])

    assert leer(cliente, pid).json() == {"elementos": [], "actualizado_en": None}


def test_identificadores_repetidos_dan_422_y_no_cambian_nada(cliente):
    pid = crear_proyecto(cliente)
    guardar(cliente, pid, [R1])

    r = guardar(cliente, pid, [Q1, {**Q1, "texto": "Otro texto"}])

    assert r.status_code == 422
    assert leer(cliente, pid).json()["elementos"] == [R1]


def test_texto_vacio_da_422(cliente):
    pid = crear_proyecto(cliente)
    r = guardar(cliente, pid, [{**R1, "texto": "   "}])
    assert r.status_code == 422


def test_borrar_el_proyecto_borra_sus_reglas(cliente, falso):
    pid = crear_proyecto(cliente)
    guardar(cliente, pid, [R1])

    cliente.delete(f"/proyectos/{pid}", headers=con_token("token-ana"))

    assert [e for e in falso.elementos if e["proyecto_id"] == pid] == []


def test_supabase_caido_da_503_en_espanol(cliente, falso):
    pid = crear_proyecto(cliente)
    falso.datos_caidos = True

    r = leer(cliente, pid)

    assert r.status_code == 503
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }


# --- Prueba obligatoria con dos cuentas (RN-05) ---------------------------------------------------


def test_cuenta_b_no_ve_ni_cambia_las_reglas_de_a(cliente, falso):
    pid_ana = crear_proyecto(cliente, token="token-ana", nombre="Proyecto de Ana")
    assert guardar(cliente, pid_ana, [R1, Q1], token="token-ana").status_code == 200

    # B no puede leerlas: 404, y nada del texto de A en la respuesta.
    r = leer(cliente, pid_ana, token="token-beto")
    assert r.status_code == 404
    assert R1["texto"] not in r.text
    assert R1["frase_origen"] not in r.text

    # B no puede reemplazarlas ni borrarlas.
    intruso = {**R1, "id": "X1", "texto": "Regla puesta por Beto"}
    assert guardar(cliente, pid_ana, [intruso], token="token-beto").status_code == 404
    assert guardar(cliente, pid_ana, [], token="token-beto").status_code == 404

    # Las de A siguen intactas.
    assert leer(cliente, pid_ana, token="token-ana").json()["elementos"] == [R1, Q1]
    assert all(e["owner_id"] == "ana-id" for e in falso.elementos)


def test_por_debajo_de_la_api_la_funcion_rechaza_el_proyecto_ajeno(cliente, falso):
    """Aunque B llamara directo a la base (sin pasar por la API), la RLS no le deja escribir."""
    pid_ana = crear_proyecto(cliente, token="token-ana")
    guardar(cliente, pid_ana, [R1], token="token-ana")

    try:
        falso.reemplazar_elementos("token-beto", pid_ana, [])
        rechazado = False
    except Exception:
        rechazado = True

    assert rechazado
    assert falso.leer_elementos("token-beto", pid_ana) == []
    assert len(falso.leer_elementos("token-ana", pid_ana)) == 1


# --- Cliente real con transporte simulado (sin red) --------------------------------------------------

PID = "0b9e41aa-1111-4222-8333-444455556666"


def cliente_con(handler):
    return ClienteSupabase(
        "https://ejemplo.supabase.co", "llave-anon", transporte=httpx.MockTransport(handler)
    )


def test_leer_elementos_usa_el_token_del_usuario_y_el_orden():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=[])

    assert cliente_con(handler).leer_elementos("tok-ana", PID) == []
    peticion = vistas[0]
    assert peticion.url.path == "/rest/v1/elementos_contexto"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"
    assert peticion.url.params["proyecto_id"] == f"eq.{PID}"
    assert peticion.url.params["order"] == "orden.asc"


def test_reemplazar_elementos_llama_a_la_funcion_con_el_token_del_usuario():
    vistas = []

    def handler(request):
        vistas.append(request)
        return httpx.Response(200, json=1)

    elementos = [{"clave": "R1", "tipo": "regla_negocio", "texto": "t", "frase_origen": "f"}]
    assert cliente_con(handler).reemplazar_elementos("tok-ana", PID, elementos) == 1
    peticion = vistas[0]
    assert peticion.url.path == "/rest/v1/rpc/reemplazar_elementos_contexto"
    assert peticion.headers["Authorization"] == "Bearer tok-ana"
    assert json.loads(peticion.content) == {"p_proyecto_id": PID, "p_elementos": elementos}


def test_leer_proyecto_con_id_que_no_es_uuid_no_llama_a_la_base():
    def handler(request):
        raise AssertionError("no debía llamar a Supabase")

    assert cliente_con(handler).leer_proyecto("tok", "p1; drop table") is None
