"""Pruebas del servicio de alternativas (SP7-A11.2, A11.3 y A11.4; RF-35, ADR-0011).

Sin llave ni red: el proveedor es el simulado con `alternatives_response` fija. Los diffs y sus
`lineas_cambiadas` están escritos a mano (R5), nunca calculados con la función bajo prueba. Las
revisiones son las reales de `verificar_correccion` (motor estático sobre el texto, sin ejecutar).
"""

import asyncio
import logging
from pathlib import Path

import pytest

from app.esquemas_s7 import AlternativasInvalida, validar_alternativas
from app.ia.contracts import CorrectionRequest
from app.ia.service_alternativas import (
    AlternativesService,
    contar_lineas_cambiadas,
    normalizar_diff,
    recontar_cabeceras,
    validar_alternativa,
)
from app.ia.simulated import SimulatedProvider

CODIGO = "def MiFuncion():\n    return 1\n"
ARCHIVOS = [{"ruta": "calculos.py", "contenido": CODIGO}]
HALLAZGO = {
    "id": "h-1", "archivo": "calculos.py", "linea": 1, "regla": "ruff N802", "severidad": "baja",
}

# Cumple las tres revisiones; 1 línea cambiada.
DIFF_1_LINEA = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -1,2 +1,2 @@\n"
    "-def MiFuncion():\n"
    "+def mi_funcion():\n"
    "     return 1\n"
)
# Cumple; otra forma de cambiar 1 línea (para el empate).
DIFF_1_LINEA_OTRA = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -1,2 +1,2 @@\n"
    "-def MiFuncion():\n"
    "+def mifuncion():\n"
    "     return 1\n"
)
# Cumple; 2 líneas cambiadas.
DIFF_2_LINEAS = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -1,2 +1,2 @@\n"
    "-def MiFuncion():\n"
    "-    return 1\n"
    "+def mifuncion():\n"
    "+    return 0 + 1\n"
)
# Cumple; 3 líneas cambiadas (quita 2, agrega 3).
DIFF_3_LINEAS = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -1,2 +1,3 @@\n"
    "-def MiFuncion():\n"
    "-    return 1\n"
    "+def mi_funcion():\n"
    '+    """Devuelve uno."""\n'
    "+    return 1\n"
)
# Aplica pero no resuelve N802 (sigue en CamelCase).
DIFF_NO_RESUELVE = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -1,2 +1,2 @@\n"
    "-def MiFuncion():\n"
    "+def OtraFuncion():\n"
    "     return 1\n"
)
# Aplica pero el archivo corregido no se puede leer.
DIFF_ROMPE_SINTAXIS = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -1,2 +1,2 @@\n"
    "-def MiFuncion():\n"
    "+def mi_funcion(:\n"
    "     return 1\n"
)
# No aplica: el bloque cae fuera del archivo.
DIFF_NO_APLICA = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -999,1 +999,1 @@\n"
    "-linea_que_no_existe\n"
    "+linea_inventada\n"
)
NO_ES_DIFF = "esto no es un diff"

EXPLICACION = {
    "que_cambia": "Renombra la función.",
    "por_que_resuelve": "El nombre deja de estar en CamelCase.",
    "que_conserva": "Lo que devuelve la función.",
}

CONSERVA = {
    "estado": "conserva", "pasan_original": 2, "pasan_corregido": 2, "total": 2,
    "rotas": [], "motivo": None,
}


def _alt(diff: str, **extra) -> dict:
    return {"diff": diff, "explicacion": dict(EXPLICACION), **extra}


def _proponer(respuesta: dict, codigo: str = CODIGO, hallazgo: dict | None = None) -> dict:
    proveedor = SimulatedProvider(alternatives_response=respuesta)
    solicitud = CorrectionRequest(
        finding_id="h-1", file_path="calculos.py", line=1, rule="ruff N802", severity="baja",
        function_code=codigo, file_content=codigo, function_start_line=1, function_end_line=2,
    )
    archivos = [{"ruta": "calculos.py", "contenido": codigo}]
    outcome = asyncio.run(
        AlternativesService(proveedor).propose_alternatives(solicitud, archivos, dict(hallazgo or HALLAZGO))
    )
    validar_alternativas(outcome.respuesta)
    assert proveedor.calls == 1
    return outcome.respuesta


