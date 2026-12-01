"""Pruebas de POST /proyectos/{id}/hallazgos/{hid}/alternativas (SP7-A11.1, base de A11.4, RF-35).

Sin llave ni red: el proveedor es el simulado o un doble que cuenta sus llamadas. Casos de cierre
del prompt S027-P1: (a) 200 que cumple el contrato v0.7, (b) sin aceptación 403 y 0 llamadas,
(c) sin cuota 429 y 0 llamadas, (d) la cuota sube exactamente 1, (e) hallazgo inexistente 404,
(f) archivo sin contenido 422 sin llamar ni gastar cuota, (g) proveedor que lanza 503 sin su texto.
"""

import pytest

from app.esquemas_s7 import validar_alternativas
from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.ia.simulated import SimulatedProvider
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
PROYECTO_BETO = "22222222-2222-4222-8222-222222222222"
ANA = con_token("token-ana")

# Id que el falso le da al primer hallazgo del primer análisis guardado (conftest.guardar_analisis).
HALLAZGO_ANA = "10000000-0000-4000-8000-000100000001"
HALLAZGO_INEXISTENTE = "10000000-0000-4000-8000-999999999999"

CODIGO = "def MiFuncion():\n    return 1\n"
TEXTO_SECRETO_DEL_PROVEEDOR = "fallo interno 7f3a: clave sk-no-debe-salir en https://proveedor.example"


def ruta(proyecto_id: str = PROYECTO_ANA, hid: str = HALLAZGO_ANA) -> str:
    return f"/proyectos/{proyecto_id}/hallazgos/{hid}/alternativas"


def _guardar_hallazgo(falso, contenido: str | None = CODIGO) -> None:
    filas = []
    if contenido is not None:
        filas.append({"ruta": "calculos.py", "contenido": contenido, "lineas": 2, "analizable": True})
    falso.reemplazar_archivos("token-ana", "ana-id", PROYECTO_ANA, filas)
    falso.guardar_analisis(
        "token-ana",
        "ana-id",
        PROYECTO_ANA,
        {"total": 1},
        [{"id": "h-1", "archivo": "calculos.py", "linea": 1, "regla": "ruff N802",
          "severidad": "baja", "mensaje": "Nombre de función en CamelCase"}],
    )


def _aceptar(falso) -> None:
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )


@pytest.fixture(autouse=True)
def entorno_base(monkeypatch, falso):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_PROVEEDOR", "simulado")
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "5")

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    falso.agregar_proyecto("ana-id", PROYECTO_ANA)
    falso.agregar_proyecto("beto-id", PROYECTO_BETO)


@pytest.fixture
def espia(monkeypatch):
    proveedor = SimulatedProvider()
    monkeypatch.setattr("app.rutas.alternativas.proveedor_de_ia", lambda: proveedor)
    return proveedor


def test_a_200_con_el_simulado_cumple_el_contrato_v07(cliente, falso, espia):
    _guardar_hallazgo(falso)
    _aceptar(falso)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    datos = r.json()
    validar_alternativas(datos)  # lanza AlternativasInvalida si no cumple
    assert len(datos["alternativas"]) == 1
    alternativa = datos["alternativas"][0]
    assert alternativa["id"] == "alt-1"
    assert set(alternativa["explicacion"]) == {"que_cambia", "por_que_resuelve", "que_conserva"}
    assert "-def MiFuncion():" in alternativa["diff"]
    assert "+def mifuncion():" in alternativa["diff"]
    assert alternativa["lineas_cambiadas"] == 1
    assert alternativa["veredicto"]["cumple"] is True
    assert alternativa["validacion"]["estado"] == "no se pudo validar"
    assert alternativa["validacion"]["motivo"]
    assert alternativa["recomendada"] is False
    assert datos["razon_una_sola"]
    assert datos["pruebas"] is None
    assert datos["modelo"] == "determinista-v1"
    assert espia.calls == 1


def test_b_sin_aceptacion_403_y_cero_llamadas(cliente, falso, espia):
    _guardar_hallazgo(falso)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 403
    assert r.json()["codigo"] == "sin_aceptacion"
    assert r.json()["mensaje"] == "Para usar la IA primero acepta el envío al proveedor."
    assert espia.calls == 0
    assert len(falso.consultas) == 0


def test_c_sin_cuota_429_y_cero_llamadas(cliente, falso, espia, monkeypatch):
    _guardar_hallazgo(falso)
    _aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "0")

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 429
    assert r.json()["codigo"] == "sin_cuota"
    assert r.json()["mensaje"] == "Llegaste al límite de hoy; intenta mañana."
    assert espia.calls == 0
    assert len(falso.consultas) == 0


