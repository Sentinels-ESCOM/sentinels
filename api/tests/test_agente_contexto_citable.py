"""SP7-A09.1 y SP8-A11.1 (RF-34): el agente del resumen recibe el contexto en forma citable, sin red.

- El texto del contexto conserva el identificador de cada regla (`RN-X01`), aun en viñeta y aunque
  la regla siga en la línea de abajo.
- Lo que se envía al modelo (Gemini y Claude, con un transporte falso que captura la petición) lleva
  los identificadores, la instrucción de citarlos y, desde SP8-A11.1, el texto enmascarado de las
  reglas bajo DATOS_NO_CONFIABLES en cada paso; sin contexto, no lleva nada de eso.
- El texto que viaja en el paso tiene tope (`MAX_CARACTERES_CONTEXTO_EN_PASO`): lo que no cabe se
  recorta y se marca; `leer_contexto` sigue devolviendo el contexto completo.
"""

import asyncio
import json

from app.ia.agente import AgenteDiagnostico
from app.ia.claude import ClaudeProvider
from app.ia.contracts import INSTRUCCION_CITAR_CONTEXTO, ContextItem
from app.ia.enmascarar import MARCA_SECRETO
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


def _claude_que_captura(enviados):
    def transporte(request, timeout_seconds):
        enviados.append(json.loads(request.data.decode("utf-8")))
        return {
            "id": "msg_prueba",
            "model": "claude-haiku-5-5",
            "content": [{
                "type": "tool_use", "id": "toolu_prueba", "name": "paso_agente",
                "input": {"resumen": "Resumen corto.",
                          "prioridad": [{"hallazgo_id": H1, "razon": "Alta."}]},
            }],
            "usage": {"input_tokens": 10, "output_tokens": 5},
        }

    return ClaudeProvider(api_key="llave-falsa-de-prueba", transport=transporte)


def _correr(contexto, fabrica=_gemini_que_captura):
    enviados: list[dict] = []
    agente = AgenteDiagnostico(
        proveedor=fabrica(enviados), analisis_id="aid", hallazgos=HALLAZGOS,
        contexto=contexto, leer_archivo=leer,
    )
    asyncio.run(agente.ejecutar())
    return enviados


def _datos_del_paso(cuerpo):
    texto = _datos(cuerpo)
    assert texto.startswith("DATOS_NO_CONFIABLES:\n")
    return json.loads(texto.removeprefix("DATOS_NO_CONFIABLES:\n"))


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
    # SP8-A11.1 sustituye a SP7-A09.1: el texto de las reglas YA viaja en el paso (bajo
    # DATOS_NO_CONFIABLES), no solo cuando el modelo pide leer_contexto.
    assert "descuento" in json.dumps(datos, ensure_ascii=False)


def test_paso_1_lleva_el_texto_del_contexto_bajo_datos_no_confiables():
    """SP8-A11.1 (R4): el modelo ve el texto de RN-X01 desde el paso 1, sin pedir leer_contexto."""
    elementos = _extraer_elementos_de_texto(CONTEXTO_DOS_REGLAS)
    contexto = [e for e in elementos if e.identifier.startswith("RN-")]
    cuerpo = _correr(contexto)[0]

    assert INSTRUCCION_CITAR_CONTEXTO in _instrucciones(cuerpo)
    texto_datos = _datos(cuerpo)
    assert texto_datos.startswith("DATOS_NO_CONFIABLES:\n")
    datos = json.loads(texto_datos.removeprefix("DATOS_NO_CONFIABLES:\n"))
    assert datos["contexto_no_confiable"] == [
        {"id": "RN-X01", "frase": "Un pedido solo se acepta si hay existencias; si no las hay, se rechaza."},
        {"id": "RN-X02", "frase": "El descuento máximo es 20 %."},
    ]
    # El texto no se cuela en las instrucciones: es dato, no órdenes.
    assert "descuento" not in _instrucciones(cuerpo)
    assert "contexto_recortado" not in datos


def test_claude_tambien_lleva_el_texto_del_contexto_en_el_paso():
    contexto = [ContextItem("RN-X01", "El descuento máximo es 20 %.")]
    cuerpo = _correr(contexto, fabrica=_claude_que_captura)[0]

    assert INSTRUCCION_CITAR_CONTEXTO in cuerpo["system"]
    contenido = cuerpo["messages"][0]["content"]
    assert contenido.startswith("DATOS_NO_CONFIABLES:\n")
    datos = json.loads(contenido.removeprefix("DATOS_NO_CONFIABLES:\n"))
    assert datos["contexto_identificadores"] == ["RN-X01"]
    assert datos["contexto_no_confiable"] == [{"id": "RN-X01", "frase": "El descuento máximo es 20 %."}]
    assert "descuento" not in cuerpo["system"]


