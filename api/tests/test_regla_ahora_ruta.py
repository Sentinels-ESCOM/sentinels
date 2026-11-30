"""Pruebas de POST /proyectos/{id}/reglas/probar (SP6-A25.1–A25.3), sin llave ni red.

Los esperados (archivo, línea, textos del 422, conteos) están escritos a mano.
"""

import copy
import json
import logging

import pytest

from app.esquemas_s6 import validar_regla_ahora
from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.ia.enmascarar import MARCA_SECRETO, detector_por_omision, enmascarar_conservando_lineas
from app.ia.provider import ProviderUnavailableError
from app.ia.simulated import SimulatedProvider
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
PROYECTO_BETO = "22222222-2222-4222-8222-222222222222"
ANA = con_token("token-ana")
BETO = con_token("token-beto")

RUTA = f"/proyectos/{PROYECTO_ANA}/reglas/probar"
REGLA = "Ningún precio puede ser negativo"  # palabras de 6+ letras: ningun, precio, negativo
REGLA_SIN_COINCIDENCIAS = "Las fechas siempre en formato ISO"

SECRETO = "hunter2-secreto-sembrado"
LLAVE_AWS = "AKIAABCDEFGHIJKLMNOP"

A_PRECIOS = (
    "def calcular(precio):\n"
    "    total = precio * 2\n"
    "    return total\n"
)
B_CARRITO = (
    "import json\n"
    "def agregar(item):\n"
    '    item["precio"] = -1\n'
    "    return item\n"
)
C_CONFIG = (
    f'password = "{SECRETO}"\n'
    f'llave = "{LLAVE_AWS}"\n'
)

MENSAJE_VACIA = "La regla no puede estar vacía."
MENSAJE_LARGA = "La regla no puede exceder 300 caracteres."
MENSAJE_RECHAZADA = (
    "La IA devolvió una respuesta que no se pudo validar y se descartó; los hallazgos del análisis no cambian."
)


@pytest.fixture(autouse=True)
def entorno_base(monkeypatch, falso):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("LLM_MAX_TOKENS_PER_ANALYSIS", raising=False)
    monkeypatch.delenv("LLM_MAX_TOKENS_POR_ANALISIS", raising=False)
    monkeypatch.delenv("REGLA_MAX_TOKENS_ENTRADA", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "5")

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.agregar_proyecto("beto-id", PROYECTO_BETO)
    falso.archivos[PROYECTO_ANA] = [
        {"ruta": "b_carrito.py", "contenido": B_CARRITO, "lineas": 4, "analizable": True,
         "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA},
        {"ruta": "a_precios.py", "contenido": A_PRECIOS, "lineas": 3, "analizable": True,
         "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA},
        {"ruta": "notas.txt", "contenido": "el precio de la luz", "lineas": 1, "analizable": False,
         "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA},
    ]
    # Un análisis guardado con 1 hallazgo, para comprobar que no cambia.
    falso.guardar_analisis("token-ana", "ana-id", PROYECTO_ANA, {"total": 1}, [
        {"id": "S1", "archivo": "a_precios.py", "linea": 1, "regla": "RF-07", "rf": "RF-07",
         "severidad": "baja", "mensaje": "Sin docstring."},
    ])


def aceptar(falso):
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )


def usar(monkeypatch, proveedor):
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: proveedor)
    return proveedor


def pares(datos):
    return [(c["archivo"], c["linea"]) for c in datos["coincidencias"]]


def test_regla_con_coincidencias_en_dos_archivos(cliente, falso, monkeypatch):
    aceptar(falso)
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 200
    datos = r.json()
    validar_regla_ahora(datos)
    assert set(datos) == {
        "coincidencias", "modelo", "version", "tokens", "archivos_revisados", "archivos_omitidos"
    }
    # notas.txt no es analizable: no cuenta ni como revisado ni como omitido.
    assert datos["archivos_revisados"] == 2
    assert datos["archivos_omitidos"] == 0
    assert pares(datos) == [("a_precios.py", 1), ("a_precios.py", 2), ("b_carrito.py", 3)]
    lineas = {"a_precios.py": 3, "b_carrito.py": 4}
    assert all(1 <= c["linea"] <= lineas[c["archivo"]] for c in datos["coincidencias"])
    assert all(c["razon"] for c in datos["coincidencias"])
    assert datos["modelo"] == "determinista-v1"
    assert isinstance(datos["tokens"], dict)
    # Solo los analizables, en orden de ruta; notas.txt no se manda.
    assert [f.path for f in proveedor.recibidos_regla[0].files] == ["a_precios.py", "b_carrito.py"]
    assert proveedor.calls == 1
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"


def test_regla_sin_coincidencias_responde_lista_vacia(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA_SIN_COINCIDENCIAS}, headers=ANA)

    assert r.status_code == 200
    assert r.json()["coincidencias"] == []


