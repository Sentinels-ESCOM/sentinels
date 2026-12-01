"""Pruebas del endpoint POST /proyectos/{id}/hallazgos/{hid}/correccion (SP5-A06, RF-33).

Cubre los criterios de aceptación:
- A06.1: Pasa por el candado de la IA (sin aceptación -> 403 y 0 llamadas; sin cuota -> 429).
- A06.2: Al modelo se manda solo la función afectada (RN-10) delimitada; responde diff unificado
         que valida contra correccion.schema.json, marcado con modelo, versión y estado «sin validar».
         Secretos se enmascaran antes del envío (SP5-A07.1).
- A06.3: Si el diff no aplica sobre el original, responde «no se pudo proponer una corrección»
         sin mostrar nada inventado (diff: None, estado: "sin corrección").
- A06.4: Suite sin llave ni red con el proveedor simulado: corrección buena, diff que no aplica,
         sin aceptación, proveedor caído.
- A36.3: correccion.schema.json valida respuesta completa y rechaza diff inválido o estructura rota.
"""

import json
from pathlib import Path

import jsonschema
import pytest

from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.ia.provider import ProviderUnavailableError
from app.ia.simulated import SimulatedProvider
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
PROYECTO_BETO = "22222222-2222-4222-8222-222222222222"
PROYECTO_INEXISTENTE = "33333333-3333-4333-8333-333333333333"

ANA = con_token("token-ana")
BETO = con_token("token-beto")


def ruta_correccion(proyecto_id: str = PROYECTO_ANA, hid: str = "h-01") -> str:
    return f"/proyectos/{proyecto_id}/hallazgos/{hid}/correccion"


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


def test_sin_aceptacion_retorna_403_y_cero_llamadas_al_proveedor(cliente, falso, monkeypatch):
    """A06.1 / RN-09: Sin aceptación vigente -> 403, 0 llamadas al proveedor y 0 consumo."""
    proveedor_espia = SimulatedProvider()
    monkeypatch.setattr("app.rutas.correccion.provider_from_environment", lambda: proveedor_espia)

    r = cliente.post(ruta_correccion(), headers=ANA)
    assert r.status_code == 403
    assert r.json()["codigo"] == "sin_aceptacion"
    assert r.json()["mensaje"] == "Para usar la IA primero acepta el envío al proveedor."
    assert proveedor_espia.calls == 0
    assert len(falso.consultas) == 0


def test_sin_cuota_retorna_429_y_mensaje_oficial(cliente, falso, monkeypatch):
    """A06.1 / RN-04: Con cuota agotada -> 429 sin llamar al proveedor."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "0")
    proveedor_espia = SimulatedProvider()
    monkeypatch.setattr("app.rutas.correccion.provider_from_environment", lambda: proveedor_espia)

    r = cliente.post(ruta_correccion(), headers=ANA)
    assert r.status_code == 429
    assert r.json()["codigo"] == "sin_cuota"
    assert r.json()["mensaje"] == "Llegaste al límite de hoy; intenta mañana."
    assert proveedor_espia.calls == 0


def test_proyecto_inexistente_o_ajeno_retorna_404(cliente, falso):
    """RN-05: Un usuario no puede pedir correcciones sobre proyectos de otro ni inexistentes."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    falso.otorgar_aceptacion(
        "token-beto", "beto-id", PROYECTO_BETO, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    r_ajeno = cliente.post(ruta_correccion(PROYECTO_BETO), headers=ANA)
    assert r_ajeno.status_code == 404

    r_no_existe = cliente.post(ruta_correccion(PROYECTO_INEXISTENTE), headers=ANA)
    assert r_no_existe.status_code == 404


