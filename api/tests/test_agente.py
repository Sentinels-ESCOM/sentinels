"""Pruebas unitarias del agente de diagnóstico (app/ia/agente.py, SP6-A06.2–A06.3), sin red."""

import asyncio

import httpx
import pytest

from app.ia.agente import (
    AgenteDiagnostico,
    AgenteSinResumen,
    ResumenRechazado,
    max_pasos_desde_entorno,
)
from app.ia.contracts import ContextItem
from app.ia.enmascarar import EnmascaradoFallo
from app.supabase import ClienteSupabase

H1 = "aaaaaaaa-0000-4000-8000-000000000001"
H2 = "aaaaaaaa-0000-4000-8000-000000000002"
HALLAZGOS = [
    {"id": H1, "archivo": "a.py", "linea": 2, "regla": "RF-07", "severidad": "alta", "mensaje": "m1"},
    {"id": H2, "archivo": "a.py", "linea": 5, "regla": "RF-09", "severidad": "baja", "mensaje": "m2"},
]
ARCHIVOS = {"a.py": "l1\nl2\nl3\nl4\nl5\n"}


class Guion:
    """Proveedor que devuelve, en orden, las respuestas dadas; la última se repite."""

    name = "guion"
    model = "guion-v1"

    def __init__(self, *respuestas):
        self.respuestas = list(respuestas)
        self.calls = 0
        self.recibidos = []
        self.topes = []

    async def generate_agent_step(self, request, max_output_tokens):
        self.calls += 1
        self.recibidos.append(request)
        self.topes.append(max_output_tokens)
        return self.respuestas[min(self.calls - 1, len(self.respuestas) - 1)]


async def leer(ruta):
    return ARCHIVOS.get(ruta)


def agente(proveedor, **extra):
    return AgenteDiagnostico(
        proveedor=proveedor, analisis_id="aid", hallazgos=HALLAZGOS,
        contexto=[ContextItem("E1", "Regla de negocio.")], leer_archivo=leer, **extra,
    )


def correr(a):
    return asyncio.run(a.ejecutar())


def final(resumen="Resumen corto.", prioridad=None):
    return {"resumen": resumen, "prioridad": prioridad if prioridad is not None else [
        {"hallazgo_id": H1, "razon": "Alta."}]}


def test_resumen_de_200_palabras_exactas_pasa():
    resultado = correr(agente(Guion(final(" ".join(["p"] * 200)))))
    assert len(resultado.respuesta["resumen"].split()) == 200


def test_resumen_de_201_palabras_se_rechaza_no_se_recorta():
    with pytest.raises(ResumenRechazado, match="201 palabras"):
        correr(agente(Guion(final(" ".join(["p"] * 201)))))


def test_hallazgo_repetido_se_rechaza():
    repetido = [{"hallazgo_id": H1, "razon": "a"}, {"hallazgo_id": H1, "razon": "b"}]
    with pytest.raises(ResumenRechazado, match="más de una vez"):
        correr(agente(Guion(final(prioridad=repetido))))


def test_id_que_solo_aparece_en_el_texto_no_cuenta_como_existente():
    """Se comprueba contra la lista de hallazgos, no contra lo que diga el resumen."""
    otro = "bbbbbbbb-0000-4000-8000-000000000009"
    with pytest.raises(ResumenRechazado, match="no están en el análisis"):
        correr(agente(Guion(final(f"Atiende {otro} primero.", [{"hallazgo_id": otro, "razon": "x"}]))))


def test_seis_prioridades_las_rechaza_el_esquema():
    seis = [{"hallazgo_id": H1, "razon": str(i)} for i in range(6)]
    with pytest.raises(ResumenRechazado, match="esquema"):
        correr(agente(Guion(final(prioridad=seis))))


