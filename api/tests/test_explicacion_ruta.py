"""Pruebas del endpoint POST /proyectos/{id}/hallazgos/{hid}/explicacion (SP4-A07).

Cubre los criterios de aceptación:
- A07.1: Candado de A08 (sin aceptación -> 403 y 0 llamadas; sin cuota -> 429) y capa de proveedor.
- A07.2: Valida contra explanation.schema.json, <= 120 palabras, cita archivo, línea y regla;
         recibe contexto aceptado delimitado (RNF-16).
- A07.3: Proveedor caído o que tarda -> 503 con aviso y el servicio sigue atendiendo (RNF-12).
- A07.4: Suite sin llave ni red con el proveedor simulado: con contexto, sin contexto,
         sin aceptación, proveedor caído.
- A36.2: Explicación con línea o regla inventada/ausente se rechaza y queda «sin explicación».
"""

import json

import pytest

from app.ia.candado import USO_DE_DATOS_POR_PROVEEDOR
from app.ia.gemini import GeminiProvider
from app.ia.provider import ProviderUnavailableError
from app.ia.simulated import SimulatedProvider
from tests.conftest import con_token

PROYECTO_ANA = "11111111-1111-4111-8111-111111111111"
PROYECTO_BETO = "22222222-2222-4222-8222-222222222222"
PROYECTO_INEXISTENTE = "33333333-3333-4333-8333-333333333333"

ANA = con_token("token-ana")
BETO = con_token("token-beto")


def ruta_explicacion(proyecto_id: str = PROYECTO_ANA, hid: str = "h-01") -> str:
    return f"/proyectos/{proyecto_id}/hallazgos/{hid}/explicacion"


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
    """A07.1 / RN-09 / RN-04: Sin aceptación vigente -> 403, 0 llamadas al proveedor y 0 gasto de cuota."""
    proveedor_espia = SimulatedProvider()
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: proveedor_espia)

    r = cliente.post(ruta_explicacion(), headers=ANA)
    assert r.status_code == 403
    assert r.json() == {
        "codigo": "sin_aceptacion",
        "mensaje": "Para usar la IA primero acepta el envío al proveedor.",
    }
    assert proveedor_espia.calls == 0
    assert len(falso.consultas) == 0


def test_con_aceptacion_sin_contexto_genera_explicacion_valida(cliente, falso):
    """A07.1, A07.2 y A07.4: Sin contexto -> 200, <= 120 palabras, cita archivo, línea y regla."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    cuerpo = {
        "archivo": "01_nombres_incorrectos.py",
        "linea": 3,
        "regla": "ruff N802",
        "severidad": "baja",
        "fragmento": "maxRetries = 5",
    }
    r = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)
    assert r.status_code == 200
    datos = r.json()
    assert datos["estado"] == "sin validar"
    assert isinstance(datos["explicacion"], str)
    assert len(datos["explicacion"].split()) <= 120
    assert "01_nombres_incorrectos.py" in datos["explicacion"]
    assert "3" in datos["explicacion"]
    assert "N802" in datos["explicacion"]
    assert datos["modelo"] == "determinista-v1"
    assert datos["contexto_usado"] == []
    assert len(falso.consultas) == 1
    assert falso.consultas[0].resultado == "completada"


def test_con_contexto_del_proyecto_recibe_dato_delimitado_y_cita_ids(cliente, falso, monkeypatch):
    """A07.2 y A07.4 (RNF-16): Con contexto aceptado -> recibe elementos delimitados y cambia explicación."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    cuerpo = {
        "archivo": "01_nombres_incorrectos.py",
        "linea": 3,
        "regla": "RF-07",
        "severidad": "baja",
        "fragmento": "maxRetries = 5",
    }

    r_sin_ctx = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA).json()

    falso.guardar_contexto(
        "token-ana",
        "ana-id",
        PROYECTO_ANA,
        "Regla E1: Cada socio puede tener 3 libros.\nRegla E2: Plazo máximo de 14 días.",
        "2026-10-14T19:00:00Z",
    )

    solicitudes_capturadas = []
    proveedor_base = SimulatedProvider()

    class ProveedorConCaptura(SimulatedProvider):
        async def generate_explanation(self, request, max_output_tokens):
            solicitudes_capturadas.append(request)
            return await proveedor_base.generate_explanation(request, max_output_tokens)

    monkeypatch.setattr(
        "app.rutas.explicacion.provider_from_environment", lambda: ProveedorConCaptura()
    )

    r_con_ctx = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)
    assert r_con_ctx.status_code == 200
    datos_con_ctx = r_con_ctx.json()
    assert datos_con_ctx["contexto_usado"] == ["E1", "E2"]
    assert datos_con_ctx["explicacion"] != r_sin_ctx["explicacion"]

    assert len(solicitudes_capturadas) == 1
    prompt_data = solicitudes_capturadas[0].to_prompt_data()
    assert prompt_data["fragmento_codigo_no_confiable"] == "maxRetries = 5"
    assert prompt_data["contexto"] == [
        {"id": "E1", "frase": "Cada socio puede tener 3 libros."},
        {"id": "E2", "frase": "Plazo máximo de 14 días."},
    ]


