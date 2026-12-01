"""Generación y filtrado de pruebas unitarias con IA (SP7-A06, RF-22).

A06.1: Genera archivo pytest, valida sintaxis estrictamente con ast.parse sin ejecutar en la API.
A06.2: Ejecuta pruebas sobre el código original en el entorno aislado; descarta las que fallen ahí.
A06.3: Si el proyecto ya cuenta con pruebas para la función, se usan esas y NO se invoca al LLM.
A06.4: Determinista, seguro, sin red, con pruebas para todas las condiciones de borde.
"""

import ast
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .contracts import (
    ResponseValidationError,
    TestGenerationRequest,
    TestGenerationResponse,
    filtrar_archivo_pruebas_por_funciones,
)
from .enmascarar import enmascarar_texto
from .provider import LlmProvider
from ..aislado import ejecutar_pruebas


@dataclass(frozen=True)
class TestGenerationOutcome:
    """Resultado de la generación y validación previa de pruebas."""

    __test__ = False
    test_code: str | None
    cases: tuple[dict[str, str], ...]
    discarded_cases: tuple[str, ...]
    total_generated: int
    total_remaining: int
    origin: str  # "generado_ia" o "proyecto_existente"
    status: str  # "ok", "entorno_apagado", "todas_descartadas", "error_sintaxis", "tiempo_agotado"
    warnings: tuple[str, ...]
    model: str
    tokens: dict[str, int]


def _normalizar_archivos_dict(
    archivos_proyecto: Mapping[str, str] | list[dict[str, Any]],
) -> dict[str, str]:
    """Convierte lista de dicts o mapping a dict {ruta: contenido}."""
    if isinstance(archivos_proyecto, Mapping):
        return {str(k): str(v) for k, v in archivos_proyecto.items()}
    resultado: dict[str, str] = {}
    for item in archivos_proyecto:
        if isinstance(item, dict) and "ruta" in item and "contenido" in item:
            resultado[str(item["ruta"])] = str(item["contenido"])
        elif isinstance(item, dict) and "path" in item and "content" in item:
            resultado[str(item["path"])] = str(item["content"])
    return resultado


def buscar_pruebas_existentes(
    archivos_proyecto: Mapping[str, str] | list[dict[str, Any]],
    archivo_origen: str,
    nombre_funcion: str,
) -> dict[str, Any] | None:
    """Busca si el proyecto ya cuenta con pruebas unitarias para la función dada (A06.3).

    Si existen pruebas en el repositorio que llamen a la función, se reutilizan
    y se evita llamar al LLM.
    """
    archivos = _normalizar_archivos_dict(archivos_proyecto)
    modulo_origen = Path(archivo_origen).stem

    for ruta, contenido in archivos.items():
        es_archivo_test = (
            ruta.startswith("test_")
            or ruta.endswith("_test.py")
            or "tests/" in ruta
            or "test/" in ruta
        ) and ruta.endswith(".py")

        if not es_archivo_test or ruta == archivo_origen:
            continue

        try:
            arbol = ast.parse(contenido)
        except SyntaxError:
            continue

        # Verificar si importa o usa la función
        referencia_funcion = False

        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.ImportFrom):
                if nodo.module and (nodo.module == modulo_origen or nodo.module.endswith(f".{modulo_origen}")):
                    for alias in nodo.names:
                        if alias.name == nombre_funcion or alias.name == "*":
                            referencia_funcion = True
            elif isinstance(nodo, ast.Call):
                if isinstance(nodo.func, ast.Name) and nodo.func.id == nombre_funcion:
                    referencia_funcion = True
                elif isinstance(nodo.func, ast.Attribute) and nodo.func.attr == nombre_funcion:
                    referencia_funcion = True

        if referencia_funcion:
            # Extraer funciones test_* que llaman a la función
            casos: list[dict[str, str]] = []
            for nodo in ast.walk(arbol):
                if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)) and nodo.name.startswith("test_"):
                    # Verificar si este test específico invoca o menciona la función
                    llama_en_test = False
                    for subnodo in ast.walk(nodo):
                        if isinstance(subnodo, ast.Call):
                            if isinstance(subnodo.func, ast.Name) and subnodo.func.id == nombre_funcion:
                                llama_en_test = True
                            elif isinstance(subnodo.func, ast.Attribute) and subnodo.func.attr == nombre_funcion:
                                llama_en_test = True
                    if llama_en_test:
                        casos.append({
                            "nombre": nodo.name,
                            "descripcion": f"Prueba preexistente en {ruta}",
                        })

            if casos:
                return {
                    "archivo_pruebas": contenido,
                    "casos": casos,
                    "archivo_ruta": ruta,
                    "origen": "proyecto_existente",
                    "advertencias": [f"Se utilizaron pruebas existentes encontradas en {ruta}"],
                }

    return None


