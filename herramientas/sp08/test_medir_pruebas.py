"""Pruebas sin red de `medir_pruebas.py` (SP8-A05): conteo AST, tope, limpieza de llaves y tablas.

Ninguna prueba llama a un modelo real ni a la red ni requiere Docker en vivo: se usa un runner
falso determinista y el proveedor simulado o un proveedor guionado.

Correr, desde la raíz del repo: api/.venv/Scripts/python.exe -m pytest herramientas/sp08 -q
"""

from __future__ import annotations

import asyncio
import importlib.util
import sys
from pathlib import Path
from typing import Any

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "api"))

from app.ia.simulated import SimulatedProvider  # noqa: E402

_spec = importlib.util.spec_from_file_location("medir_pruebas", AQUI / "medir_pruebas.py")
assert _spec is not None and _spec.loader is not None
medir_pruebas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(medir_pruebas)

LLAVE_FALSA_G = "AI" "za" "SyFALSA0000prueba0000sin0000valor00"
LLAVE_FALSA_C = "sk-" "ant-" "api03-FALSA0000prueba0000valor00"


@pytest.fixture(autouse=True)
def sin_red(monkeypatch: pytest.MonkeyPatch) -> None:
    def red_prohibida(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("Las pruebas de medir_pruebas.py no pueden acceder a la red")

    monkeypatch.setattr("socket.create_connection", red_prohibida)


def test_contar_funciones_test_extrae_solo_funciones_test() -> None:
    codigo = (
        "def auxiliar():\n    return 1\n\n"
        "def test_uno():\n    assert auxiliar() == 1\n\n"
        "async def test_dos():\n    assert True\n"
    )
    assert medir_pruebas.contar_funciones_test(codigo) == ["test_uno", "test_dos"]


def test_limpiar_elimina_llaves_de_entorno_y_patrones(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", LLAVE_FALSA_C)
    texto = f"Error con {LLAVE_FALSA_C} y también {LLAVE_FALSA_G}"
    limpio = medir_pruebas.limpiar(texto)
    assert LLAVE_FALSA_C not in limpio
    assert LLAVE_FALSA_G not in limpio
    assert limpio.count("[llave]") == 2


def test_preparar_casos_carga_las_diez_funciones_del_corpus() -> None:
    casos = medir_pruebas.preparar_casos()
    assert len(casos) == 10
    carpetas = [c["carpeta"] for c in casos]
    assert carpetas[0] == "f01_sql_fstring"
    assert carpetas[-1] == "f10_ruta_sin_validar"
    # f01..f08 tienen pruebas manuales; f09 y f10 no tienen test_original.py
    con_manual = [c["carpeta"] for c in casos if c["test_manual"] is not None]
    sin_manual = [c["carpeta"] for c in casos if c["test_manual"] is None]
    assert len(con_manual) == 8
    assert sin_manual == ["f09_token_hardcodeado", "f10_ruta_sin_validar"]


def test_proveedor_contado_respeta_tope() -> None:
    prov = medir_pruebas.ProveedorContado(SimulatedProvider(), tope=1)
    casos = medir_pruebas.preparar_casos()[:2]

    def runner_falso(
        archivos: dict[str, str], archivo_pruebas: str, tiempo_max: int = 10
    ) -> dict[str, Any]:
        nombres = medir_pruebas.contar_funciones_test(archivo_pruebas)
        return {
            "estado": "pasan",
            "total": len(nombres),
            "pasan": len(nombres),
            "fallan": 0,
            "nombres_fallidos": [],
        }

    with pytest.raises(medir_pruebas.TopeDeLlamadas):
        asyncio.run(medir_pruebas.evaluar_casos(prov, casos, runner=runner_falso))
    assert prov.llamadas == 1


def test_evaluar_casos_y_construir_md_con_runner_aislado_falso(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SANDBOX_ENABLED", "true")

    class ProveedorPruebasFalso:
        name = "falso"
        model = "falso-v1"
        last_model_version = "falso-v1"
        last_usage = {
            "promptTokenCount": 100,
            "candidatesTokenCount": 50,
            "totalTokenCount": 150,
        }

        async def generate_tests(self, request: Any, max_output_tokens: int) -> dict[str, Any]:
            return {
                "archivo_pruebas": (
                    "from original import *\n\n"
                    "def test_pasa_original():\n    assert True\n\n"
                    "def test_falla_en_original():\n    assert False\n"
                ),
                "casos": [
                    {"nombre": "test_pasa_original", "descripcion": "Pasa en original"},
                    {"nombre": "test_falla_en_original", "descripcion": "Falla en original"},
                ],
                "advertencias": [],
            }

    def runner_falso(
        archivos: dict[str, str], archivo_pruebas: str, tiempo_max: int = 10
    ) -> dict[str, Any]:
        codigo_pruebas = archivo_pruebas
        codigo_original = archivos["original.py"]
        nombres = medir_pruebas.contar_funciones_test(codigo_pruebas)
        nombres_fallidos = []
        pasan = 0
        fallan = 0
        # Si original.py tiene el cambio de saboteada.diff (p. ej. DESC en f01),
        # hacemos que test_pasa_original falle para simular detección de sabotaje.
        es_saboteada = "DESC" in codigo_original
        for n in nombres:
            if n == "test_falla_en_original":
                nombres_fallidos.append(n)
                fallan += 1
            elif es_saboteada:
                nombres_fallidos.append(n)
                fallan += 1
            else:
                pasan += 1
        return {
            "estado": "fallan" if fallan > 0 else "pasan",
            "total": len(nombres),
            "pasan": pasan,
            "fallan": fallan,
            "nombres_fallidos": nombres_fallidos,
        }

    prov = medir_pruebas.ProveedorContado(ProveedorPruebasFalso(), tope=5)
    casos = medir_pruebas.preparar_casos()[:1]
    resultados = asyncio.run(medir_pruebas.evaluar_casos(prov, casos, runner=runner_falso))

    assert len(resultados) == 1
    r0 = resultados[0]
    assert r0["ia"]["generadas"] == 2
    assert r0["ia"]["pasan_original"] == 1
    assert r0["ia"]["descartadas"] == 1
    assert r0["ia"]["nombres_descartadas"] == ["test_falla_en_original"]
    assert r0["ia"]["val_correcta"]["estado"] == "conserva"
    assert r0["ia"]["val_saboteada"]["estado"] == "rompe"
    assert r0["ia"]["detecta_sabotaje"] is True

    reporte = {
        "actividad": "SP8-A05",
        "ensayo": True,
        "inicio": "2026-11-11 09:00:00 -0600",
        "fin": "2026-11-11 09:01:00 -0600",
        "proveedor": "falso",
        "modelo": "falso-v1",
        "version": "falso-v1",
        "llamadas": prov.llamadas,
        "entorno": {
            "os": "Windows 11",
            "arquitectura": "AMD64",
            "python": "3.12.8",
            "docker": "28.4.0",
            "imagen_sandbox": "sentinels-pytest",
        },
        "comando": "python herramientas/sp08/medir_pruebas.py --ensayo",
        "resultados": resultados,
    }
    md = medir_pruebas.construir_md(reporte)
    assert medir_pruebas.MARCA_ENSAYO in md
    assert "f01_sql_fstring" in md
    assert "test_falla_en_original" in md
    assert "100 / 50 / 150" in md