@pytest.mark.parametrize(
    "explicacion_invalida",
    [
        "En 01_nombres_incorrectos.py (línea 999) se incumple la regla RF-07.",
        "En 01_nombres_incorrectos.py (línea 3) hay un problema de estilo sin mencionar la regla.",
        "En otro_archivo.py (línea 3) se activa la regla RF-07.",
    ],
)
def test_explicacion_con_citas_inventadas_se_rechaza_y_queda_sin_explicacion(
    cliente, falso, monkeypatch, explicacion_invalida
):
    """A07.2 y A36.2: Si la explicación cita archivo, línea o regla que no corresponden, se descarta."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    proveedor_invalido = SimulatedProvider(
        response={
            "hallazgo_id": "h-01",
            "archivo": "01_nombres_incorrectos.py",
            "linea": 3,
            "regla": "RF-07",
            "explicacion": explicacion_invalida,
            "contexto_usado": [],
            "advertencias": [],
        }
    )
    monkeypatch.setattr(
        "app.rutas.explicacion.provider_from_environment", lambda: proveedor_invalido
    )

    cuerpo = {
        "archivo": "01_nombres_incorrectos.py",
        "linea": 3,
        "regla": "RF-07",
        "severidad": "baja",
        "fragmento": "maxRetries = 5",
    }
    r = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)
    assert r.status_code == 200
    datos = r.json()
    assert datos["estado"] == "sin explicación"
    assert datos["explicacion"] is None
    assert len(falso.consultas) == 1
    # S033-P2: la respuesta inválida del modelo cierra con el prefijo «error:» y no cuenta.
    assert falso.consultas[0].resultado == "error: descartada"


def test_sin_cuota_retorna_429_y_mensaje_oficial_sin_llamar_proveedor(
    cliente, falso, monkeypatch
):
    """A07.1 / RN-04: Con cuota diaria agotada -> 429 y 0 llamadas al proveedor."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "0")
    proveedor_espia = SimulatedProvider()
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: proveedor_espia)

    r = cliente.post(ruta_explicacion(), headers=ANA)
    assert r.status_code == 429
    assert r.json() == {
        "codigo": "sin_cuota",
        "mensaje": "Llegaste al límite de hoy; intenta mañana.",
    }
    assert proveedor_espia.calls == 0


def test_proyecto_ajeno_o_inexistente_retorna_404(cliente, falso):
    """RN-05: El usuario Beto no puede consultar ni explicar hallazgos del proyecto de Ana."""
    r = cliente.post(ruta_explicacion(PROYECTO_ANA), headers=BETO)
    assert r.status_code == 404
    assert r.json() == {
        "codigo": "no_encontrado",
        "mensaje": "No encontramos ese proyecto.",
    }

    r_inexistente = cliente.post(ruta_explicacion(PROYECTO_INEXISTENTE), headers=ANA)
    assert r_inexistente.status_code == 404