def test_hallazgo_inexistente_retorna_404(cliente, falso):
    """Sin datos del hallazgo en base ni en cuerpo -> 404."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    r = cliente.post(ruta_correccion(), headers=ANA)
    assert r.status_code == 404
    assert r.json()["codigo"] == "no_encontrado"
    assert r.json()["mensaje"] == "No encontramos ese hallazgo."


def test_correccion_valida_genera_diff_y_veredicto(cliente, falso):
    """A06.2, A06.4: Corrección válida genera diff unificado, valida contra esquema y veredicto cumple 3 criterios."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    codigo_ejemplo = (
        "def MiFuncion():\n"
        "    return 1\n"
    )

    cuerpo = {
        "archivo": "calculos.py",
        "linea": 1,
        "regla": "ruff N802",
        "severidad": "baja",
        "codigo_fuente": codigo_ejemplo,
        "archivos_proyecto": [{"ruta": "calculos.py", "contenido": codigo_ejemplo}],
    }

    r = cliente.post(ruta_correccion(), json=cuerpo, headers=ANA)
    assert r.status_code == 200
    datos = r.json()

    # Validar contra correccion.schema.json (A36.3)
    schema_path = Path(__file__).resolve().parents[1] / "app/ia/correccion.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.validate(instance=datos, schema=schema)

    assert datos["estado"] == "sin validar"
    assert datos["modelo"] == "determinista-v1"
    assert datos["version"] == "1.0.0"
    assert isinstance(datos["diff"], str)
    assert "--- a/calculos.py" in datos["diff"]
    assert "+++ b/calculos.py" in datos["diff"]
    assert "def mifuncion" in datos["diff"] or "def mi_funcion" in datos["diff"]

    veredicto = datos["veredicto"]
    assert veredicto["cumple"] is True
    assert veredicto["resumen"] == "cumple los 3 criterios"
    assert len(veredicto["criterios"]) == 3
    nombres = [c["nombre"] for c in veredicto["criterios"]]
    assert "sintaxis" in nombres
    assert "regla_resuelta" in nombres
    assert "sin_hallazgos_nuevos" in nombres


def test_solo_se_envia_la_funcion_afectada_y_se_enmascaran_secretos(cliente, falso, monkeypatch):
    """A06.2, RN-10, SP5-A07.1: Al proveedor va solo la función (no archivo completo) y secretos enmascarados."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    codigo_completo = (
        "# Linea fuera de funcion 1\n"
        "VAR_GLOBAL = 'hola'\n\n"
        "def funcion_segura():\n"
        "    clave_secreta = 'ghp_1234567890abcdef1234567890abcdef1234'\n"
        "    x = eval(input())\n"
        "    return x\n\n"
        "def otra_funcion_independiente():\n"
        "    return 42\n"
    )

    proveedor_espia = SimulatedProvider()
    monkeypatch.setattr("app.rutas.correccion.provider_from_environment", lambda: proveedor_espia)

    cuerpo = {
        "archivo": "app/auth.py",
        "linea": 6,
        "regla": "RF-13",
        "severidad": "critica",
        "codigo_fuente": codigo_completo,
    }

    r = cliente.post(ruta_correccion(), json=cuerpo, headers=ANA)
    assert r.status_code == 200

    assert len(proveedor_espia.recibidos_correccion) == 1
    req_recibido = proveedor_espia.recibidos_correccion[0]

    # 1. Comprobar que solo viajó la función afectada
    assert "def funcion_segura():" in req_recibido.function_code
    assert "VAR_GLOBAL" not in req_recibido.function_code
    assert "otra_funcion_independiente" not in req_recibido.function_code

    # 2. Comprobar que el secreto llegó enmascarado (RN-10, SP5-A07.1)
    assert "ghp_1234567890abcdef1234567890abcdef1234" not in req_recibido.function_code
    assert "«secreto enmascarado»" in req_recibido.function_code


def test_diff_que_no_aplica_responde_sin_correccion(cliente, falso, monkeypatch):
    """A06.3, A06.4: Si el diff no aplica sobre el archivo original -> diff: null y estado: 'sin corrección'."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    codigo_ejemplo = "def sumar(a, b):\n    return a + b\n"

    # SimulatedProvider devuelve un diff inválido si finding_id o rule es DIFF_INVALIDO
    cuerpo = {
        "archivo": "calc.py",
        "linea": 2,
        "regla": "DIFF_INVALIDO",
        "severidad": "baja",
        "codigo_fuente": codigo_ejemplo,
        "archivos_proyecto": [{"ruta": "calc.py", "contenido": codigo_ejemplo}],
    }

    r = cliente.post(ruta_correccion(hid="invalido-01"), json=cuerpo, headers=ANA)
    assert r.status_code == 200
    datos = r.json()

    assert datos["diff"] is None
    assert datos["estado"] == "sin corrección"
    assert datos["veredicto"]["cumple"] is False
    assert datos["veredicto"]["resumen"].startswith("no aplica:")