@pytest.mark.parametrize(
    "regla, mensaje",
    [("", MENSAJE_VACIA), ("   ", MENSAJE_VACIA), ("a" * 301, MENSAJE_LARGA)],
    ids=["vacia", "espacios", "301"],
)
def test_regla_vacia_o_larga_es_422_sin_llamar_ni_consultar(cliente, falso, monkeypatch, regla, mensaje):
    aceptar(falso)
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": regla}, headers=ANA)

    assert r.status_code == 422
    assert r.json() == {"codigo": "entrada_invalida", "mensaje": mensaje}
    assert proveedor.calls == 0
    assert falso.consultas == []


def test_regla_de_300_caracteres_exactos_no_es_422(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, SimulatedProvider())
    regla = "a" * 300

    r = cliente.post(RUTA, json={"regla": regla}, headers=ANA)

    assert r.status_code == 200


def test_sin_campo_regla_es_422(cliente, falso):
    aceptar(falso)
    assert cliente.post(RUTA, json={}, headers=ANA).status_code == 422


def test_sin_aceptacion_403_y_cero_llamadas(cliente, falso, monkeypatch):
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 403
    assert r.json() == {
        "codigo": "sin_aceptacion",
        "mensaje": "Para usar la IA primero acepta el envío al proveedor.",
    }
    assert proveedor.calls == 0
    assert falso.consultas == []


def test_sin_cuota_429_y_cero_llamadas(cliente, falso, monkeypatch):
    aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "0")
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 429
    assert r.json() == {
        "codigo": "sin_cuota",
        "mensaje": "Llegaste al límite de hoy; intenta mañana.",
    }
    assert proveedor.calls == 0


def test_linea_9999_y_archivo_inexistente_se_descartan_y_el_resto_llega(cliente, falso, monkeypatch, caplog):
    aceptar(falso)
    usar(monkeypatch, SimulatedProvider(rule_mode="invalidas"))

    with caplog.at_level(logging.INFO, logger="app.rutas.reglas"):
        r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 200
    assert pares(r.json()) == [("a_precios.py", 1), ("a_precios.py", 2), ("b_carrito.py", 3)]
    assert any("2 coincidencias descartadas" in m for m in caplog.messages)


def test_el_secreto_sembrado_no_llega_al_proveedor(cliente, falso, monkeypatch):
    aceptar(falso)
    falso.archivos[PROYECTO_ANA].append(
        {"ruta": "c_config.py", "contenido": C_CONFIG, "lineas": 2, "analizable": True,
         "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA}
    )
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": f"Ningún precio negativo; no uses {LLAVE_AWS}"}, headers=ANA)

    assert r.status_code == 200
    enviado = json.dumps(proveedor.recibidos_regla[0].to_prompt_data(), ensure_ascii=False)
    assert "c_config.py" in enviado
    assert SECRETO not in enviado
    assert LLAVE_AWS not in enviado  # ni en el archivo ni en la regla
    assert MARCA_SECRETO in enviado


def test_no_se_escribe_en_hallazgos_ni_en_analisis(cliente, falso, monkeypatch):
    aceptar(falso)
    usar(monkeypatch, SimulatedProvider())
    antes = copy.deepcopy(
        (falso.analisis, falso.filas, falso.archivos, falso.contextos, falso.aceptaciones)
    )

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 200
    assert (falso.analisis, falso.filas, falso.archivos, falso.contextos, falso.aceptaciones) == antes
    assert len(falso.analisis[0]["hallazgos"]) == 1
    # La única escritura es la consulta de la cuota.
    assert len(falso.consultas) == 1


def test_cuenta_b_sobre_el_proyecto_de_a_404_y_cero_llamadas(cliente, falso, monkeypatch):
    aceptar(falso)
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=BETO)

    assert r.status_code == 404
    assert proveedor.calls == 0
    assert falso.consultas == []


def test_respuesta_fuera_de_esquema_503_y_no_cuenta_contra_la_cuota(cliente, falso, monkeypatch):
    """S033-P2 (PA-032.2): antes `…_y_cuenta_contra_la_cuota` (la segunda era 429)."""
    aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")
    proveedor = usar(monkeypatch, SimulatedProvider(rule_mode="esquema_roto"))

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {"codigo": "ia_no_responde", "mensaje": MENSAJE_RECHAZADA}
    assert falso.consultas[0].resultado == "error: ReglaRechazada"
    segunda = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)
    assert segunda.status_code == 503
    assert proveedor.calls == 2