def test_d_un_200_gasta_exactamente_una_consulta(cliente, falso, espia):
    _guardar_hallazgo(falso)
    _aceptar(falso)
    antes = len(falso.consultas)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    assert len(falso.consultas) - antes == 1
    assert falso.consultas[-1].resultado == "completada"
    assert falso.consultas[-1].proyecto_id == PROYECTO_ANA


def test_e_hallazgo_inexistente_404_y_cero_llamadas(cliente, falso, espia):
    _guardar_hallazgo(falso)
    _aceptar(falso)

    r = cliente.post(ruta(hid=HALLAZGO_INEXISTENTE), headers=ANA)

    assert r.status_code == 404
    assert r.json()["codigo"] == "no_encontrado"
    assert r.json()["mensaje"] == "No encontramos ese hallazgo."
    assert espia.calls == 0
    assert len(falso.consultas) == 0


def test_e_proyecto_ajeno_o_id_invalido_404(cliente, falso, espia):
    _guardar_hallazgo(falso)
    _aceptar(falso)

    assert cliente.post(ruta(PROYECTO_BETO), headers=ANA).status_code == 404
    assert cliente.post(ruta("no-es-uuid"), headers=ANA).status_code == 404
    assert espia.calls == 0


@pytest.mark.parametrize("contenido", [None, "", "   \n"])
def test_f_archivo_sin_contenido_422_sin_llamar_ni_gastar_cuota(cliente, falso, espia, contenido):
    _guardar_hallazgo(falso, contenido=contenido)
    _aceptar(falso)
    antes = len(falso.consultas)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 422
    assert espia.calls == 0
    assert len(falso.consultas) == antes
    assert "dummy_func" not in r.text


def test_g_proveedor_que_lanza_503_sin_su_texto_y_la_consulta_no_cuenta(cliente, falso, monkeypatch):
    """S033-P2 (PA-032.2): antes `…_y_la_consulta_cuenta`. Se registra el intento, no se cobra."""
    _guardar_hallazgo(falso)
    _aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")

    class ProveedorRoto(SimulatedProvider):
        async def generate_alternatives(self, request, max_output_tokens):
            self.calls += 1
            raise RuntimeError(TEXTO_SECRETO_DEL_PROVEEDOR)

    roto = ProveedorRoto()
    monkeypatch.setattr("app.rutas.alternativas.proveedor_de_ia", lambda: roto)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert r.json()["codigo"] == "ia_no_responde"
    assert r.json()["mensaje"] == "El servicio externo no respondió; lo demás sigue funcionando."
    assert "sk-no-debe-salir" not in r.text
    assert "7f3a" not in r.text
    assert roto.calls == 1
    # La reserva se cierra como error: queda registrada, pero ya no cuenta para la cuota.
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "error: RuntimeError"
    segunda = cliente.post(ruta(), headers=ANA)
    assert segunda.status_code == 503
    assert roto.calls == 2


def test_g_respuesta_fuera_del_contrato_503_sin_texto_del_proveedor(cliente, falso, monkeypatch):
    _guardar_hallazgo(falso)
    _aceptar(falso)
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")
    proveedor = SimulatedProvider(
        alternatives_response={"alternativas": [], "nota": TEXTO_SECRETO_DEL_PROVEEDOR}
    )
    monkeypatch.setattr("app.rutas.alternativas.proveedor_de_ia", lambda: proveedor)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert "sk-no-debe-salir" not in r.text
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "error: AlternativasInvalida"
    # S033-P2: la respuesta inválida del modelo tampoco cuenta; con cuota 1 la siguiente no es 429.
    assert cliente.post(ruta(), headers=ANA).status_code == 503
    assert len(falso.consultas) == 2


def test_proveedor_sin_alternativas_503_sin_gastar_cuota(cliente, falso, monkeypatch):
    """Un proveedor real que aún no implementa alternativas no gasta una consulta."""
    _guardar_hallazgo(falso)
    _aceptar(falso)

    class SinAlternativas:
        name = "otro"
        model = "otro-v1"

    monkeypatch.setattr("app.rutas.alternativas.proveedor_de_ia", lambda: SinAlternativas())

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 503
    assert len(falso.consultas) == 0


# --- SP7-A11.2 a A11.4 (S027-P2): el simulado con 1, 2, 3 o repetidas -----------------------------


