import asyncio
import importlib
from datetime import datetime, timezone

import pytest

from app.ia.candado import (
    Aceptacion,
    CandadoConsultas,
    ConfiguracionInvalidaError,
    Consumo,
    RegistroConsulta,
    RepositorioConsultasEnMemoria,
    consulta_cuenta,
    cuota_diaria_desde_entorno,
    tope_fallidas_desde_entorno,
)
from app.ia.contracts import ExplanationRequest
from app.ia.provider import ProviderUnavailableError
from app.ia.simulated import SimulatedProvider

USUARIO = "usuario-a"
OTRO_USUARIO = "usuario-b"
PROYECTO = "proyecto-1"
OTRO_PROYECTO = "proyecto-2"

# 2026-10-07 18:00 UTC = 12:00 en la Ciudad de México (UTC-6, sin horario de verano desde 2022).
MEDIODIA = datetime(2026, 10, 7, 18, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    monkeypatch.delenv("LLM_CUOTA_DIARIA_POR_USUARIO", raising=False)
    monkeypatch.delenv("CUOTA_TOPE_FALLIDAS", raising=False)

    def red_prohibida(*args, **kwargs):
        raise AssertionError("Las pruebas unitarias no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)


def aceptacion(owner_id=USUARIO, proyecto_id=PROYECTO, revocada_en=None):
    return Aceptacion(
        proyecto_id=proyecto_id,
        owner_id=owner_id,
        proveedor="gemini",
        uso_de_datos="El proveedor no usa los datos enviados para mejorar sus productos.",
        otorgada_en=datetime(2026, 10, 1, 15, 0, tzinfo=timezone.utc),
        revocada_en=revocada_en,
    )


def consulta_en(creada_en, owner_id=USUARIO, proyecto_id=PROYECTO, resultado="completada"):
    return RegistroConsulta(
        owner_id=owner_id,
        proyecto_id=proyecto_id,
        proveedor="simulado",
        modelo="determinista-v1",
        tokens_entrada=10,
        tokens_salida=5,
        costo_estimado=0.0,
        duracion_ms=1,
        resultado=resultado,
        creada_en=creada_en,
    )


def solicitud():
    return ExplanationRequest(
        finding_id="F-001",
        file_path="ejemplo.py",
        line=3,
        rule="S102",
        severity="alta",
        code_fragment="eval(entrada)",
    )


class Cronometro:
    """Devuelve 10.0 al empezar y 10.25 al terminar: 250 ms por llamada."""

    def __init__(self):
        self.lecturas = iter([10.0, 10.25, 20.0, 20.25])

    def __call__(self):
        return next(self.lecturas)


def candado(repositorio, cuota=20, reloj=MEDIODIA):
    return CandadoConsultas(
        repositorio, cuota_diaria=cuota, reloj=lambda: reloj, cronometro=Cronometro()
    )


def ejecutar(candado_consultas, proveedor, usuario_id=USUARIO, proyecto_id=PROYECTO):
    return asyncio.run(
        candado_consultas.ejecutar_con_candado(
            usuario_id,
            proyecto_id,
            lambda: proveedor.generate_explanation(solicitud(), 256),
            proveedor=proveedor.name,
            modelo=proveedor.model,
            medir_consumo=lambda _: Consumo(
                tokens_entrada=120, tokens_salida=80, costo_estimado=0.0004
            ),
        )
    )


def test_sin_aceptacion_niega_con_403_y_no_llama_al_proveedor():
    repositorio = RepositorioConsultasEnMemoria()
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio), proveedor)

    assert resultado.permitido is False
    assert resultado.verificacion.motivo == "sin_aceptacion"
    assert resultado.verificacion.codigo_http == 403
    assert "no está aceptado" in resultado.verificacion.mensaje
    assert proveedor.calls == 0
    assert repositorio.consultas == []


def test_aceptacion_revocada_niega_con_403_y_no_llama_al_proveedor():
    revocada = datetime(2026, 10, 5, 16, 0, tzinfo=timezone.utc)
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion(revocada_en=revocada)])
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio), proveedor)

    assert resultado.permitido is False
    assert resultado.verificacion.motivo == "sin_aceptacion"
    assert resultado.verificacion.codigo_http == 403
    assert proveedor.calls == 0