def test_proveedor_caido_con_cuota_1_no_gasta_la_consulta(cliente, falso, monkeypatch):
    """S033-P2: 503 por proveedor caído y la siguiente no es 429."""
    aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")

    class Caido(SimulatedProvider):
        async def generate_rule_matches(self, request, max_output_tokens):
            self.calls += 1
            raise ProviderUnavailableError("caída simulada")

    proveedor = usar(monkeypatch, Caido())

    assert cliente.post(RUTA, json={"regla": REGLA}, headers=ANA).status_code == 503
    segunda = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert segunda.status_code == 503
    assert proveedor.calls == 2
    assert [c.resultado for c in falso.consultas] == ["error: ProviderUnavailableError"] * 2


def test_proveedor_caido_503(cliente, falso, monkeypatch):
    aceptar(falso)

    class Caido(SimulatedProvider):
        async def generate_rule_matches(self, request, max_output_tokens):
            self.calls += 1
            raise ProviderUnavailableError("caída simulada")

    usar(monkeypatch, Caido())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 503
    assert r.json() == {
        "codigo": "ia_no_responde",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }


def test_sobre_el_presupuesto_se_mandan_archivos_en_orden_de_ruta(cliente, falso, monkeypatch, caplog):
    # a_precios.py estimado ~33 tokens, b_carrito.py ~35, la regla ~8: con 60 cabe solo el primero.
    # (P3.1: el presupuesto de entrada es REGLA_MAX_TOKENS_ENTRADA, ya no LLM_MAX_TOKENS_POR_ANALISIS.)
    aceptar(falso)
    monkeypatch.setenv("REGLA_MAX_TOKENS_ENTRADA", "60")
    proveedor = usar(monkeypatch, SimulatedProvider())

    with caplog.at_level(logging.INFO, logger="app.rutas.reglas"):
        r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 200
    assert [f.path for f in proveedor.recibidos_regla[0].files] == ["a_precios.py"]
    assert pares(r.json()) == [("a_precios.py", 1), ("a_precios.py", 2)]
    assert any("1 sin revisar por presupuesto" in m for m in caplog.messages)


def test_sin_sesion_401(cliente):
    assert cliente.post(RUTA, json={"regla": REGLA}).status_code == 401


def test_enmascarar_conservando_lineas_no_recorre_la_numeracion():
    texto = 'a = 1\npassword = """uno\ndos"""\nb = 2\n'
    enmascarado, cuantos = enmascarar_conservando_lineas(texto, detector_por_omision)
    assert cuantos == 1
    assert enmascarado == f'a = 1\npassword = """{MARCA_SECRETO}\n"""\nb = 2\n'
    assert enmascarado.splitlines()[3] == "b = 2"


# --- P3.1: presupuesto de entrada propio, saltar lo que no cabe y no responder vacío sin revisar ---

# 403 líneas de 71 caracteres más su salto = 29 016 caracteres (~29 KB); ninguna palabra de REGLA.
A_0_GRANDE = "".join(
    f"relleno_{n:03d} = 'texto de relleno sin relacion con la regla de negocio x'\n" for n in range(403)
)
MENSAJE_SIN_ANALIZABLES = "El proyecto no tiene archivos analizables para probar la regla."
MENSAJE_DEMASIADO_GRANDES = (
    "Los archivos del proyecto son demasiado grandes para probar una regla con IA; ninguno se revisó."
)