def _con_simulado(monkeypatch, modo: str) -> SimulatedProvider:
    proveedor = SimulatedProvider(alternatives_mode=modo)
    monkeypatch.setattr("app.rutas.alternativas.proveedor_de_ia", lambda: proveedor)
    return proveedor


def test_tres_alternativas_por_la_ruta_en_una_sola_consulta(cliente, falso, monkeypatch):
    _guardar_hallazgo(falso)
    _aceptar(falso)
    proveedor = _con_simulado(monkeypatch, "tres")

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    datos = validar_alternativas(r.json())
    assert [a["id"] for a in datos["alternativas"]] == ["alt-1", "alt-2", "alt-3"]
    assert [a["lineas_cambiadas"] for a in datos["alternativas"]] == [1, 2, 3]
    assert all(a["veredicto"]["cumple"] is True for a in datos["alternativas"])
    assert datos["razon_una_sola"] is None
    assert proveedor.calls == 1
    assert len(falso.consultas) == 1


def test_repetidas_por_la_ruta_cuentan_como_una(cliente, falso, monkeypatch):
    _guardar_hallazgo(falso)
    _aceptar(falso)
    _con_simulado(monkeypatch, "repetidas")

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    assert [a["lineas_cambiadas"] for a in r.json()["alternativas"]] == [1, 2]


def test_entorno_apagado_por_la_ruta_ninguna_recomendada(cliente, falso, monkeypatch):
    monkeypatch.delenv("SANDBOX_ENABLED", raising=False)
    _guardar_hallazgo(falso)
    _aceptar(falso)
    _con_simulado(monkeypatch, "tres")

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    for alternativa in r.json()["alternativas"]:
        assert alternativa["validacion"]["estado"] == "no se pudo validar"
        assert alternativa["validacion"]["motivo"] == "entorno aislado apagado"
        assert alternativa["recomendada"] is False


def test_i_por_la_ruta_recomienda_solo_la_de_menos_lineas(cliente, falso, monkeypatch):
    _guardar_hallazgo(falso)
    _aceptar(falso)
    _con_simulado(monkeypatch, "tres")
    conserva = {
        "estado": "conserva", "pasan_original": 1, "pasan_corregido": 1, "total": 1,
        "rotas": [], "motivo": None,
    }
    monkeypatch.setattr(
        "app.ia.service_alternativas.validar_alternativa", lambda *args: dict(conserva)
    )

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    assert [a["recomendada"] for a in r.json()["alternativas"]] == [True, False, False]


def test_j_un_hallazgo_de_optimizacion_produce_alternativas(cliente, falso, espia):
    """RF-18/RF-19: mismo mecanismo, sin rama especial (la regla la detectará SP7-A01)."""
    codigo = (
        "def unir(partes):\n"
        "    texto = ''\n"
        "    for parte in partes:\n"
        "        texto += parte\n"
        "    return texto\n"
    )
    _guardar_hallazgo(falso, contenido=codigo)
    hallazgo = falso.analisis[-1]["hallazgos"][0]
    hallazgo.update({"linea": 4, "regla": "regla propia concatenacion-en-bucle", "severidad": "baja"})
    _aceptar(falso)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    datos = validar_alternativas(r.json())
    assert len(datos["alternativas"]) == 1
    assert "+        texto += parte  # correccion simulada" in datos["alternativas"][0]["diff"]
    assert "cumple" in datos["alternativas"][0]["veredicto"]
    assert espia.recibidos_alternativas[0].rule == "regla propia concatenacion-en-bucle"
    assert len(falso.consultas) == 1


def test_al_proveedor_solo_va_la_funcion_afectada_con_secretos_enmascarados(cliente, falso, espia):
    codigo = (
        "VAR_GLOBAL = 'hola'\n\n"
        "def MiFuncion():\n"
        "    clave = 'ghp_1234567890abcdef1234567890abcdef1234'\n"
        "    return clave\n\n"
        "def otra():\n"
        "    return 42\n"
    )
    _guardar_hallazgo(falso, contenido=codigo)
    falso.analisis[-1]["hallazgos"][0]["linea"] = 3
    _aceptar(falso)

    r = cliente.post(ruta(), headers=ANA)

    assert r.status_code == 200
    enviado = espia.recibidos_alternativas[0].function_code
    assert "def MiFuncion():" in enviado
    assert "VAR_GLOBAL" not in enviado
    assert "def otra" not in enviado
    assert "ghp_1234567890abcdef1234567890abcdef1234" not in enviado