@pytest.fixture(autouse=True)
def sin_red_y_entorno_apagado(monkeypatch):
    monkeypatch.delenv("SANDBOX_ENABLED", raising=False)

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)


@pytest.fixture
def todas_conservan(monkeypatch):
    """Doble de la validación (SP7-A12 todavía no existe): todas conservan el comportamiento."""
    monkeypatch.setattr(
        "app.ia.service_alternativas.validar_alternativa", lambda *args: dict(CONSERVA)
    )


# --- A11.4: los nueve casos (los de candado, cuota y proveedor caído están en la ruta) ----------


def test_tres_alternativas_distintas_con_sus_revisiones():
    datos = _proponer({"alternativas": [_alt(DIFF_3_LINEAS), _alt(DIFF_1_LINEA), _alt(DIFF_2_LINEAS)]})

    alternativas = datos["alternativas"]
    assert [a["id"] for a in alternativas] == ["alt-1", "alt-2", "alt-3"]
    assert [a["diff"] for a in alternativas] == [DIFF_3_LINEAS, DIFF_1_LINEA, DIFF_2_LINEAS]
    assert [a["lineas_cambiadas"] for a in alternativas] == [3, 1, 2]
    assert all(a["veredicto"]["cumple"] is True for a in alternativas)
    assert all(a["veredicto"]["resumen"] == "cumple los 3 criterios" for a in alternativas)
    assert all(a["explicacion"] == EXPLICACION for a in alternativas)
    assert datos["razon_una_sola"] is None


def test_una_sola_trae_la_razon_del_modelo():
    datos = _proponer({
        "alternativas": [_alt(DIFF_1_LINEA)],
        "razon_una_sola": "Solo hay un nombre razonable en snake_case.",
    })

    assert len(datos["alternativas"]) == 1
    assert datos["razon_una_sola"] == "Solo hay un nombre razonable en snake_case."


def test_una_sola_sin_razon_del_modelo_lo_dice():
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA)]})

    assert datos["razon_una_sola"] == "El modelo propuso una sola alternativa y no dio su razón."


# El mismo DIFF_1_LINEA con CRLF y espacios al final de las cabeceras: por sí solo aplica y cumple,
# así que solo la deduplicación lo puede quitar (no el descarte por «no aplica»).
DIFF_1_LINEA_CRLF = (
    "--- a/calculos.py  \r\n"
    "+++ b/calculos.py  \r\n"
    "@@ -1,2 +1,2 @@  \r\n"
    "-def MiFuncion():\r\n"
    "+def mi_funcion():\r\n"
    "     return 1\r\n"
)


def test_repetidas_con_el_mismo_diff_normalizado_cuentan_como_una():
    sola = _proponer({"alternativas": [_alt(DIFF_1_LINEA_CRLF)]})
    assert sola["alternativas"][0]["veredicto"]["cumple"] is True  # la copia sí aplica

    datos = _proponer({
        "alternativas": [_alt(DIFF_1_LINEA), _alt(DIFF_1_LINEA_CRLF), _alt(DIFF_2_LINEAS)]
    })

    assert [a["diff"] for a in datos["alternativas"]] == [DIFF_1_LINEA, DIFF_2_LINEAS]
    assert [a["id"] for a in datos["alternativas"]] == ["alt-1", "alt-2"]
    assert datos["razon_una_sola"] is None


# Misma llave normalizada que DIFF_1_LINEA, pero con espacios al final en la línea «-»: esa línea ya
# no coincide con el archivo, así que por sí sola NO aplica (H1 de la auditoría de S027-P2).
DIFF_1_LINEA_SUCIA = (
    "--- a/calculos.py\n"
    "+++ b/calculos.py\n"
    "@@ -1,2 +1,2 @@\n"
    "-def MiFuncion():   \n"
    "+def mi_funcion():\n"
    "     return 1\n"
)


