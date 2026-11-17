"""Pruebas unitarias sin red para `app.ia.benchmark` (RNF-17 / SP7-A08 / SP8-A12)."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import pytest

from app.ia import benchmark

LLAVE_FALSA_G = "AI" "za" "SyFALSA0000prueba0000sin0000valor00"
LLAVE_FALSA_C = "sk-" "ant-" "api03-FALSA0000prueba0000valor00"


@pytest.fixture(autouse=True)
def sin_red(monkeypatch: pytest.MonkeyPatch) -> None:
    def red_prohibida(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("Las pruebas de benchmark no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)
    # compare() llama a cargar_entorno_local(), que copia el .env real a os.environ y no lo
    # restaura: con LLM_PROVEEDOR en el .env, las pruebas que corren después ven otro proveedor
    # (7 fallos en test_errores_con_codigo.py medidos en S034). Aquí nunca se lee el .env.
    monkeypatch.setattr(benchmark, "cargar_entorno_local", lambda: None)


def test_ayuda_muestra_instrucciones_y_termina_con_cero(capsys: pytest.CaptureFixture[str]) -> None:
    parser = benchmark.construir_parser()
    with pytest.raises(SystemExit) as excinfo:
        parser.parse_args(["--ayuda"])
    assert excinfo.value.code == 0
    salida = capsys.readouterr().out
    assert "--models" in salida
    assert "--provider" in salida
    assert "LLM_API_KEY" in salida or "ANTHROPIC_API_KEY" in salida


def test_ocultar_llaves_limpia_variables_y_patrones(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_FALSA_C)
    texto = f"Fallo con {LLAVE_FALSA_C} y {LLAVE_FALSA_G}"
    limpio = benchmark.ocultar_llaves(texto)
    assert LLAVE_FALSA_C not in limpio
    assert LLAVE_FALSA_G not in limpio
    assert limpio.count("[llave]") == 2


def test_compare_con_proveedor_simulado_produce_tabla_rnf17_reproducible(
    tmp_path: Path,
) -> None:
    parser = benchmark.construir_parser()
    out_json = tmp_path / "reporte.json"
    args = parser.parse_args(
        [
            "--provider",
            "simulado",
            "--models",
            "gemini-3.5-flash-lite",
            "claude-haiku-5-5",
            "--limit",
            "2",
            "--interval",
            "0",
            "--output",
            str(out_json),
        ]
    )
    report1 = asyncio.run(benchmark.compare(args))
    report2 = asyncio.run(benchmark.compare(args))

    # 2 modelos x 2 hallazgos x 2 tareas (explicación + corrección) = 8 filas
    assert len(report1["resultados"]) == 8
    assert len(report2["resultados"]) == 8

    # Verificar que los resultados estructurales (sin contar tiempo_ms) son idénticos entre dos corridas
    for r1, r2 in zip(report1["resultados"], report2["resultados"], strict=True):
        assert r1["modelo"] == r2["modelo"]
        assert r1["tarea"] == r2["tarea"]
        assert r1["hallazgo_id"] == r2["hallazgo_id"]
        assert r1["formato_valido"] == r2["formato_valido"]
        assert r1["criterio_efectivo"] == r2["criterio_efectivo"]
        assert r1["estado"] == r2["estado"]

    tabla = benchmark.imprimir_tabla_metricas(report1)
    assert "Tabla de Métricas de Evaluación de IA (RNF-17)" in tabla
    assert "simulado-para-gemini-3.5-flash-lite" in tabla
    assert "simulado-para-claude-haiku-5-5" in tabla
    assert out_json.is_file()
