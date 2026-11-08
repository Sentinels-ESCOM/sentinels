"""Pruebas unitarias para la generación de pruebas con IA (SP7-A06, RF-22).

A06.1: Genera archivo pytest, valida sintaxis estrictamente con ast.parse sin ejecutar en la API.
A06.2: Ejecuta pruebas sobre el código original en el entorno aislado; descarta las que fallen ahí.
A06.3: Si el proyecto ya cuenta con pruebas para la función, se usan esas y NO se invoca al LLM.
A06.4: pytest sin llave ni red con proveedor simulado: pruebas válidas, pruebas que no se leen,
       todas descartadas, entorno apagado.
"""

import ast
import asyncio
import pytest

from app.ia.contracts import (
    ResponseValidationError,
    TestGenerationRequest,
    TestGenerationResponse,
    extraer_nombre_funcion_afectada,
    filtrar_archivo_pruebas_por_funciones,
)
from app.ia.generador_pruebas import (
    GeneradorPruebasService,
    buscar_pruebas_existentes,
)
from app.ia.simulated import SimulatedProvider


# ==============================================================================
# A06.1: Validación de sintaxis con ast.parse y esquema
# ==============================================================================


def test_test_generation_response_valida_sintaxis_correcta():
    """Valida un payload con sintaxis Python válida y funciones test_*."""
    payload = {
        "archivo_pruebas": (
            "import pytest\n"
            "from math_utils import suma\n\n"
            "def test_suma_positivos():\n"
            "    assert suma(2, 3) == 5\n\n"
            "def test_suma_ceros():\n"
            "    assert suma(0, 0) == 0\n"
        ),
        "casos": [
            {"nombre": "test_suma_positivos", "descripcion": "Suma de dos números positivos"},
            {"nombre": "test_suma_ceros", "descripcion": "Suma de ceros"},
        ],
        "advertencias": [],
    }

    resp = TestGenerationResponse.from_mapping(payload)
    assert len(resp.test_functions) == 2
    assert "test_suma_positivos" in resp.test_functions
    assert "test_suma_ceros" in resp.test_functions
    assert len(resp.cases) == 2


def test_test_generation_response_rechaza_sintaxis_invalida():
    """Rechaza código Python con errores de sintaxis mediante ast.parse."""
    payload = {
        "archivo_pruebas": "def test_roto(:\n    assert True",
        "casos": [],
    }
    with pytest.raises(ResponseValidationError) as exc:
        TestGenerationResponse.from_mapping(payload)
    assert "no tiene sintaxis Python válida" in str(exc.value)


def test_test_generation_response_rechaza_sin_funciones_test():
    """Rechaza archivo de pruebas que no declare ninguna función test_*."""
    payload = {
        "archivo_pruebas": "x = 42\ndef funcion_normal():\n    pass\n",
        "casos": [],
    }
    with pytest.raises(ResponseValidationError) as exc:
        TestGenerationResponse.from_mapping(payload)
    assert "no define ninguna función de prueba" in str(exc.value)


def test_extraer_nombre_funcion_afectada():
    """Extrae el nombre de la función que contiene la línea del hallazgo."""
    codigo = (
        "def calcular_promedio(valores):\n"
        "    total = sum(valores)\n"
        "    return total / len(valores)\n\n"
        "def otra_funcion():\n"
        "    return 1\n"
    )
    assert extraer_nombre_funcion_afectada(codigo, 2) == "calcular_promedio"
    assert extraer_nombre_funcion_afectada(codigo, 3) == "calcular_promedio"
    assert extraer_nombre_funcion_afectada(codigo, 6) == "otra_funcion"
    assert extraer_nombre_funcion_afectada(codigo, 4) is None  # línea en blanco


def test_filtrar_archivo_pruebas_por_funciones():
    """Filtra y elimina funciones de prueba descartadas del código."""
    codigo = (
        "import pytest\n\n"
        "def test_uno():\n"
        "    assert 1 == 1\n\n"
        "def test_dos():\n"
        "    assert 2 == 2\n\n"
        "def test_tres():\n"
        "    assert 3 == 3\n"
    )
    conservar = {"test_uno", "test_tres"}
    filtrado = filtrar_archivo_pruebas_por_funciones(codigo, conservar)

    assert "def test_uno():" in filtrado
    assert "def test_tres():" in filtrado
    assert "def test_dos():" not in filtrado

    # Debe seguir siendo sintácticamente válido
    ast.parse(filtrado)