def test_repetida_cuya_primera_copia_no_aplica_no_tapa_a_la_buena():
    """H1: el orden de llegada no cambia el resultado; la repetida cuenta como tal solo si la anterior aplicó."""
    assert normalizar_diff(DIFF_1_LINEA_SUCIA) == normalizar_diff(DIFF_1_LINEA)
    with pytest.raises(AlternativasInvalida):  # la sucia sola no aplica: no hay ninguna utilizable
        _proponer({"alternativas": [_alt(DIFF_1_LINEA_SUCIA)]})

    sucia_primero = _proponer({"alternativas": [_alt(DIFF_1_LINEA_SUCIA), _alt(DIFF_1_LINEA)]})
    buena_primero = _proponer({"alternativas": [_alt(DIFF_1_LINEA), _alt(DIFF_1_LINEA_SUCIA)]})

    for datos in (sucia_primero, buena_primero):
        assert [a["diff"] for a in datos["alternativas"]] == [DIFF_1_LINEA]
        assert datos["alternativas"][0]["id"] == "alt-1"
        assert datos["alternativas"][0]["lineas_cambiadas"] == 1
        assert datos["alternativas"][0]["veredicto"]["resumen"] == "cumple los 3 criterios"
    # La copia que no aplica es «descartada»; solo es «repetida» si ya hubo otra igual que aplicó.
    assert sucia_primero["razon_una_sola"] == (
        "El modelo propuso 2; se quitó 1 que no se pudo leer o aplicar."
    )
    assert buena_primero["razon_una_sola"] == "El modelo propuso 2; se quitó 1 repetida."


def test_repetidas_con_lineas_vacias_y_espacios_tambien_son_la_misma():
    sucia = DIFF_1_LINEA.replace("\n", "  \r\n").replace("     return 1", "\n     return 1")
    assert normalizar_diff(sucia) == normalizar_diff(DIFF_1_LINEA)

    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA), _alt(sucia)]})

    assert [a["diff"] for a in datos["alternativas"]] == [DIFF_1_LINEA]
    assert datos["razon_una_sola"] == "El modelo propuso 2; se quitó 1 repetida."


def test_repetidas_que_dejan_una_sola_dicen_por_que():
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA), _alt(DIFF_1_LINEA), _alt(DIFF_1_LINEA)]})

    assert len(datos["alternativas"]) == 1
    assert datos["razon_una_sola"] == "El modelo propuso 3; se quitaron 2 repetidas."


def test_una_que_no_se_lee_o_no_aplica_se_descarta_y_se_cuenta():
    datos = _proponer({
        "alternativas": [
            _alt(NO_ES_DIFF),
            _alt(DIFF_1_LINEA),
            {"diff": DIFF_2_LINEAS},  # sin explicación: no se lee
            _alt(DIFF_NO_APLICA),
        ]
    })

    assert [a["diff"] for a in datos["alternativas"]] == [DIFF_1_LINEA]
    assert datos["alternativas"][0]["id"] == "alt-1"
    assert datos["razon_una_sola"] == (
        "El modelo propuso 4; se quitaron 3 que no se pudieron leer o aplicar."
    )


def test_ninguna_utilizable_no_cumple_el_contrato():
    with pytest.raises(AlternativasInvalida):
        _proponer({"alternativas": [_alt(NO_ES_DIFF), _alt(DIFF_NO_APLICA)]})


def test_ninguna_recomendable_aunque_todas_conserven(todas_conservan):
    datos = _proponer({"alternativas": [_alt(DIFF_NO_RESUELVE), _alt(DIFF_ROMPE_SINTAXIS)]})

    assert [a["veredicto"]["cumple"] for a in datos["alternativas"]] == [False, False]
    assert datos["alternativas"][0]["veredicto"]["resumen"] == "no cumple: regla_resuelta"
    assert datos["alternativas"][1]["veredicto"]["resumen"] == (
        "no cumple: sintaxis, regla_resuelta, sin_hallazgos_nuevos"
    )
    assert [a["recomendada"] for a in datos["alternativas"]] == [False, False]