def test_proveedor_caido_retorna_503_con_aviso_y_servicio_sigue_atendiendo(
    cliente, falso, monkeypatch
):
    """A07.3 y A07.4 (RNF-12): Si el proveedor no responde -> 503 con aviso y la API sigue viva."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )

    class ProveedorRoto(SimulatedProvider):
        async def generate_explanation(self, request, max_output_tokens):
            raise ProviderUnavailableError("Simulated remote outage")

    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: ProveedorRoto())

    # S016: el hallazgo tiene que existir (en la base o completo en el cuerpo); antes se inventaba.
    cuerpo = {"archivo": "app/ventas.py", "linea": 3, "regla": "ruff N802"}
    r = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)
    assert r.status_code == 503
    assert r.json() == {
        "codigo": "ia_no_responde",
        "mensaje": "El servicio externo no respondió; lo demás sigue funcionando.",
    }
    assert len(falso.consultas) == 1
    # S033-P2: el servicio atrapa la caída y devuelve «sin_respuesta»; la ruta la cierra con el
    # prefijo «error:» para que no cuente contra la cuota (antes cerraba como «sin_respuesta»).
    assert falso.consultas[0].resultado == "error: sin_respuesta"

    # Comprobar que el servicio sigue atendiendo peticiones después del fallo del proveedor (RNF-12)
    r_salud = cliente.get("/health")
    assert r_salud.status_code == 200


@pytest.mark.parametrize(
    "falla", [ProviderUnavailableError("Simulated remote outage"), TimeoutError("lento")]
)
def test_proveedor_caido_o_lento_con_cuota_1_no_gasta_la_consulta(cliente, falso, monkeypatch, falla):
    """S033-P2 (PA-032.2): 503 y la siguiente no es 429; el intento queda registrado."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")

    class ProveedorRoto(SimulatedProvider):
        async def generate_explanation(self, request, max_output_tokens):
            self.calls += 1
            raise falla

    roto = ProveedorRoto()
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: roto)

    cuerpo = {"archivo": "app/ventas.py", "linea": 3, "regla": "ruff N802"}
    primera = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)
    segunda = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)

    assert (primera.status_code, segunda.status_code) == (503, 503)
    assert segunda.json()["codigo"] in ("ia_no_responde", "tiempo_agotado")
    assert segunda.json()["mensaje"] == "El servicio externo no respondió; lo demás sigue funcionando."
    assert roto.calls == 2
    assert [c.resultado for c in falso.consultas] == ["error: sin_respuesta"] * 2