# ==============================================================================
# A06.3: Si el proyecto ya tiene pruebas, se usan esas y NO se llama al LLM
# ==============================================================================


def test_reutiliza_pruebas_existentes_sin_llamar_al_llm():
    """A06.3: Si el proyecto tiene tests para la función, NO se invoca al proveedor."""
    provider = SimulatedProvider()
    archivos_proyecto = {
        "operaciones.py": "def multiplicar(a, b):\n    return a * b\n",
        "tests/test_operaciones.py": (
            "from operaciones import multiplicar\n\n"
            "def test_multiplicar_basico():\n"
            "    assert multiplicar(2, 3) == 6\n\n"
            "def test_multiplicar_por_cero():\n"
            "    assert multiplicar(5, 0) == 0\n"
        ),
    }

    def runner_ok(archivos, archivo_pruebas, tiempo_max=10):
        return {
            "estado": "ok",
            "pasan": ["test_multiplicar_basico", "test_multiplicar_por_cero"],
            "fallan": [],
            "codigo_salida": 0,
        }

    service = GeneradorPruebasService(provider=provider, runner=runner_ok)

    req = TestGenerationRequest(
        finding_id="h-01",
        file_path="operaciones.py",
        function_name="multiplicar",
        function_code="def multiplicar(a, b):\n    return a * b\n",
    )

    outcome = asyncio.run(service.generar_pruebas(req, archivos_proyecto))

    assert outcome.origin == "proyecto_existente"
    assert outcome.status == "ok"
    assert outcome.total_remaining == 2
    # CRÍTICO A06.3: El proveedor NO debe haber recibido ninguna llamada
    assert len(provider.recibidos_pruebas) == 0


def test_buscar_pruebas_existentes_no_encuentra_si_no_hay():
    """Retorna None si no hay archivos de prueba para la función."""
    archivos = {
        "modulo.py": "def f(): pass",
        "otro.py": "def g(): pass",
    }
    assert buscar_pruebas_existentes(archivos, "modulo.py", "f") is None


# ==============================================================================
# A06.2: Ejecución sobre código original y descarte de las que fallan
# ==============================================================================


def test_pruebas_validas_con_proveedor_simulado():
    """A06.4: Pruebas válidas generadas con SimulatedProvider sin red."""
    provider = SimulatedProvider()
    archivos_proyecto = {
        "matematica.py": "def calcular(x):\n    return x * 2\n",
    }

    def runner_exito(archivos, archivo_pruebas, tiempo_max=10):
        return {
            "estado": "ok",
            "pasan": ["test_calcular_caso_tipico", "test_calcular_caso_limite"],
            "fallan": [],
            "codigo_salida": 0,
        }

    service = GeneradorPruebasService(provider=provider, runner=runner_exito)

    req = TestGenerationRequest(
        finding_id="h-02",
        file_path="matematica.py",
        function_name="calcular",
        function_code="def calcular(x):\n    return x * 2\n",
    )

    outcome = asyncio.run(service.generar_pruebas(req, archivos_proyecto))

    assert outcome.status == "ok"
    assert outcome.origin == "generado_ia"
    assert outcome.total_remaining == 2
    assert len(outcome.discarded_cases) == 0
    assert len(provider.recibidos_pruebas) == 1
    # Verifica que la función generada tiene código válido
    assert outcome.test_code is not None
    ast.parse(outcome.test_code)


