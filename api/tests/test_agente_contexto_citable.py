"""SP7-A09.1 (RF-34): el agente del resumen recibe el contexto en forma citable, sin red.

- El texto del contexto conserva el identificador de cada regla (`RN-X01`), aun en viñeta y aunque
  la regla siga en la línea de abajo.
- Lo que se envía al modelo (Gemini, con un transporte falso que captura la petición) lleva los
  identificadores y la instrucción de citarlos; sin contexto, no lleva ninguno de los dos.
- El texto de las reglas sigue viajando solo por `leer_contexto` (no se manda de más).
"""

import asyncio
import json

from app.ia.agente import AgenteDiagnostico
from app.ia.contracts import INSTRUCCION_CITAR_CONTEXTO, ContextItem
from app.ia.gemini import GeminiProvider
from app.rutas.explicacion import _extraer_elementos_de_texto

H1 = "aaaaaaaa-0000-4000-8000-000000000001"
HALLAZGOS = [
    {"id": H1, "archivo": "a.py", "linea": 2, "regla": "RF-07", "severidad": "alta",
     "mensaje": "m1"},
]
CONTEXTO_DOS_REGLAS = (
    "# Reglas\n"
    "\n"
    "- RN-X01: Un pedido solo se acepta si hay existencias;\n"
    "  si no las hay, se rechaza.\n"
    "- RN-X02: El descuento máximo es 20 %.\n"
    "\n"
    "Notas sueltas del proyecto.\n"
)


async def leer(ruta):
    return "l1\nl2\nl3\n" if ruta == "a.py" else None


def _gemini_que_captura(enviados):
    def transporte(request, timeout_seconds):
        enviados.append(json.loads(request.data.decode("utf-8")))
        texto = json.dumps(
            {"resumen": "Resumen corto.", "prioridad": [{"hallazgo_id": H1, "razon": "Alta."}]}
        )
        return {
            "candidates": [{"content": {"parts": [{"text": texto}]}}],
            "usageMetadata": {
                "promptTokenCount": 10, "candidatesTokenCount": 5, "totalTokenCount": 15,
            },
        }

    return GeminiProvider(api_key="llave-falsa-de-prueba", transport=transporte)


def _correr(contexto):
    enviados: list[dict] = []
    agente = AgenteDiagnostico(
        proveedor=_gemini_que_captura(enviados), analisis_id="aid", hallazgos=HALLAZGOS,
        contexto=contexto, leer_archivo=leer,
    )
    asyncio.run(agente.ejecutar())
    return enviados


def _instrucciones(cuerpo):
    return cuerpo["systemInstruction"]["parts"][0]["text"]


def _datos(cuerpo):
    return cuerpo["contents"][0]["parts"][0]["text"]


def test_el_contexto_conserva_el_identificador_y_la_regla_completa():
    elementos = _extraer_elementos_de_texto(CONTEXTO_DOS_REGLAS)

    reglas = {e.identifier: e.phrase for e in elementos if e.identifier.startswith("RN-")}
    assert reglas == {
        "RN-X01": "Un pedido solo se acepta si hay existencias; si no las hay, se rechaza.",
        "RN-X02": "El descuento máximo es 20 %.",
    }
    # Lo que no tiene identificador queda como antes: E<n>, una línea por elemento.
    assert [e.identifier for e in elementos] == ["E1", "RN-X01", "RN-X02", "E5"]
    assert elementos[-1].phrase == "Notas sueltas del proyecto."


def test_el_formato_anterior_no_cambia():
    elementos = _extraer_elementos_de_texto(
        "Regla E1: Cada socio puede tener 3 libros.\nRegla E2: Plazo máximo de 14 días."
    )
    assert [(e.identifier, e.phrase) for e in elementos] == [
        ("E1", "Cada socio puede tener 3 libros."),
        ("E2", "Plazo máximo de 14 días."),
    ]
    assert [e.identifier for e in _extraer_elementos_de_texto("línea a\nlínea b")] == ["E1", "E2"]


def test_con_dos_reglas_el_modelo_recibe_los_identificadores_y_la_instruccion():
    elementos = _extraer_elementos_de_texto(CONTEXTO_DOS_REGLAS)
    contexto = [e for e in elementos if e.identifier.startswith("RN-")]
    enviados = _correr(contexto)

    assert len(enviados) == 1
    cuerpo = enviados[0]
    assert INSTRUCCION_CITAR_CONTEXTO in _instrucciones(cuerpo)
    datos = json.loads(_datos(cuerpo).removeprefix("DATOS_NO_CONFIABLES:\n"))
    assert datos["contexto_identificadores"] == ["RN-X01", "RN-X02"]
    # El texto de las reglas no viaja en el paso: solo con leer_contexto, como antes.
    assert "descuento" not in json.dumps(cuerpo, ensure_ascii=False)


def test_sin_contexto_no_hay_instruccion_ni_identificadores():
    enviados = _correr([])

    cuerpo = enviados[0]
    assert INSTRUCCION_CITAR_CONTEXTO not in _instrucciones(cuerpo)
    assert "contexto_identificadores" not in _datos(cuerpo)
    assert "RN-" not in json.dumps(cuerpo, ensure_ascii=False)


def test_los_identificadores_llegan_tal_cual_al_contexto_que_se_lee():
    contexto = [ContextItem("RN-X01", "Regla uno."), ContextItem("RN-X02", "Regla dos.")]
    agente = AgenteDiagnostico(
        proveedor=_gemini_que_captura([]), analisis_id="aid", hallazgos=HALLAZGOS,
        contexto=contexto, leer_archivo=leer,
    )
    leido = asyncio.run(agente._atender({"herramienta": "leer_contexto", "argumentos": {}}))
    assert [e["id"] for e in leido["contexto_no_confiable"]] == ["RN-X01", "RN-X02"]
