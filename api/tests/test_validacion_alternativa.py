"""Pruebas de validación de alternativas en entorno aislado (SP7-A12, RF-23).

A12.1: Aplica diff dentro del entorno aislado y corre pruebas sobre corregido.
A12.2: Devuelve 'conserva', 'rompe N' o 'no se pudo validar'. Sin pruebas nunca es conserva.
A12.3: Validación contra el corpus de Mariana (10 funciones): correcta da conserva y saboteada da rompe.
"""

import json
from pathlib import Path
import pytest

from app.ia.validador_alternativa import (
    ValidadorAlternativaService,
    ESTADO_CONSERVA,
    ESTADO_ROMPE,
    ESTADO_NO_VALIDADO,
    MOTIVO_ENTORNO_APAGADO,
    MOTIVO_SIN_PRUEBAS,
    MOTIVO_DIFF_NO_APLICA,
)


def test_entorno_apagado_devuelve_no_se_pudo_validar(monkeypatch):
    """A12.2: Con SANDBOX_ENABLED=false responde 'no se pudo validar'."""
    monkeypatch.setenv("SANDBOX_ENABLED", "false")
    validador = ValidadorAlternativaService()

    resultado = validador.validar_alternativa_sync(
        archivos_proyecto=[{"ruta": "app.py", "contenido": "def f(): pass"}],
        hallazgo={"archivo": "app.py"},
        diff="--- a/app.py\n+++ b/app.py\n@@ -1,1 +1,1 @@\n-def f(): pass\n+def f(): return 1",
        archivo_pruebas_contenido="def test_f(): pass",
    )

    assert resultado["estado"] == ESTADO_NO_VALIDADO
    assert resultado["motivo"] == MOTIVO_ENTORNO_APAGADO
    assert resultado["pasan_original"] == 0
    assert resultado["rotas"] == []


def test_sin_pruebas_nunca_es_conserva(monkeypatch):
    """A12.2: Sin pruebas nunca es 'conserva', siempre 'no se pudo validar'."""
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    validador = ValidadorAlternativaService()

    resultado = validador.validar_alternativa_sync(
        archivos_proyecto=[{"ruta": "app.py", "contenido": "def f(): pass"}],
        hallazgo={"archivo": "app.py"},
        diff="--- a/app.py\n+++ b/app.py\n@@ -1,1 +1,1 @@\n-def f(): pass\n+def f(): return 1",
        archivo_pruebas_contenido=None,
    )

    assert resultado["estado"] == ESTADO_NO_VALIDADO
    assert resultado["motivo"] == MOTIVO_SIN_PRUEBAS


def test_diff_que_no_aplica_se_reporta_como_no_se_pudo_validar(monkeypatch):
    """A12.2: Diff con contexto que no coincide responde 'no se pudo validar'."""
    monkeypatch.setenv("SANDBOX_ENABLED", "true")
    validador = ValidadorAlternativaService()

    resultado = validador.validar_alternativa_sync(
        archivos_proyecto=[{"ruta": "app.py", "contenido": "x = 10\n"}],
        hallazgo={"archivo": "app.py"},
        diff="--- a/app.py\n+++ b/app.py\n@@ -1,1 +1,1 @@\n-linea_inexistente = 99\n+x = 20\n",
        archivo_pruebas_contenido="def test_x(): assert True",
    )

    assert resultado["estado"] == ESTADO_NO_VALIDADO
    assert resultado["motivo"] == MOTIVO_DIFF_NO_APLICA


def test_conserva_comportamiento_cuando_todas_pasan(monkeypatch):
    """A12.2: Todas las pruebas pasan en original y en corregido -> 'conserva'."""
    monkeypatch.setenv("SANDBOX_ENABLED", "true")

    def runner_falso(archivos, archivo_pruebas, tiempo_max):
        return {
            "estado": "pasan",
            "pasan": 3,
            "fallan": 0,
            "nombres_fallidos": [],
            "codigo": 0,
        }

    validador = ValidadorAlternativaService(runner=runner_falso)

    resultado = validador.validar_alternativa_sync(
        archivos_proyecto=[{"ruta": "app.py", "contenido": "def suma(a, b): return a + b\n"}],
        hallazgo={"archivo": "app.py"},
        diff="--- a/app.py\n+++ b/app.py\n@@ -1,1 +1,2 @@\n-def suma(a, b): return a + b\n+def suma(a, b):\n+    return a + b\n",
        archivo_pruebas_contenido="def test_1(): pass\ndef test_2(): pass\ndef test_3(): pass",
    )

    assert resultado["estado"] == ESTADO_CONSERVA
    assert resultado["pasan_original"] == 3
    assert resultado["pasan_corregido"] == 3
    assert resultado["rotas"] == []


def test_rompe_comportamiento_cuando_falla_en_corregido(monkeypatch):
    """A12.2: Pruebas pasan en original pero una falla en corregido -> 'rompe'."""
    monkeypatch.setenv("SANDBOX_ENABLED", "true")

    llamadas = 0

    def runner_falso(archivos, archivo_pruebas, tiempo_max):
        nonlocal llamadas
        llamadas += 1
        if llamadas == 1:
            # Original: todas pasan
            return {"estado": "pasan", "pasan": 3, "fallan": 0, "nombres_fallidos": [], "codigo": 0}
        else:
            # Corregido: 1 falla
            return {
                "estado": "fallan",
                "pasan": 2,
                "fallan": 1,
                "nombres_fallidos": ["test_caso_limite"],
                "codigo": 1,
            }

    validador = ValidadorAlternativaService(runner=runner_falso)

    resultado = validador.validar_alternativa_sync(
        archivos_proyecto=[{"ruta": "app.py", "contenido": "def suma(a, b): return a + b\n"}],
        hallazgo={"archivo": "app.py"},
        diff="--- a/app.py\n+++ b/app.py\n@@ -1,1 +1,1 @@\n-def suma(a, b): return a + b\n+def suma(a, b): return a - b\n",
        archivo_pruebas_contenido="def test_1(): pass\ndef test_2(): pass\ndef test_caso_limite(): pass",
    )

    assert resultado["estado"] == ESTADO_ROMPE
    assert resultado["pasan_original"] == 3
    assert resultado["pasan_corregido"] == 2
    assert "test_caso_limite" in resultado["rotas"]