def test_respuesta_descartada_con_cuota_1_no_gasta_la_consulta(cliente, falso, monkeypatch):
    """S033-P2: una explicación que no cumple el esquema se descarta y no cuenta."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "1")
    invalido = SimulatedProvider(response={"explicacion": "sin los campos del esquema"})
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: invalido)

    cuerpo = {"archivo": "app/ventas.py", "linea": 3, "regla": "ruff N802"}
    primera = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)
    segunda = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)

    assert (primera.status_code, segunda.status_code) == (200, 200)
    assert segunda.json()["estado"] == "sin explicación"
    assert invalido.calls == 2
    assert [c.resultado for c in falso.consultas] == ["error: descartada"] * 2


def test_tokens_y_version_reales_de_gemini_se_propagan(cliente, falso, monkeypatch):
    """A07.5: Los tokens y modelVersion reales devueltos por Gemini llegan a la respuesta y al registro."""
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "gemini", USO_DE_DATOS_POR_PROVEEDOR["gemini"]
    )
    monkeypatch.setenv("LLM_PROVEEDOR", "gemini")

    def transporte_gemini_falso(request, timeout_seconds):
        return {
            "modelVersion": "gemini-2.5-flash-lite-preview-06-17",
            "usageMetadata": {
                "promptTokenCount": 312,
                "candidatesTokenCount": 64,
                "totalTokenCount": 376,
            },
            "candidates": [
                {
                    "finishReason": "STOP",
                    "content": {
                        "parts": [
                            {
                                "text": json.dumps(
                                    {
                                        "hallazgo_id": "h-01",
                                        "archivo": "01_nombres_incorrectos.py",
                                        "linea": 3,
                                        "regla": "ruff N802",
                                        "explicacion": (
                                            "En 01_nombres_incorrectos.py (línea 3), el identificador "
                                            "incumple la regla ruff N802 al usar mixedCase en lugar de snake_case."
                                        ),
                                        "contexto_usado": [],
                                        "advertencias": [],
                                    }
                                )
                            }
                        ]
                    },
                }
            ],
        }

    proveedor_gemini = GeminiProvider(
        api_key="llave-sintetica-prueba",
        model="gemini-2.5-flash-lite",
        transport=transporte_gemini_falso,
    )
    monkeypatch.setattr(
        "app.rutas.explicacion.provider_from_environment", lambda: proveedor_gemini
    )

    cuerpo = {
        "archivo": "01_nombres_incorrectos.py",
        "linea": 3,
        "regla": "ruff N802",
        "severidad": "baja",
        "fragmento": "def CalcularTotal(): pass",
    }
    r = cliente.post(ruta_explicacion(), json=cuerpo, headers=ANA)
    assert r.status_code == 200
    datos = r.json()
    assert datos["modelo"] == "gemini-2.5-flash-lite"
    assert datos["version"] == "gemini-2.5-flash-lite-preview-06-17"
    assert datos["tokens"] == {
        "promptTokenCount": 312,
        "candidatesTokenCount": 64,
        "totalTokenCount": 376,
    }
    assert len(falso.consultas) == 1
    assert falso.consultas[0].tokens_entrada == 312
    assert falso.consultas[0].tokens_salida == 64


# --- S016: el hallazgo nunca se inventa; el que guardó el análisis es el que se explica ----------


def test_hallazgo_inexistente_sin_cuerpo_da_404_y_cero_consultas(cliente, falso, monkeypatch):
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    espia = SimulatedProvider()
    monkeypatch.setattr("app.rutas.explicacion.provider_from_environment", lambda: espia)
    r = cliente.post(ruta_explicacion(hid="no-existe"), headers=ANA)
    assert r.status_code == 404
    assert r.json() == {
        "codigo": "no_encontrado",
        "mensaje": "No encontramos ese hallazgo.",
    }
    assert espia.calls == 0
    assert len(falso.consultas) == 0


def test_se_explica_el_hallazgo_que_guardo_el_analisis(cliente, falso):
    from tests.conftest import hacer_zip, subir_zip

    codigo = "def leer():\n    try:\n        return 1\n    except:\n        return 0\n"
    assert subir_zip(cliente, PROYECTO_ANA, hacer_zip({"app/datos.py": codigo})).status_code == 200
    assert cliente.post(f"/proyectos/{PROYECTO_ANA}/analisis", headers=ANA).status_code == 201
    hallazgos = cliente.get(f"/proyectos/{PROYECTO_ANA}/analisis/ultimo", headers=ANA).json()["hallazgos"]
    h = next(h for h in hallazgos if h["regla"] == "regla propia except-sin-tipo")
    falso.otorgar_aceptacion(
        "token-ana", "ana-id", PROYECTO_ANA, "simulado", USO_DE_DATOS_POR_PROVEEDOR["simulado"]
    )
    # El cuerpo intenta cambiar la identidad del hallazgo: manda la base.
    r = cliente.post(ruta_explicacion(hid=h["id"]), json={"archivo": "otro.py", "linea": 99,
                                                         "regla": "ruff E999"}, headers=ANA)
    assert r.status_code == 200, r.text
    texto = r.json()["explicacion"]
    assert "datos.py" in texto and "4" in texto
    # La cuenta B no puede pedir la explicación de un hallazgo de A
    assert cliente.post(ruta_explicacion(hid=h["id"]), headers=BETO).status_code == 404