def test_cuota_agotada_niega_con_429_y_no_llama_al_proveedor():
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()],
        consultas=[
            consulta_en(datetime(2026, 10, 7, 15, 0, tzinfo=timezone.utc)),
            consulta_en(datetime(2026, 10, 7, 17, 30, tzinfo=timezone.utc)),
        ],
    )
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio, cuota=2), proveedor)

    assert resultado.permitido is False
    assert resultado.verificacion.motivo == "cuota_agotada"
    assert resultado.verificacion.codigo_http == 429
    assert "cuota diaria de 2" in resultado.verificacion.mensaje
    assert proveedor.calls == 0
    assert len(repositorio.consultas) == 2


def test_cuota_cero_niega_aunque_haya_aceptacion():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio, cuota=0), proveedor)

    assert resultado.permitido is False
    assert resultado.verificacion.motivo == "cuota_agotada"
    assert resultado.verificacion.codigo_http == 429
    assert proveedor.calls == 0


def test_consulta_de_ayer_en_hora_de_mexico_no_cuenta():
    # Ahora: 00:01 del 7-oct en México (06:01 UTC). La consulta previa fue a las 23:59
    # del 6-oct en México, que en UTC ya es 7-oct: un conteo por día UTC la contaría.
    ahora = datetime(2026, 10, 7, 6, 1, tzinfo=timezone.utc)
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()],
        consultas=[consulta_en(datetime(2026, 10, 7, 5, 59, tzinfo=timezone.utc))],
    )
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio, cuota=1, reloj=ahora), proveedor)

    assert resultado.permitido is True
    assert proveedor.calls == 1


def test_consulta_de_las_00_00_de_hoy_en_mexico_si_cuenta():
    ahora = datetime(2026, 10, 7, 6, 1, tzinfo=timezone.utc)
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()],
        consultas=[consulta_en(datetime(2026, 10, 7, 6, 0, tzinfo=timezone.utc))],
    )
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio, cuota=1, reloj=ahora), proveedor)

    assert resultado.verificacion.motivo == "cuota_agotada"
    assert proveedor.calls == 0


def test_consulta_permitida_deja_un_registro_con_tokens_y_duracion():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio), proveedor)

    assert resultado.permitido is True
    assert resultado.verificacion.codigo_http == 200
    assert resultado.valor["hallazgo_id"] == "F-001"
    assert proveedor.calls == 1
    assert repositorio.consultas == [
        RegistroConsulta(
            owner_id="usuario-a",
            proyecto_id="proyecto-1",
            proveedor="simulado",
            modelo="determinista-v1",
            tokens_entrada=120,
            tokens_salida=80,
            costo_estimado=0.0004,
            duracion_ms=250,
            resultado="completada",
            creada_en=datetime(2026, 10, 7, 18, 0, tzinfo=timezone.utc),
        )
    ]
    assert resultado.registro == repositorio.consultas[0]


def test_dos_consultas_permitidas_dejan_dos_registros():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])
    proveedor = SimulatedProvider()
    candado_consultas = candado(repositorio)

    ejecutar(candado_consultas, proveedor)
    ejecutar(candado_consultas, proveedor)

    assert proveedor.calls == 2
    assert len(repositorio.consultas) == 2


def test_aceptacion_de_otro_usuario_no_habilita_la_consulta():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion(owner_id=OTRO_USUARIO)])
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio), proveedor)

    assert resultado.verificacion.motivo == "sin_aceptacion"
    assert resultado.verificacion.codigo_http == 403
    assert proveedor.calls == 0


def test_aceptacion_de_otro_proyecto_no_habilita_la_consulta():
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion(proyecto_id=OTRO_PROYECTO)]
    )
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio), proveedor)

    assert resultado.verificacion.motivo == "sin_aceptacion"
    assert proveedor.calls == 0


def test_la_cuota_es_por_usuario_y_suma_todos_sus_proyectos():
    hoy = datetime(2026, 10, 7, 16, 0, tzinfo=timezone.utc)
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()],
        consultas=[
            consulta_en(hoy, owner_id=OTRO_USUARIO),
            consulta_en(hoy, proyecto_id=OTRO_PROYECTO),
        ],
    )

    # Cuota 2: la de otro usuario no cuenta y la de otro proyecto propio sí.
    permitida = ejecutar(candado(repositorio, cuota=2), SimulatedProvider())
    negada = ejecutar(candado(repositorio, cuota=2), SimulatedProvider())

    assert permitida.permitido is True
    assert negada.verificacion.motivo == "cuota_agotada"