def test_descarte_de_pruebas_que_fallan_en_original():
    """A06.2: Las pruebas que fallan sobre el código original se descartan."""
    provider = SimulatedProvider()
    archivos_proyecto = {
        "matematica.py": "def calcular(x):\n    return x * 2\n",
    }

    def runner_parcial(archivos, archivo_pruebas, tiempo_max=10):
        return {
            "estado": "error",
            "pasan": ["test_calcular_caso_tipico"],
            "fallan": ["test_calcular_caso_limite"],
            "codigo_salida": 1,
        }

    service = GeneradorPruebasService(provider=provider, runner=runner_parcial)

    req = TestGenerationRequest(
        finding_id="h-03",
        file_path="matematica.py",
        function_name="calcular",
        function_code="def calcular(x):\n    return x * 2\n",
    )

    outcome = asyncio.run(service.generar_pruebas(req, archivos_proyecto))

    assert outcome.status == "ok"
    assert outcome.total_generated == 2
    assert outcome.total_remaining == 1
    assert "test_calcular_caso_limite" in outcome.discarded_cases
    assert "test_calcular_caso_tipico" not in outcome.discarded_cases
    # El archivo de pruebas resultante solo debe contener la prueba superviviente
    assert outcome.test_code is not None
    assert "test_calcular_caso_tipico" in outcome.test_code
    assert "test_calcular_caso_limite" not in outcome.test_code
    ast.parse(outcome.test_code)


def test_todas_las_pruebas_descartadas_si_todas_fallan():
    """A06.4: Si todas las pruebas fallan sobre el original, se reporta 'todas_descartadas'."""
    provider = SimulatedProvider()
    archivos_proyecto = {
        "matematica.py": "def calcular(x):\n    return x * 2\n",
    }

    def runner_falla_total(archivos, archivo_pruebas, tiempo_max=10):
        return {
            "estado": "error",
            "pasan": [],
            "fallan": ["test_calcular_caso_tipico", "test_calcular_caso_limite"],
            "codigo_salida": 1,
        }

    service = GeneradorPruebasService(provider=provider, runner=runner_falla_total)

    req = TestGenerationRequest(
        finding_id="h-04",
        file_path="matematica.py",
        function_name="calcular",
        function_code="def calcular(x):\n    return x * 2\n",
    )

    outcome = asyncio.run(service.generar_pruebas(req, archivos_proyecto))

    assert outcome.status == "todas_descartadas"
    assert outcome.total_remaining == 0
    assert outcome.test_code is None
    assert len(outcome.discarded_cases) == 2


# ==============================================================================
# A06.4: Entorno apagado y manejo de errores
# ==============================================================================


def test_entorno_apagado_conserva_pruebas_con_advertencia(monkeypatch):
    """A06.4: Si el entorno aislado está apagado, se reporta y no se llama a Docker."""
    provider = SimulatedProvider()
    archivos_proyecto = {
        "matematica.py": "def calcular(x):\n    return x * 2\n",
    }

    def runner_apagado(archivos, archivo_pruebas, tiempo_max=10):
        return {"estado": "entorno aislado apagado"}

    service = GeneradorPruebasService(provider=provider, runner=runner_apagado)

    req = TestGenerationRequest(
        finding_id="h-05",
        file_path="matematica.py",
        function_name="calcular",
        function_code="def calcular(x):\n    return x * 2\n",
    )

    outcome = asyncio.run(service.generar_pruebas(req, archivos_proyecto))

    assert outcome.status == "entorno_apagado"
    assert outcome.total_remaining == 2
    assert any("Entorno aislado apagado" in adv for adv in outcome.warnings)
    assert outcome.test_code is not None


def test_pruebas_que_no_se_leen_error_de_sintaxis():
    """A06.4: Si el LLM devuelve código que no se lee (error de sintaxis ast.parse)."""
    class ProveedorRoto:
        name = "roto"
        model = "roto-v1"

        async def generate_tests(self, request, max_output_tokens):
            return {
                "archivo_pruebas": "def test_mal_formado(:\n    assert 1 == 1\n",
                "casos": [],
            }

    service = GeneradorPruebasService(provider=ProveedorRoto())
    archivos_proyecto = {"mod.py": "def f(): pass"}

    req = TestGenerationRequest(
        finding_id="h-06",
        file_path="mod.py",
        function_name="f",
        function_code="def f(): pass",
    )

    outcome = asyncio.run(service.generar_pruebas(req, archivos_proyecto))

    assert outcome.status == "error_sintaxis"
    assert outcome.total_remaining == 0
    assert outcome.test_code is None
    assert any("sintaxis Python válida" in adv for adv in outcome.warnings)