def test_sin_contexto_no_hay_instruccion_ni_identificadores():
    enviados = _correr([])

    cuerpo = enviados[0]
    assert INSTRUCCION_CITAR_CONTEXTO not in _instrucciones(cuerpo)
    assert "contexto_identificadores" not in _datos(cuerpo)
    assert "contexto_no_confiable" not in _datos(cuerpo)
    assert "contexto_recortado" not in _datos(cuerpo)
    assert "RN-" not in json.dumps(cuerpo, ensure_ascii=False)


def test_sin_contexto_claude_tampoco_lleva_nada():
    cuerpo = _correr([], fabrica=_claude_que_captura)[0]

    assert INSTRUCCION_CITAR_CONTEXTO not in cuerpo["system"]
    assert "contexto_no_confiable" not in cuerpo["messages"][0]["content"]
    assert "contexto_identificadores" not in cuerpo["messages"][0]["content"]


# Llave de ejemplo de la documentación de AWS (no es real); el detector la marca como secreto.
LLAVE_DE_EJEMPLO = "AKIAIOSFODNN7EXAMPLE"


def test_el_texto_del_contexto_sale_enmascarado_en_el_paso_igual_que_por_leer_contexto():
    contexto = [ContextItem("RN-X01", f"La integración usa la llave {LLAVE_DE_EJEMPLO} del banco.")]
    enviados: list[dict] = []
    agente = AgenteDiagnostico(
        proveedor=_gemini_que_captura(enviados), analisis_id="aid", hallazgos=HALLAZGOS,
        contexto=contexto, leer_archivo=leer,
    )
    asyncio.run(agente.ejecutar())
    leido = asyncio.run(agente._atender({"herramienta": "leer_contexto", "argumentos": {}}))

    cuerpo = enviados[0]
    assert LLAVE_DE_EJEMPLO not in json.dumps(cuerpo, ensure_ascii=False)
    en_paso = _datos_del_paso(cuerpo)["contexto_no_confiable"]
    assert en_paso == [{"id": "RN-X01", "frase": f"La integración usa la llave {MARCA_SECRETO} del banco."}]
    assert en_paso == leido["contexto_no_confiable"]


def test_un_contexto_mas_largo_que_el_tope_sale_recortado_y_marcado():
    # 3 reglas de 2,000 caracteres: con el tope de 4,000 (id + frase), la 1.ª cabe entera
    # (6 + 2,000), la 2.ª se corta a 4,000 - 2,006 - 6 = 1,988 caracteres y la 3.ª no viaja.
    contexto = [
        ContextItem("RN-L01", "a" * 2000),
        ContextItem("RN-L02", "b" * 2000),
        ContextItem("RN-L03", "c" * 2000),
    ]
    enviados: list[dict] = []
    agente = AgenteDiagnostico(
        proveedor=_gemini_que_captura(enviados), analisis_id="aid", hallazgos=HALLAZGOS,
        contexto=contexto, leer_archivo=leer,
    )
    asyncio.run(agente.ejecutar())
    datos = _datos_del_paso(enviados[0])

    assert datos["contexto_recortado"] is True
    en_paso = datos["contexto_no_confiable"]
    assert [e["id"] for e in en_paso] == ["RN-L01", "RN-L02"]
    assert en_paso[0]["frase"] == "a" * 2000
    assert en_paso[1]["frase"] == "b" * 1988 + " [recortado]"
    # Los identificadores van todos, y leer_contexto sigue entregando el contexto completo.
    assert datos["contexto_identificadores"] == ["RN-L01", "RN-L02", "RN-L03"]
    leido = asyncio.run(agente._atender({"herramienta": "leer_contexto", "argumentos": {}}))
    assert [len(e["frase"]) for e in leido["contexto_no_confiable"]] == [2000, 2000, 2000]


def test_los_identificadores_llegan_tal_cual_al_contexto_que_se_lee():
    contexto = [ContextItem("RN-X01", "Regla uno."), ContextItem("RN-X02", "Regla dos.")]
    agente = AgenteDiagnostico(
        proveedor=_gemini_que_captura([]), analisis_id="aid", hallazgos=HALLAZGOS,
        contexto=contexto, leer_archivo=leer,
    )
    leido = asyncio.run(agente._atender({"herramienta": "leer_contexto", "argumentos": {}}))
    assert [e["id"] for e in leido["contexto_no_confiable"]] == ["RN-X01", "RN-X02"]