def test_llamada_que_falla_se_registra_y_la_excepcion_sigue():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])

    async def llamada_fallida():
        raise ProviderUnavailableError("sin respuesta", http_status=503)

    with pytest.raises(ProviderUnavailableError):
        asyncio.run(
            candado(repositorio).ejecutar_con_candado(
                USUARIO, PROYECTO, llamada_fallida, proveedor="gemini", modelo="gemini-x"
            )
        )

    # El intento se sigue registrando (sirve para medir), aunque ya no cuente contra la cuota.
    assert len(repositorio.consultas) == 1
    registro = repositorio.consultas[0]
    assert registro.resultado == "error: ProviderUnavailableError"
    assert registro.duracion_ms == 250
    assert registro.tokens_entrada is None
    assert registro.tokens_salida is None
    # S033-P2 (PA-032.2): con cuota 1, la siguiente consulta sí pasa.
    proveedor = SimulatedProvider()
    siguiente = ejecutar(candado(repositorio, cuota=1), proveedor)
    assert siguiente.permitido is True
    assert proveedor.calls == 1


def test_falla_al_medir_consumo_igual_registra_la_consulta():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])
    proveedor = SimulatedProvider()

    def medicion_rota(_):
        raise KeyError("usage")

    with pytest.raises(KeyError):
        asyncio.run(
            candado(repositorio).ejecutar_con_candado(
                USUARIO,
                PROYECTO,
                lambda: proveedor.generate_explanation(solicitud(), 256),
                proveedor=proveedor.name,
                modelo=proveedor.model,
                medir_consumo=medicion_rota,
            )
        )

    assert proveedor.calls == 1
    assert [c.resultado for c in repositorio.consultas] == [
        "completada; consumo no medido: KeyError"
    ]


def test_registrar_consulta_directo_guarda_los_campos():
    repositorio = RepositorioConsultasEnMemoria()

    registro = asyncio.run(
        candado(repositorio).registrar_consulta(
            USUARIO,
            PROYECTO,
            proveedor="gemini",
            modelo="gemini-3.5-flash-lite",
            tokens_entrada=300,
            tokens_salida=150,
            costo_estimado=0.0012,
            duracion_ms=840,
            resultado="completada",
        )
    )

    assert repositorio.consultas == [registro]
    assert registro.tokens_entrada == 300
    assert registro.tokens_salida == 150
    assert registro.duracion_ms == 840
    assert registro.creada_en == datetime(2026, 10, 7, 18, 0, tzinfo=timezone.utc)


# --- SP5-A09.1: reserva atómica -----------------------------------------------------------------


def simultaneas(candado_consultas, proveedor, cuantas):
    """Lanza `cuantas` consultas del mismo usuario a la vez y devuelve sus resultados."""

    async def todas():
        return await asyncio.gather(
            *(
                candado_consultas.ejecutar_con_candado(
                    USUARIO,
                    PROYECTO,
                    lambda: proveedor.generate_explanation(solicitud(), 256),
                    proveedor=proveedor.name,
                    modelo=proveedor.model,
                )
                for _ in range(cuantas)
            )
        )

    return asyncio.run(todas())


def test_dos_consultas_simultaneas_con_cuota_1_una_pasa_y_otra_recibe_429():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])
    # El proveedor tarda: la segunda consulta llega mientras la primera sigue esperando al modelo.
    proveedor = SimulatedProvider(delay_seconds=0.05)
    candado_consultas = CandadoConsultas(repositorio, cuota_diaria=1, reloj=lambda: MEDIODIA)

    resultados = simultaneas(candado_consultas, proveedor, 2)

    assert sorted(r.verificacion.codigo_http for r in resultados) == [200, 429]
    assert proveedor.calls == 1
    assert len(repositorio.consultas) == 1
    assert repositorio.consultas[0].resultado == "completada"


def test_cinco_simultaneas_con_cuota_3_pasan_exactamente_3():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])
    proveedor = SimulatedProvider(delay_seconds=0.05)
    candado_consultas = CandadoConsultas(repositorio, cuota_diaria=3, reloj=lambda: MEDIODIA)

    resultados = simultaneas(candado_consultas, proveedor, 5)

    assert sorted(r.verificacion.codigo_http for r in resultados) == [200, 200, 200, 429, 429]
    assert proveedor.calls == 3
    assert len(repositorio.consultas) == 3