def agregar_grande(falso):
    falso.archivos[PROYECTO_ANA].append(
        {"ruta": "a_0_grande.py", "contenido": A_0_GRANDE, "lineas": 403, "analizable": True,
         "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA}
    )


def test_el_archivo_grande_de_403_lineas_ya_no_deja_fuera_a_los_demas(cliente, falso, monkeypatch):
    assert len(A_0_GRANDE.splitlines()) == 403 and len(A_0_GRANDE) > 29_000
    aceptar(falso)
    agregar_grande(falso)
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 200
    assert [f.path for f in proveedor.recibidos_regla[0].files] == [
        "a_0_grande.py", "a_precios.py", "b_carrito.py"
    ]
    assert pares(r.json()) == [("a_precios.py", 1), ("a_precios.py", 2), ("b_carrito.py", 3)]


def test_el_que_no_cabe_se_salta_y_se_sigue_con_los_demas(cliente, falso, monkeypatch, caplog):
    # El grande estima ~7 800 tokens (con la numeración); los chicos, ~35 cada uno: con 1000 caben los chicos.
    aceptar(falso)
    agregar_grande(falso)
    monkeypatch.setenv("REGLA_MAX_TOKENS_ENTRADA", "1000")
    proveedor = usar(monkeypatch, SimulatedProvider())

    with caplog.at_level(logging.INFO, logger="app.rutas.reglas"):
        r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 200
    assert [f.path for f in proveedor.recibidos_regla[0].files] == ["a_precios.py", "b_carrito.py"]
    assert pares(r.json()) == [("a_precios.py", 1), ("a_precios.py", 2), ("b_carrito.py", 3)]
    assert any("a_0_grande.py" in m for m in caplog.messages)
    # Contrato v0.6: la respuesta dice cuántos se revisaron y cuántos se saltaron (S025-P1).
    assert r.json()["archivos_revisados"] == 2
    assert r.json()["archivos_omitidos"] == 1


def test_si_no_cabe_ninguno_422_sin_llamar_ni_gastar_cuota(cliente, falso, monkeypatch):
    aceptar(falso)
    monkeypatch.setenv("REGLA_MAX_TOKENS_ENTRADA", "10")
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 422
    assert r.json() == {"codigo": "entrada_invalida", "mensaje": MENSAJE_DEMASIADO_GRANDES}
    assert proveedor.calls == 0
    assert falso.consultas == []


def test_proyecto_sin_analizables_422_sin_llamar_ni_gastar_cuota(cliente, falso, monkeypatch):
    aceptar(falso)
    falso.archivos[PROYECTO_ANA] = [
        f for f in falso.archivos[PROYECTO_ANA] if not f["analizable"]
    ]
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 422
    assert r.json() == {"codigo": "entrada_invalida", "mensaje": MENSAJE_SIN_ANALIZABLES}
    assert proveedor.calls == 0
    assert falso.consultas == []


def test_sin_aceptacion_manda_antes_que_el_422_de_archivos(cliente, falso, monkeypatch):
    falso.archivos[PROYECTO_ANA] = []
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 403
    assert proveedor.calls == 0


@pytest.mark.parametrize("valor", ["abc", "", "0", "-5"])
def test_regla_max_tokens_entrada_invalido_usa_50000(cliente, falso, monkeypatch, valor):
    aceptar(falso)
    agregar_grande(falso)
    monkeypatch.setenv("REGLA_MAX_TOKENS_ENTRADA", valor)
    proveedor = usar(monkeypatch, SimulatedProvider())

    r = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA)

    assert r.status_code == 200
    assert len(proveedor.recibidos_regla[0].files) == 3


def test_conteos_de_archivos_con_el_grande_dentro_del_presupuesto(cliente, falso, monkeypatch):
    """S025-P1: con el presupuesto por defecto caben los 3; ninguno se omite."""
    aceptar(falso)
    agregar_grande(falso)
    usar(monkeypatch, SimulatedProvider())

    datos = cliente.post(RUTA, json={"regla": REGLA}, headers=ANA).json()

    validar_regla_ahora(datos)
    assert (datos["archivos_revisados"], datos["archivos_omitidos"]) == (3, 0)


def test_probar_regla_da_mismo_resultado_en_5_corridas(cliente, falso, monkeypatch):
    """PA-037.3 / SP10-A01.3: Probar una regla es determinista en 5 corridas consecutivas."""
    aceptar(falso)
    falso.archivos[PROYECTO_ANA].append(
        {"ruta": "a_descuentos.py", "contenido": "descuento = 10\nprecio = 100\n", "lineas": 2, "analizable": True,
         "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA}
    )
    falso.archivos[PROYECTO_ANA].append(
        {"ruta": "b_promociones.py", "contenido": "descuento = 20\n", "lineas": 1, "analizable": True,
         "owner_id": "ana-id", "proyecto_id": PROYECTO_ANA}
    )
    usar(monkeypatch, SimulatedProvider())

    resultados = []
    for _ in range(5):
        res = cliente.post(RUTA, json={"regla": "El descuento debe aplicarse"}, headers=ANA)
        assert res.status_code == 200
        resultados.append(res.json()["coincidencias"])

    # Las 5 corridas deben dar exactamente la misma lista de coincidencias
    primer_resultado = resultados[0]
    for idx, r in enumerate(resultados[1:], start=2):
        assert r == primer_resultado, f"La corrida {idx} difiere de la primera"