def test_entorno_apagado_no_se_pudo_validar_y_ninguna_recomendada():
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA), _alt(DIFF_2_LINEAS)]})

    for alternativa in datos["alternativas"]:
        assert alternativa["veredicto"]["cumple"] is True
        assert alternativa["validacion"] == {
            "estado": "no se pudo validar", "pasan_original": 0, "pasan_corregido": 0,
            "total": 0, "rotas": [], "motivo": "entorno aislado apagado",
        }
        assert alternativa["recomendada"] is False


@pytest.mark.parametrize("valor", ["false", "1", "yes", ""])
def test_entorno_con_valor_distinto_de_true_cuenta_como_apagado(monkeypatch, valor):
    monkeypatch.setenv("SANDBOX_ENABLED", valor)
    assert validar_alternativa(ARCHIVOS, HALLAZGO, DIFF_1_LINEA)["motivo"] == "entorno aislado apagado"


def test_entorno_encendido_sin_pruebas_generadas_tampoco_es_conserva(monkeypatch):
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA)]})

    validacion = datos["alternativas"][0]["validacion"]
    assert validacion["estado"] == "no se pudo validar"
    assert validacion["motivo"] == "sin pruebas generadas (SP7-A12 pendiente)"
    assert datos["alternativas"][0]["recomendada"] is False


# --- (h) e (i): «recomendada» la calcula el código (ADR-0011) -----------------------------------


def test_h_la_recomendada_del_modelo_se_ignora(todas_conservan):
    datos = _proponer({
        "alternativas": [
            _alt(DIFF_NO_RESUELVE, recomendada=True),
            _alt(DIFF_2_LINEAS, recomendada=False),
        ]
    })

    assert datos["alternativas"][0]["veredicto"]["cumple"] is False
    assert [a["recomendada"] for a in datos["alternativas"]] == [False, True]


def test_h_con_el_entorno_apagado_la_marca_del_modelo_no_basta():
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA, recomendada=True)]})

    assert datos["alternativas"][0]["veredicto"]["cumple"] is True
    assert datos["alternativas"][0]["recomendada"] is False


def test_i_entre_las_que_cumplen_y_conservan_gana_la_de_menos_lineas(todas_conservan):
    datos = _proponer({"alternativas": [_alt(DIFF_3_LINEAS), _alt(DIFF_1_LINEA), _alt(DIFF_2_LINEAS)]})

    assert [a["recomendada"] for a in datos["alternativas"]] == [False, True, False]
    assert sum(a["recomendada"] for a in datos["alternativas"]) == 1


def test_i_si_empatan_gana_la_primera_en_llegar(todas_conservan):
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA_OTRA), _alt(DIFF_1_LINEA)]})

    assert [a["lineas_cambiadas"] for a in datos["alternativas"]] == [1, 1]
    assert [a["recomendada"] for a in datos["alternativas"]] == [True, False]


def test_i_la_que_no_cumple_no_gana_aunque_cambie_menos(todas_conservan):
    datos = _proponer({"alternativas": [_alt(DIFF_3_LINEAS), _alt(DIFF_NO_RESUELVE)]})

    assert [a["lineas_cambiadas"] for a in datos["alternativas"]] == [3, 1]
    assert [a["recomendada"] for a in datos["alternativas"]] == [True, False]


def test_la_que_rompe_el_comportamiento_no_se_recomienda(monkeypatch):
    rompe = {**CONSERVA, "estado": "rompe", "pasan_corregido": 1, "rotas": ["test_uno"]}
    monkeypatch.setattr("app.ia.service_alternativas.validar_alternativa", lambda *args: dict(rompe))
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA), _alt(DIFF_2_LINEAS)]})

    assert [a["recomendada"] for a in datos["alternativas"]] == [False, False]


# --- Detalles ----------------------------------------------------------------------------------


def test_diff_que_termina_en_contexto_en_blanco_no_se_recorta():
    """Regresión (S027-P2): recortar el diff se comía la línea de contexto « » y dejaba de aplicar."""
    codigo = "def MiFuncion():\n    return 1\n\nX = 2\n"
    diff = (
        "--- a/calculos.py\n"
        "+++ b/calculos.py\n"
        "@@ -1,3 +1,3 @@\n"
        "-def MiFuncion():\n"
        "+def mi_funcion():\n"
        "     return 1\n"
        " \n"
    )
    datos = _proponer({"alternativas": [_alt(diff)]}, codigo=codigo)

    assert datos["alternativas"][0]["diff"] == diff
    assert datos["alternativas"][0]["veredicto"]["resumen"] == "cumple los 3 criterios"