def test_la_reserva_existe_antes_de_llamar_al_proveedor():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])
    vistas_durante_la_llamada = []

    async def llamada():
        vistas_durante_la_llamada.extend(c.resultado for c in repositorio.consultas)
        return {"ok": True}

    resultado = asyncio.run(
        candado(repositorio).ejecutar_con_candado(
            USUARIO, PROYECTO, llamada, proveedor="gemini", modelo="gemini-x"
        )
    )

    assert resultado.permitido is True
    assert vistas_durante_la_llamada == ["en_curso"]
    assert [c.resultado for c in repositorio.consultas] == ["completada"]


def test_reservar_con_cuota_agotada_devuelve_none_y_no_registra():
    hoy = datetime(2026, 10, 7, 16, 0, tzinfo=timezone.utc)
    repositorio = RepositorioConsultasEnMemoria(consultas=[consulta_en(hoy)])
    desde = datetime(2026, 10, 7, 6, 0, tzinfo=timezone.utc)
    hasta = datetime(2026, 10, 8, 6, 0, tzinfo=timezone.utc)

    reserva_id = asyncio.run(
        repositorio.reservar_consulta(consulta_en(MEDIODIA), 1, desde, hasta)
    )

    assert reserva_id is None
    assert len(repositorio.consultas) == 1


def test_cerrar_anota_tokens_duracion_y_resultado_y_no_se_cierra_dos_veces():
    repositorio = RepositorioConsultasEnMemoria()
    desde = datetime(2026, 10, 7, 6, 0, tzinfo=timezone.utc)
    hasta = datetime(2026, 10, 8, 6, 0, tzinfo=timezone.utc)
    reserva = RegistroConsulta(
        owner_id=USUARIO, proyecto_id=PROYECTO, proveedor="gemini", modelo="gemini-x",
        tokens_entrada=0, tokens_salida=0, costo_estimado=0.0, duracion_ms=0,
        resultado="en_curso", creada_en=MEDIODIA,
    )

    async def reservar_y_cerrar():
        reserva_id = await repositorio.reservar_consulta(reserva, 5, desde, hasta)
        primera = await repositorio.cerrar_consulta(
            reserva_id, tokens_entrada=300, tokens_salida=150, costo_estimado=0.0012,
            duracion_ms=840, resultado="completada",
        )
        segunda = await repositorio.cerrar_consulta(
            reserva_id, tokens_entrada=1, tokens_salida=1, costo_estimado=0.0,
            duracion_ms=1, resultado="error: X",
        )
        desconocida = await repositorio.cerrar_consulta(
            "no-existe", tokens_entrada=1, tokens_salida=1, costo_estimado=0.0,
            duracion_ms=1, resultado="completada",
        )
        return primera, segunda, desconocida

    assert asyncio.run(reservar_y_cerrar()) == (True, False, False)
    fila = repositorio.consultas[0]
    assert (fila.tokens_entrada, fila.tokens_salida, fila.costo_estimado) == (300, 150, 0.0012)
    assert (fila.duracion_ms, fila.resultado) == (840, "completada")


def test_cerrar_como_en_curso_se_rechaza():
    repositorio = RepositorioConsultasEnMemoria()
    with pytest.raises(ValueError, match="en_curso"):
        asyncio.run(
            repositorio.cerrar_consulta(
                "x", tokens_entrada=None, tokens_salida=None, costo_estimado=None,
                duracion_ms=0, resultado="en_curso",
            )
        )


def test_una_reserva_que_nunca_se_cerro_sigue_contando():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])
    desde = datetime(2026, 10, 7, 6, 0, tzinfo=timezone.utc)
    hasta = datetime(2026, 10, 8, 6, 0, tzinfo=timezone.utc)
    huerfana = RegistroConsulta(
        owner_id=USUARIO, proyecto_id=PROYECTO, proveedor="gemini", modelo="gemini-x",
        tokens_entrada=0, tokens_salida=0, costo_estimado=0.0, duracion_ms=0,
        resultado="en_curso", creada_en=MEDIODIA,
    )
    asyncio.run(repositorio.reservar_consulta(huerfana, 1, desde, hasta))
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio, cuota=1), proveedor)

    assert resultado.verificacion.codigo_http == 429
    assert proveedor.calls == 0


def _falla_con(error):
    async def llamada_fallida():
        raise error

    return llamada_fallida


