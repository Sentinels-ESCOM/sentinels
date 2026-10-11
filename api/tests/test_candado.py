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
    cuota_diaria_desde_entorno,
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


def consulta_en(creada_en, owner_id=USUARIO, proyecto_id=PROYECTO):
    return RegistroConsulta(
        owner_id=owner_id,
        proyecto_id=proyecto_id,
        proveedor="simulado",
        modelo="determinista-v1",
        tokens_entrada=10,
        tokens_salida=5,
        costo_estimado=0.0,
        duracion_ms=1,
        resultado="completada",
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

    assert len(repositorio.consultas) == 1
    registro = repositorio.consultas[0]
    assert registro.resultado == "error: ProviderUnavailableError"
    assert registro.duracion_ms == 250
    assert registro.tokens_entrada is None
    assert registro.tokens_salida is None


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