def test_mas_de_tres_distintas_se_quedan_las_primeras_tres():
    datos = _proponer({
        "alternativas": [
            _alt(DIFF_1_LINEA), _alt(DIFF_2_LINEAS), _alt(DIFF_3_LINEAS), _alt(DIFF_1_LINEA_OTRA),
        ]
    })

    assert [a["diff"] for a in datos["alternativas"]] == [DIFF_1_LINEA, DIFF_2_LINEAS, DIFF_3_LINEAS]


@pytest.mark.parametrize(
    ("diff", "esperado"),
    [(DIFF_1_LINEA, 1), (DIFF_2_LINEAS, 2), (DIFF_3_LINEAS, 3), (DIFF_NO_RESUELVE, 1)],
)
def test_lineas_cambiadas_contadas_del_diff(diff, esperado):
    assert contar_lineas_cambiadas(diff) == esperado


def test_normalizar_diff_quita_crlf_espacios_al_final_y_lineas_vacias():
    assert normalizar_diff("-a  \r\n\r\n+b\t\n\n") == "-a\n+b"


# --- S030-P8: recuento de las cabeceras @@ y motivo de cada descarte ----------------------------
# Diffs tal como los devolvió gemini-3.5-flash-lite el 8-nov (S030-P7), con su cabecera mal contada.

CORPUS = Path(__file__).resolve().parent / "corpus"

DIFF_P25_CABECERA_MALA = (
    "--- a/pedidos.py\n"
    "+++ b/pedidos.py\n"
    "@@ -21,5 +21,5 @@\n"
    " def record_payment(gateway, order_id):\n"
    '     """Confirma el pago de un pedido mediante el adaptador de pagos."""\n'
    "     try:\n"
    "         gateway.confirm(order_id)\n"
    "-    except Exception:\n"
    "-        pass\n"
    "+    except Exception as e:\n"
    '+        raise RuntimeError(f"Error al confirmar el pago para el pedido {order_id}") from e\n'
)
DIFF_F02_SIN_DOCSTRING = (
    "--- a/original.py\n"
    "+++ b/original.py\n"
    "@@ -4,6 +4,4 @@\n"
    " def unir_etiquetas(etiquetas):\n"
    '-    resultado = ""\n'
    "-    for etiqueta in etiquetas:\n"
    "-        if etiqueta:\n"
    '-            resultado += etiqueta + ","\n'
    '-    return resultado.rstrip(",")\n'
    '+    return ",".join(etiqueta for etiqueta in etiquetas if etiqueta)\n'
)


def _proponer_en(archivos: list[dict], archivo: str, linea: int, regla: str, alternativas: list):
    contenido = next(a["contenido"] for a in archivos if a["ruta"] == archivo)
    solicitud = CorrectionRequest(
        finding_id="h-p8", file_path=archivo, line=linea, rule=regla, severity="media",
        function_code=contenido, file_content=contenido, function_start_line=1,
        function_end_line=len(contenido.splitlines()),
    )
    hallazgo = {"id": "h-p8", "archivo": archivo, "linea": linea, "regla": regla, "severidad": "media"}
    proveedor = SimulatedProvider(alternatives_response={"alternativas": alternativas})
    return asyncio.run(
        AlternativesService(proveedor).propose_alternatives(solicitud, archivos, hallazgo)
    ).respuesta


def _tienda() -> list[dict]:
    raiz = CORPUS / "evaluacion-v2" / "proyectos" / "tienda"
    return [
        {"ruta": p.relative_to(raiz).as_posix(), "contenido": p.read_text(encoding="utf-8")}
        for p in sorted(raiz.rglob("*.py"))
    ]


def _f02() -> list[dict]:
    original = (CORPUS / "validacion" / "f02_concatenacion_bucle" / "original.py").read_text(
        encoding="utf-8"
    )
    return [{"ruta": "original.py", "contenido": original}]