@pytest.mark.parametrize("nombre", ["ejecutar", "exec", "run", "shell", "escribir_archivo"])
def test_herramienta_fuera_de_la_lista_blanca_se_rechaza_y_cuenta_como_paso(nombre):
    proveedor = Guion({"herramienta": nombre, "argumentos": {"codigo": "x"}}, final())
    resultado = correr(agente(proveedor))
    assert resultado.pasos == 2
    assert resultado.herramientas_rechazadas == (nombre,)
    assert "no existe" in proveedor.recibidos[1].history[0]["resultado"]["error"]


def test_archivo_ajeno_es_un_error_para_el_modelo_no_una_excepcion():
    proveedor = Guion({"herramienta": "leer_fragmento", "argumentos": {"archivo": "../etc/passwd", "linea": 1}},
                      final())
    correr(agente(proveedor))
    assert "no es del proyecto" in proveedor.recibidos[1].history[0]["resultado"]["error"]


def test_fragmento_trae_tres_lineas_alrededor():
    proveedor = Guion({"herramienta": "leer_fragmento", "argumentos": {"archivo": "a.py", "linea": 4}}, final())
    correr(agente(proveedor))
    resultado = proveedor.recibidos[1].history[0]["resultado"]
    assert (resultado["desde"], resultado["hasta"]) == (1, 5)
    assert resultado["fragmento_no_confiable"] == "l1\nl2\nl3\nl4\nl5"


def test_tope_de_tokens_detiene_al_agente_antes_que_el_de_pasos():
    # 1000 tokens: paso 1 reserva 768, paso 2 los 232 restantes, el 3 ya no se pide.
    proveedor = Guion({"herramienta": "listar_hallazgos"})
    with pytest.raises(AgenteSinResumen, match="tope de tokens"):
        correr(agente(proveedor, max_tokens=1000))
    assert proveedor.calls == 2
    assert proveedor.topes == [768, 232]


def test_detector_que_falla_no_deja_salir_nada():
    proveedor = Guion(final())

    def falla(texto):
        raise RuntimeError("detector roto")

    with pytest.raises(EnmascaradoFallo):
        agente(proveedor, detector=falla)
    assert proveedor.calls == 0


@pytest.mark.parametrize("valor, esperado", [(None, 6), ("", 6), ("4", 4), ("0", 6), ("x", 6)])
def test_max_pasos_desde_entorno(monkeypatch, valor, esperado):
    if valor is None:
        monkeypatch.delenv("AGENTE_MAX_PASOS", raising=False)
    else:
        monkeypatch.setenv("AGENTE_MAX_PASOS", valor)
    assert max_pasos_desde_entorno() == esperado


def test_cliente_supabase_filtra_por_proyecto_y_por_analisis():
    vistas = []
    pid = "11111111-1111-4111-8111-111111111111"
    aid = "00000000-0000-4000-8000-000000000001"

    def handler(request):
        vistas.append(request)
        if request.url.path == "/rest/v1/analisis":
            return httpx.Response(200, json=[{"id": aid}])
        return httpx.Response(200, json=[{"id": H1}])

    cliente = ClienteSupabase("https://x.supabase.co", "anon", transporte=httpx.MockTransport(handler))
    assert cliente.hallazgos_de_analisis("tok", pid, aid) == [{"id": H1}]
    assert vistas[0].url.params["id"] == f"eq.{aid}"
    assert vistas[0].url.params["proyecto_id"] == f"eq.{pid}"
    assert vistas[1].url.params["analisis_id"] == f"eq.{aid}"
    assert vistas[1].url.params["proyecto_id"] == f"eq.{pid}"
    assert vistas[0].headers["Authorization"] == "Bearer tok"


def test_cliente_supabase_analisis_de_otro_proyecto_es_none():
    def handler(request):
        return httpx.Response(200, json=[])

    cliente = ClienteSupabase("https://x.supabase.co", "anon", transporte=httpx.MockTransport(handler))
    assert cliente.hallazgos_de_analisis(
        "tok", "11111111-1111-4111-8111-111111111111", "00000000-0000-4000-8000-000000000001"
    ) is None
    assert cliente.hallazgos_de_analisis("tok", "no-uuid", "tampoco") is None