class GeneradorPruebasService:
    """Servicio de generación y verificación de pruebas sobre el código original (SP7-A06)."""

    def __init__(
        self,
        provider: LlmProvider,
        runner: Callable[..., dict[str, Any]] = ejecutar_pruebas,
        max_output_tokens: int = 2048,
        tiempo_max: int = 10,
    ) -> None:
        self.provider = provider
        self.runner = runner
        self.max_output_tokens = max_output_tokens
        self.tiempo_max = tiempo_max

    async def generar_pruebas(
        self,
        request: TestGenerationRequest,
        archivos_proyecto: Mapping[str, str] | list[dict[str, Any]],
    ) -> TestGenerationOutcome:
        """Genera pruebas o recupera existentes, validando sintaxis y ejecutando sobre original."""
        archivos_dict = _normalizar_archivos_dict(archivos_proyecto)
        tokens_cero = {
            "promptTokenCount": 0,
            "candidatesTokenCount": 0,
            "totalTokenCount": 0,
        }

        # 1. A06.3: Buscar pruebas existentes en el proyecto
        existentes = buscar_pruebas_existentes(
            archivos_dict, request.file_path, request.function_name
        )
        if existentes is not None:
            codigo_pruebas = existentes["archivo_pruebas"]
            casos_existentes = existentes["casos"]
            nombres_casos = [c["nombre"] for c in casos_existentes]

            # Validar con runner sobre original
            outcome = self._evaluar_sobre_original(
                archivos_dict=archivos_dict,
                codigo_pruebas=codigo_pruebas,
                casos_raw=casos_existentes,
                test_functions=nombres_casos,
                origin="proyecto_existente",
                advertencias=existentes["advertencias"],
                model="local:proyecto",
                tokens=tokens_cero,
            )
            return outcome

        # 2. Enmascarar secretos antes de consultar al LLM (RNF-16, RNF-07)
        funcion_enmascarada = enmascarar_texto(request.function_code)
        req_enmascarado = TestGenerationRequest(
            finding_id=request.finding_id,
            file_path=request.file_path,
            function_name=request.function_name,
            function_code=funcion_enmascarada,
            line=request.line,
            rule=request.rule,
            severity=request.severity,
        )

        # 3. Consultar proveedor
        try:
            raw = await self.provider.generate_tests(
                req_enmascarado, max_output_tokens=self.max_output_tokens
            )
        except Exception as exc:
            if type(exc).__name__ == "TopeDeLlamadas":
                raise
            return TestGenerationOutcome(
                test_code=None,
                cases=(),
                discarded_cases=(),
                total_generated=0,
                total_remaining=0,
                origin="generado_ia",
                status="error_proveedor",
                warnings=(f"Error al contactar al modelo de lenguaje: {exc}",),
                model=getattr(self.provider, "model", "desconocido"),
                tokens=tokens_cero,
            )

        tokens_reales = getattr(self.provider, "last_usage", None) or tokens_cero

        # 4. A06.1: Validar esquema y sintaxis con ast.parse sin ejecutar en la API
        try:
            respuesta_validada = TestGenerationResponse.from_mapping(raw)
        except ResponseValidationError as error:
            return TestGenerationOutcome(
                test_code=None,
                cases=(),
                discarded_cases=(),
                total_generated=0,
                total_remaining=0,
                origin="generado_ia",
                status="error_sintaxis",
                warnings=(str(error),),
                model=getattr(self.provider, "model", "desconocido"),
                tokens=tokens_reales,
            )

        # 5. A06.2: Ejecutar sobre el código original en el runner aislado
        return self._evaluar_sobre_original(
            archivos_dict=archivos_dict,
            codigo_pruebas=respuesta_validada.test_code,
            casos_raw=list(respuesta_validada.cases),
            test_functions=list(respuesta_validada.test_functions),
            origin="generado_ia",
            advertencias=list(respuesta_validada.warnings),
            model=getattr(self.provider, "model", "desconocido"),
            tokens=tokens_reales,
        )

    def _evaluar_sobre_original(
        self,
        archivos_dict: dict[str, str],
        codigo_pruebas: str,
        casos_raw: list[dict[str, str]],
        test_functions: list[str],
        origin: str,
        advertencias: list[str],
        model: str,
        tokens: dict[str, int],
    ) -> TestGenerationOutcome:
        total_generadas = len(test_functions)
        if total_generadas == 0:
            return TestGenerationOutcome(
                test_code=None,
                cases=(),
                discarded_cases=(),
                total_generated=0,
                total_remaining=0,
                origin=origin,
                status="error_sintaxis",
                warnings=tuple(advertencias + ["No se encontraron funciones de prueba."]),
                model=model,
                tokens=tokens,
            )

        # Ejecutar runner aislado
        # Si runner es app.aislado.ejecutar_pruebas, requiere rutas en disco.
        # Creamos archivos temporales si se le pasan mappings en memoria.
        import tempfile

        # Verificar si runner espera rutas o acepta dict
        # Adaptador robusto para compatibilidad con SP7-A03.1 (Sergio):
        try:
            res_runner = self.runner(
                archivos=archivos_dict,
                archivo_pruebas=codigo_pruebas,
                tiempo_max=self.tiempo_max,
            )
        except (TypeError, AttributeError, OSError):
            # Sergio's ejecutar_pruebas espera rutas de archivos en disco (list[str], str, int)
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                rutas_archivos = []
                for rel_path, cont in archivos_dict.items():
                    fpath = temp_path / rel_path
                    fpath.parent.mkdir(parents=True, exist_ok=True)
                    fpath.write_text(cont, encoding="utf-8")
                    rutas_archivos.append(str(fpath))
                
                f_test = temp_path / "test_generado.py"
                f_test.write_text(codigo_pruebas, encoding="utf-8")
                
                res_runner = self.runner(
                    archivos=rutas_archivos,
                    archivo_pruebas=str(f_test),
                    tiempo_max=self.tiempo_max,
                )

        estado_runner = res_runner.get("estado", "error")

        if estado_runner == "entorno aislado apagado":
            # Si el entorno está apagado, se conservan con advertencia (A06.4)
            adv = list(advertencias)
            adv.append("Entorno aislado apagado: no se ejecutaron pruebas sobre el código original.")
            return TestGenerationOutcome(
                test_code=codigo_pruebas,
                cases=tuple(casos_raw),
                discarded_cases=(),
                total_generated=total_generadas,
                total_remaining=total_generadas,
                origin=origin,
                status="entorno_apagado",
                warnings=tuple(adv),
                model=model,
                tokens=tokens,
            )

        if estado_runner == "tiempo agotado":
            adv = list(advertencias)
            adv.append("Tiempo agotado al ejecutar pruebas en el entorno aislado.")
            return TestGenerationOutcome(
                test_code=None,
                cases=(),
                discarded_cases=tuple(test_functions),
                total_generated=total_generadas,
                total_remaining=0,
                origin=origin,
                status="tiempo_agotado",
                warnings=tuple(adv),
                model=model,
                tokens=tokens,
            )

        # Analizar pruebas que pasaron y que fallaron sobre el original
        pasan_raw = res_runner.get("pasan", [])
        fallan_raw = res_runner.get("fallan", [])
        nombres_fallidos = res_runner.get("nombres_fallidos", [])

        # Si vienen como enteros (SP7-A03.1 Sergio) vs listas
        if isinstance(pasan_raw, int) or isinstance(fallan_raw, int):
            fallan_set = set()
            for nf in nombres_fallidos:
                # n puede venir como 'test_archivo.py::test_nombre' o 'test_nombre'
                fn_clean = nf.split("::")[-1].strip()
                fallan_set.add(fn_clean)
            pasan_set = {fn for fn in test_functions if fn not in fallan_set}
            pasan = pasan_set
            fallan = fallan_set
        else:
            pasan = set(pasan_raw)
            fallan = set(fallan_raw)

        # Si el runner no devolvió nombres específicos pero salió con error total
        if not pasan and not fallan:
            cod = res_runner.get("codigo_salida", res_runner.get("codigo", 0))
            if cod == 0 or estado_runner == "pasan":
                pasan = set(test_functions)
            else:
                fallan = set(test_functions)

        # Identificar supervivientes y descartadas
        descartadas = [fn for fn in test_functions if fn not in pasan]
        supervivientes = [fn for fn in test_functions if fn in pasan]

        if not supervivientes:
            adv = list(advertencias)
            adv.append(
                f"Todas las pruebas generadas ({total_generadas}) fallaron sobre el código original y fueron descartadas."
            )
            return TestGenerationOutcome(
                test_code=None,
                cases=(),
                discarded_cases=tuple(descartadas),
                total_generated=total_generadas,
                total_remaining=0,
                origin=origin,
                status="todas_descartadas",
                warnings=tuple(adv),
                model=model,
                tokens=tokens,
            )

        # Filtrar archivo para conservar solo las pruebas que pasaron
        codigo_filtrado = filtrar_archivo_pruebas_por_funciones(codigo_pruebas, pasan)
        casos_conservados = [c for c in casos_raw if c.get("nombre") in pasan]
        if not casos_conservados and supervivientes:
            casos_conservados = [{"nombre": fn, "descripcion": "Validada sobre original"} for fn in supervivientes]

        adv = list(advertencias)
        if descartadas:
            adv.append(
                f"Se descartaron {len(descartadas)} pruebas que no pasaron sobre el código original: {', '.join(descartadas)}."
            )

        return TestGenerationOutcome(
            test_code=codigo_filtrado,
            cases=tuple(casos_conservados),
            discarded_cases=tuple(descartadas),
            total_generated=total_generadas,
            total_remaining=len(supervivientes),
            origin=origin,
            status="ok",
            warnings=tuple(adv),
            model=model,
            tokens=tokens,
        )