def _ejecutar_fallida(repositorio, error, cuota=1):
    with pytest.raises(type(error)):
        asyncio.run(
            candado(repositorio, cuota=cuota).ejecutar_con_candado(
                USUARIO, PROYECTO, _falla_con(error), proveedor="gemini", modelo="gemini-x"
            )
        )


# S033-P2 (PA-032.2, decisión de Luis 10-nov 21:13 y 11-nov 13:11): una consulta que cierra como
# «error: …» queda registrada pero NO cuenta contra la cuota diaria. Antes esta prueba afirmaba lo
# contrario (`…_y_cuenta`: la siguiente daba 429).
def test_error_del_proveedor_deja_la_reserva_cerrada_como_error_y_no_cuenta():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])

    _ejecutar_fallida(repositorio, ProviderUnavailableError("sin respuesta", http_status=503))
    proveedor = SimulatedProvider()
    siguiente = ejecutar(candado(repositorio, cuota=1), proveedor)

    assert siguiente.permitido is True
    assert proveedor.calls == 1
    assert [c.resultado for c in repositorio.consultas] == [
        "error: ProviderUnavailableError", "completada"
    ]


@pytest.mark.parametrize(
    "error, cierre",
    [
        (TimeoutError("el proveedor tardó"), "error: TimeoutError"),
        (ValueError("respuesta que no cumple el esquema"), "error: ValueError"),
        (RuntimeError("falla interna"), "error: RuntimeError"),
    ],
)
def test_tiempo_agotado_respuesta_invalida_y_error_interno_no_cuentan(error, cierre):
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])

    _ejecutar_fallida(repositorio, error)
    proveedor = SimulatedProvider()
    siguiente = ejecutar(candado(repositorio, cuota=1), proveedor)

    assert siguiente.permitido is True
    assert proveedor.calls == 1
    assert repositorio.consultas[0].resultado == cierre


def test_cancelada_si_cuenta():
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()])

    _ejecutar_fallida(repositorio, asyncio.CancelledError())
    proveedor = SimulatedProvider()
    siguiente = ejecutar(candado(repositorio, cuota=1), proveedor)

    assert repositorio.consultas[0].resultado == "cancelada"
    assert siguiente.verificacion.codigo_http == 429
    assert siguiente.verificacion.motivo == "cuota_agotada"
    assert proveedor.calls == 0


def test_completada_sin_consumo_medido_si_cuenta():
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()],
        consultas=[consulta_en(MEDIODIA, resultado="completada; consumo no medido: KeyError")],
    )
    proveedor = SimulatedProvider()

    siguiente = ejecutar(candado(repositorio, cuota=1), proveedor)

    assert siguiente.verificacion.motivo == "cuota_agotada"
    assert proveedor.calls == 0


def test_las_fallidas_no_llenan_la_cuota_pero_las_completadas_si():
    fallidas = [consulta_en(MEDIODIA, resultado="error: ProviderUnavailableError")] * 3
    repositorio = RepositorioConsultasEnMemoria(aceptaciones=[aceptacion()], consultas=list(fallidas))

    permitida = ejecutar(candado(repositorio, cuota=1), SimulatedProvider())
    negada = ejecutar(candado(repositorio, cuota=1), SimulatedProvider())

    assert permitida.permitido is True
    assert negada.verificacion.motivo == "cuota_agotada"


@pytest.mark.parametrize(
    "resultado, cuenta",
    [
        ("en_curso", True),
        ("completada", True),
        ("completada; consumo no medido: KeyError", True),
        ("cancelada", True),
        ("error: ProviderUnavailableError", False),
        ("error: sin_respuesta", False),
        ("error:", False),
        # Solo el prefijo exacto «error:» deja de contar.
        ("Error: X", True),
        ("sin corrección", True),
    ],
)
def test_que_cuenta_contra_la_cuota(resultado, cuenta):
    assert consulta_cuenta(resultado) is cuenta


# --- Tope de fallidas (S033-P2): 20 «error:» en el día → 429 propio, sin llamar al proveedor ------

MENSAJE_INTENTOS_AGOTADOS = (
    "Hoy hubo demasiados intentos fallidos con la IA. Vuelve a intentarlo mañana."
)


def _con_fallidas(n, owner_id=USUARIO, creada_en=MEDIODIA):
    return [
        consulta_en(creada_en, owner_id=owner_id, resultado="error: ProviderUnavailableError")
        for _ in range(n)
    ]