def test_p8_a_cabecera_mal_contada_se_recuenta_y_cumple_los_tres_criterios():
    datos = _proponer_en(
        _tienda(), "pedidos.py", 25, "regla propia except-silencioso",
        [_alt(DIFF_P25_CABECERA_MALA)],
    )

    assert len(datos["alternativas"]) == 1
    alternativa = datos["alternativas"][0]
    assert alternativa["veredicto"]["cumple"] is True
    assert alternativa["veredicto"]["resumen"] == "cumple los 3 criterios"
    # Lo que se guarda y se muestra es el diff con la cabecera ya recontada.
    assert "@@ -21,6 +21,6 @@\n" in alternativa["diff"]
    assert "@@ -21,5 +21,5 @@" not in alternativa["diff"]


def test_p8_b_diff_con_contenido_equivocado_sigue_descartado():
    with pytest.raises(AlternativasInvalida):
        _proponer_en(
            _f02(), "original.py", 9, "concatenación de cadenas en bucle",
            [_alt(DIFF_F02_SIN_DOCSTRING)],
        )


def test_p8_c_dos_bloques_con_las_dos_cabeceras_malas_se_recuentan():
    diff = (
        "--- a/x.py\n"
        "+++ b/x.py\n"
        "@@ -1,1 +1,1 @@ def a():\n"
        " uno\n"
        "-dos\n"
        "+DOS\n"
        "@@ -10,9 +10,1 @@\n"
        " diez\n"
        "\n"
        "-once\n"
        "+ONCE\n"
        "+ONCE_BIS\n"
        "\\ No newline at end of file\n"
    )
    esperado = (
        "--- a/x.py\n"
        "+++ b/x.py\n"
        "@@ -1,2 +1,2 @@ def a():\n"
        " uno\n"
        "-dos\n"
        "+DOS\n"
        "@@ -10,3 +10,4 @@\n"
        " diez\n"
        "\n"
        "-once\n"
        "+ONCE\n"
        "+ONCE_BIS\n"
        "\\ No newline at end of file\n"
    )
    assert recontar_cabeceras(diff) == esperado
    # Bien contado queda igual, y un cuerpo que no se puede leer no se toca.
    assert recontar_cabeceras(esperado) == esperado
    ilegible = "--- a/x.py\n+++ b/x.py\n@@ -1,9 +1,9 @@\n uno\n?raro\n"
    assert recontar_cabeceras(ilegible) == ilegible


def test_p8_d_el_registro_trae_el_motivo_del_descarte(caplog):
    with caplog.at_level(logging.INFO, logger="app.ia.service_alternativas"):
        with pytest.raises(AlternativasInvalida):
            _proponer_en(
                _f02(), "original.py", 9, "concatenación de cadenas en bucle",
                [_alt(DIFF_F02_SIN_DOCSTRING), {"diff": DIFF_1_LINEA}],
            )

    mensajes = [r.getMessage() for r in caplog.records]
    assert (
        "Alternativas: propuesta 1 descartada: no aplica: el bloque 1 no coincide con el archivo "
        "en la línea 4"
    ) in mensajes
    assert (
        "Alternativas: propuesta 2 descartada: no trae diff o alguna de las tres partes de la "
        "explicación"
    ) in mensajes
    # El motivo nunca lleva el diff.
    assert not any("resultado.rstrip" in m for m in mensajes)


# --- SP8-A07.3 (S034): tiempos del contrato v0.8 en las alternativas de optimización ---------


def test_optimizacion_trae_tiempos_no_medido_sin_numeros():
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA)]}, hallazgo={**HALLAZGO, "rf": "RF-18"})
    t = datos["alternativas"][0]["tiempos"]
    assert t["estado"] == "no medido" and t["motivo"] == "entorno aislado apagado"
    assert t["original_ms"] is None and t["mejora_pct"] is None


def test_otro_eje_no_trae_tiempos():
    datos = _proponer({"alternativas": [_alt(DIFF_1_LINEA)]}, hallazgo={**HALLAZGO, "rf": "RF-12"})
    assert "tiempos" not in datos["alternativas"][0]