def test_correccion_con_funcion_inventada_se_descarta(cliente, falso, monkeypatch):
    """PA-027.6 / SP10-A01.2: Alternativa con función no definida ni importada se descarta."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    codigo_original = "def calcular(x):\n    return x * 2\n"
    diff_con_inventada = (
        "--- a/calc.py\n"
        "+++ b/calc.py\n"
        "@@ -1,2 +1,2 @@\n"
        " def calcular(x):\n"
        "-    return x * 2\n"
        "+    return funcion_no_existente_inventada(x)\n"
    )

    class ProveedorInventado(SimulatedProvider):
        async def generate_correction(self, req, max_output_tokens=2048, **kwargs):
            return {"diff": diff_con_inventada}

    monkeypatch.setattr("app.rutas.correccion.provider_from_environment", lambda: ProveedorInventado())

    cuerpo = {
        "archivo": "calc.py",
        "linea": 2,
        "regla": "RF-10",
        "severidad": "media",
        "codigo_fuente": codigo_original,
        "archivos_proyecto": [{"ruta": "calc.py", "contenido": codigo_original}],
    }

    r = cliente.post(ruta_correccion(hid="h-inventada"), json=cuerpo, headers=ANA)
    assert r.status_code == 200
    datos = r.json()

    assert datos["diff"] is None
    assert datos["estado"] == "sin corrección"
    assert datos["veredicto"]["cumple"] is False
    assert "descartada: llama a función no definida ni importada" in datos["veredicto"]["resumen"]
    assert "funcion_no_existente_inventada" in datos["veredicto"]["resumen"]


def test_proveedor_caido_retorna_503(cliente, falso, monkeypatch):
    """A06.4, RNF-12: Si el proveedor falla o no responde -> 503 con aviso oficial."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    class ProveedorRoto(SimulatedProvider):
        async def generate_correction(self, req, max_output_tokens=2048, **kwargs):
            raise ProviderUnavailableError("Error simulado de conexión")

    monkeypatch.setattr("app.rutas.correccion.provider_from_environment", lambda: ProveedorRoto())

    codigo = "def foo(): pass\n"
    cuerpo = {
        "archivo": "test.py",
        "linea": 1,
        "regla": "RF-07",
        "codigo_fuente": codigo,
    }

    r = cliente.post(ruta_correccion(), json=cuerpo, headers=ANA)
    assert r.status_code == 503
    assert r.json()["codigo"] == "ia_no_responde"
    assert r.json()["mensaje"] == "El servicio externo no respondió; lo demás sigue funcionando."


@pytest.mark.parametrize(
    "falla, cierre",
    [
        (ProviderUnavailableError("Error simulado de conexión"), "error: ProviderUnavailableError"),
        (TimeoutError("lento"), "error: TimeoutError"),
    ],
)
def test_proveedor_caido_o_lento_con_cuota_1_no_gasta_la_consulta(
    cliente, falso, monkeypatch, falla, cierre
):
    """S033-P2 (PA-032.2): 503 y la siguiente no es 429; el intento queda registrado."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")

    class ProveedorRoto(SimulatedProvider):
        async def generate_correction(self, req, max_output_tokens=2048, **kwargs):
            self.calls += 1
            raise falla

    roto = ProveedorRoto()
    monkeypatch.setattr("app.rutas.correccion.provider_from_environment", lambda: roto)
    cuerpo = {"archivo": "test.py", "linea": 1, "regla": "RF-07", "codigo_fuente": "def foo(): pass\n"}

    primera = cliente.post(ruta_correccion(), json=cuerpo, headers=ANA)
    segunda = cliente.post(ruta_correccion(), json=cuerpo, headers=ANA)

    assert (primera.status_code, segunda.status_code) == (503, 503)
    assert roto.calls == 2
    assert [c.resultado for c in falso.consultas] == [cierre] * 2


def test_esquema_correccion_valida_completo_y_rechaza_vacio():
    """A36.3: correccion.schema.json acepta una respuesta completa y rechaza una malformada."""
    schema_path = Path(__file__).resolve().parents[1] / "app/ia/correccion.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    valida = {
        "diff": "--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,1 @@\n-a\n+b\n",
        "modelo": "determinista-v1",
        "version": "1.0.0",
        "tokens": {"promptTokenCount": 10, "candidatesTokenCount": 5, "totalTokenCount": 15},
        "estado": "sin validar",
        "veredicto": {
            "cumple": True,
            "resumen": "cumple los 3 criterios",
            "criterios": [
                {"nombre": "sintaxis", "cumple": True, "detalle": "ok"},
                {"nombre": "regla_resuelta", "cumple": True, "detalle": "ok"},
                {"nombre": "sin_hallazgos_nuevos", "cumple": True, "detalle": "ok"},
            ],
        },
    }
    jsonschema.validate(instance=valida, schema=schema)

    # Invalida: falta 'estado'
    invalida = dict(valida)
    del invalida["estado"]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=invalida, schema=schema)

    # Invalida: estado fuera del enum
    invalida_enum = dict(valida)
    invalida_enum["estado"] = "otro estado"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=invalida_enum, schema=schema)