def test_con_20_fallidas_la_21_da_429_propio_y_no_llama_al_proveedor():
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()], consultas=_con_fallidas(20)
    )
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio, cuota=20), proveedor)

    assert resultado.permitido is False
    assert resultado.verificacion.codigo_http == 429
    assert resultado.verificacion.motivo == "ia_intentos_agotados"
    assert resultado.verificacion.mensaje == MENSAJE_INTENTOS_AGOTADOS
    assert proveedor.calls == 0
    assert len(repositorio.consultas) == 20


def test_con_19_fallidas_si_llama_al_proveedor():
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()], consultas=_con_fallidas(19)
    )
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio, cuota=20), proveedor)

    assert resultado.permitido is True
    assert proveedor.calls == 1


def test_verificar_consulta_niega_con_el_tope_antes_de_preparar_nada():
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()], consultas=_con_fallidas(20)
    )

    verificacion = asyncio.run(candado(repositorio).verificar_consulta(USUARIO, PROYECTO))

    assert verificacion.codigo_http == 429
    assert verificacion.motivo == "ia_intentos_agotados"
    assert verificacion.mensaje == MENSAJE_INTENTOS_AGOTADOS


def test_las_fallidas_de_otro_usuario_o_de_ayer_no_cuentan_para_el_tope():
    ayer = datetime(2026, 10, 7, 5, 30, tzinfo=timezone.utc)  # 23:30 del 6-oct en México
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()],
        consultas=_con_fallidas(20, owner_id=OTRO_USUARIO) + _con_fallidas(20, creada_en=ayer),
    )
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio), proveedor)

    assert resultado.permitido is True
    assert proveedor.calls == 1


def test_el_tope_sale_del_entorno(monkeypatch):
    monkeypatch.setenv("CUOTA_TOPE_FALLIDAS", "3")
    repositorio = RepositorioConsultasEnMemoria(
        aceptaciones=[aceptacion()], consultas=_con_fallidas(3)
    )
    proveedor = SimulatedProvider()

    resultado = ejecutar(candado(repositorio), proveedor)

    assert resultado.verificacion.motivo == "ia_intentos_agotados"
    assert proveedor.calls == 0


def test_tope_por_defecto_es_20(monkeypatch):
    assert tope_fallidas_desde_entorno() == 20
    monkeypatch.setenv("CUOTA_TOPE_FALLIDAS", " ")
    assert tope_fallidas_desde_entorno() == 20
    monkeypatch.setenv("CUOTA_TOPE_FALLIDAS", "7")
    assert tope_fallidas_desde_entorno() == 7


@pytest.mark.parametrize("valor", ["0", "-1", "veinte", "2.5"])
def test_tope_invalido_falla_con_mensaje_claro(monkeypatch, valor):
    monkeypatch.setenv("CUOTA_TOPE_FALLIDAS", valor)
    with pytest.raises(ConfiguracionInvalidaError, match="CUOTA_TOPE_FALLIDAS"):
        tope_fallidas_desde_entorno()


def test_cuota_por_defecto_es_20(monkeypatch):
    assert cuota_diaria_desde_entorno() == 20
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "")
    assert cuota_diaria_desde_entorno() == 20


def test_cuota_se_lee_del_entorno(monkeypatch):
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "5")
    assert cuota_diaria_desde_entorno() == 5
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "0")
    assert cuota_diaria_desde_entorno() == 0


@pytest.mark.parametrize("valor", ["-1", "veinte", "2.5"])
def test_cuota_invalida_falla_con_mensaje_claro(monkeypatch, valor):
    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", valor)
    with pytest.raises(ConfiguracionInvalidaError, match="LLM_CUOTA_DIARIA_POR_USUARIO"):
        cuota_diaria_desde_entorno()


def test_la_api_no_arranca_con_cuota_invalida(monkeypatch):
    import app.main

    monkeypatch.setenv("LLM_CUOTA_DIARIA_POR_USUARIO", "-3")
    try:
        with pytest.raises(ConfiguracionInvalidaError, match="no puede ser negativa"):
            importlib.reload(app.main)
    finally:
        monkeypatch.delenv("LLM_CUOTA_DIARIA_POR_USUARIO")
        importlib.reload(app.main)
    assert app.main.CUOTA_DIARIA_POR_USUARIO == 20
