"""Proveedor determinista para pruebas sin red, llave ni consumo."""

import asyncio
import re
import unicodedata
from collections.abc import Mapping
from typing import Any

from .contracts import (
    AgentStepRequest,
    CorrectionRequest,
    ExplanationRequest,
    RuleCheckRequest,
    TestGenerationRequest,
)


# SP6-A06: comportamientos del agente simulado para las pruebas (el de uso normal es «bueno»).
MODOS_AGENTE = ("bueno", "cita_inventada", "largo", "pide_ejecutar", "nunca_termina")
ID_INVENTADO = "99999999-9999-4999-8999-999999999999"
_ORDEN_SEVERIDAD = {"alta": 0, "media": 1, "baja": 2}

# SP6-A25: «palabras» marca las líneas que contienen alguna palabra de 6 letras o más de la regla;
# «invalidas» agrega una línea 9999 y un archivo que no se envió; «esquema_roto» no cumple el esquema.
MODOS_REGLA = ("palabras", "invalidas", "esquema_roto")
ARCHIVO_INVENTADO = "no_existe.py"


def _sin_acentos(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn"
    )


# SP7-A11: cuántas alternativas da el simulado; «repetidas» manda la primera dos veces (la segunda
# con CRLF y espacios al final, el mismo diff normalizado) y una segunda distinta.
MODOS_ALTERNATIVAS = ("una", "dos", "tres", "repetidas")


def _diff_simulado(request: CorrectionRequest, extra: int = 0) -> str:
    """Diff determinista sobre la línea del hallazgo (SP5-A06; también lo usa SP7-A11).

    `extra` (solo SP7-A11) agrega comentarios junto a esa línea para tener alternativas distintas:
    1 = uno después (2 líneas cambiadas), 2 = uno antes y otro después (3 líneas cambiadas).
    """
    import difflib

    # Si el hallazgo pide explícitamente un diff inválido para probar A06.3
    if "DIFF_INVALIDO" in (request.rule, request.finding_id) or "invalido" in request.finding_id.lower():
        diff_invalido = (
            f"--- a/{request.file_path}\n"
            f"+++ b/{request.file_path}\n"
            "@@ -999,3 +999,3 @@\n"
            "-linea_inexistente_que_no_aplica\n"
            "+linea_inventada\n"
        )
        return diff_invalido

    original_lines = request.file_content.splitlines(keepends=True)
    modified_lines = list(original_lines)
    idx = max(0, min(request.line - 1, len(modified_lines) - 1)) if modified_lines else 0
    if modified_lines:
        target = modified_lines[idx]
        if "eval(" in target:
            modified_lines[idx] = target.replace("eval(", "ast.literal_eval(")
        elif 'f"' in target and "execute(" in target:
            modified_lines[idx] = target.replace('f"', '"')
        elif "def " in target:
            modified_lines[idx] = re.sub(
                r"def ([A-Z][a-zA-Z0-9_]*)",
                lambda m: "def " + m.group(1).lower(),
                target,
            )
        else:
            modified_lines[idx] = target.rstrip("\r\n") + "  # correccion simulada\n"
        if extra:
            sangria = target[: len(target) - len(target.lstrip())]
            nota = f"{sangria}# alternativa simulada {extra + 1}\n"
            if not modified_lines[idx].endswith("\n"):
                modified_lines[idx] += "\n"
            modified_lines.insert(idx + 1, nota)
            if extra >= 2:
                modified_lines.insert(idx, nota)

    diff_iter = difflib.unified_diff(
        original_lines,
        modified_lines,
        fromfile=f"a/{request.file_path}",
        tofile=f"b/{request.file_path}",
    )
    diff_str = "".join(diff_iter)
    if not diff_str:
        diff_str = (
            f"--- a/{request.file_path}\n"
            f"+++ b/{request.file_path}\n"
            f"@@ -{request.line},1 +{request.line},1 @@\n"
            f"-{original_lines[idx] if original_lines else ''}"
            f"+{modified_lines[idx] if modified_lines else ''}"
        )
    return diff_str


class SimulatedProvider:
    name = "simulado"
    model = "determinista-v1"

    def __init__(
        self,
        response: Mapping[str, Any] | None = None,
        delay_seconds: float | None = 0.0,
        context_response: Mapping[str, Any] | None = None,
        correction_response: Mapping[str, Any] | None = None,
        alternatives_response: Mapping[str, Any] | None = None,
        agent_mode: str = "bueno",
        rule_mode: str = "palabras",
        test_response: Mapping[str, Any] | None = None,
        alternatives_mode: str = "una",
    ) -> None:
        if agent_mode not in MODOS_AGENTE:
            raise ValueError(f"Modo de agente simulado desconocido: {agent_mode}")
        if rule_mode not in MODOS_REGLA:
            raise ValueError(f"Modo de regla simulado desconocido: {rule_mode}")
        if alternatives_mode not in MODOS_ALTERNATIVAS:
            raise ValueError(f"Modo de alternativas simulado desconocido: {alternatives_mode}")
        self.rule_mode = rule_mode
        self.alternatives_mode = alternatives_mode
        self.recibidos_regla: list[RuleCheckRequest] = []
        self.response = dict(response) if response is not None else None
        self.context_response = dict(context_response) if context_response is not None else None
        self.correction_response = dict(correction_response) if correction_response is not None else None
        self.test_response = dict(test_response) if test_response is not None else None
        self.alternatives_response = (
            dict(alternatives_response) if alternatives_response is not None else None
        )
        self.delay_seconds = delay_seconds
        self.calls = 0
        # Lo que llegó al proveedor, tal cual (para probar que los secretos no salen, SP5-A07.1).
        self.recibidos: list[ExplanationRequest] = []
        self.recibidos_correccion: list[CorrectionRequest] = []
        self.recibidos_alternativas: list[CorrectionRequest] = []
        self.recibidos_contexto: list[str] = []
        self.agent_mode = agent_mode
        self.recibidos_agente: list[AgentStepRequest] = []
        self.recibidos_pruebas: list[TestGenerationRequest] = []

    async def generate_explanation(
        self, request: ExplanationRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        self.calls += 1
        self.recibidos.append(request)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        if self.response is not None:
            return dict(self.response)
        ids_contexto = [item.identifier for item in request.context_items]
        nota_contexto = (
            f" considerando el contexto del proyecto ({', '.join(ids_contexto)})"
            if ids_contexto
            else ""
        )
        return {
            "hallazgo_id": request.finding_id,
            "archivo": request.file_path,
            "linea": request.line,
            "regla": request.rule,
            "explicacion": (
                f"Explicación simulada del hallazgo en {request.file_path} (línea {request.line}) "
                f"por la regla {request.rule}{nota_contexto}, para comprobar el contrato sin "
                "consultar un modelo externo."
            ),
            "contexto_usado": ids_contexto,
            "advertencias": ["Resultado de proveedor simulado."],
        }

    async def generate_context_elements(
        self, context_text: str, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP3-A07. Sin `context_response`, cada oración del texto es una regla de negocio.

        No interpreta nada: solo permite probar la ruta y las validaciones sin red ni llave.
        Cada frase_origen es una oración literal del texto, así que pasa la comprobación.
        """
        self.calls += 1
        self.recibidos_contexto.append(context_text)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        if self.context_response is not None:
            return dict(self.context_response)
        oraciones = [
            o.strip()
            for linea in context_text.splitlines()
            for o in re.split(r"(?<=[.!?])\s+", linea)
            if o.strip()
        ]
        return {
            "elementos": [
                {"id": f"E{n}", "tipo": "regla_negocio", "texto": oracion, "frase_origen": oracion}
                for n, oracion in enumerate(oraciones, start=1)
            ],
            "advertencias": ["Resultado de proveedor simulado."],
        }

    async def generate_correction(
        self, request: CorrectionRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP5-A06: propone corrección mínima como diff unificado de la función afectada."""
        self.calls += 1
        self.recibidos_correccion.append(request)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        if self.correction_response is not None:
            return dict(self.correction_response)

        return {"diff": _diff_simulado(request)}

    async def generate_alternatives(
        self, request: CorrectionRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP7-A11: 1, 2 o 3 alternativas distintas, o repetidas, según `alternatives_mode`.

        Devuelve solo lo que propone el modelo (diff y explicación en tres partes); revisiones,
        validación, «recomendada» y líneas cambiadas las calcula el servicio, no el proveedor.
        """
        self.calls += 1
        self.recibidos_alternativas.append(request)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        if self.alternatives_response is not None:
            return dict(self.alternatives_response)

        def alternativa(extra: int) -> dict[str, Any]:
            return {
                "diff": _diff_simulado(request, extra),
                "explicacion": {
                    "que_cambia": (
                        f"Cambia la línea {request.line} de {request.file_path} "
                        f"(alternativa simulada {extra + 1})."
                    ),
                    "por_que_resuelve": (
                        f"Quita lo que hace saltar la regla {request.rule} en esa línea."
                    ),
                    "que_conserva": "El resto de la función queda igual.",
                },
            }

        modo = self.alternatives_mode
        if modo == "una":
            return {
                "alternativas": [alternativa(0)],
                "razon_una_sola": "El proveedor simulado propone una sola alternativa.",
            }
        if modo == "repetidas":
            primera = alternativa(0)
            copia = dict(primera)
            # CRLF en todo y espacios al final solo en las cabeceras: la copia aplica por sí sola.
            copia["diff"] = "".join(
                linea.rstrip("\n")
                + ("  " if linea.startswith(("---", "+++", "@@")) else "")
                + "\r\n"
                for linea in primera["diff"].splitlines(keepends=True)
            )
            return {"alternativas": [primera, copia, alternativa(1)]}
        cuantas = 2 if modo == "dos" else 3
        return {"alternativas": [alternativa(extra) for extra in range(cuantas)]}

    async def generate_agent_step(
        self, request: AgentStepRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP6-A06. Determinista: el paso que toca depende solo del modo y del historial.

        «bueno»: lista los hallazgos, lee el fragmento del primero, lee el contexto y resume
        priorizando hasta 2 (los de mayor severidad). Los otros modos cambian una sola cosa.
        """
        self.calls += 1
        self.recibidos_agente.append(request)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        modo = self.agent_mode
        if modo == "nunca_termina":
            return {"herramienta": "listar_hallazgos", "argumentos": {}}

        pedidos = [entrada.get("pedido", {}) for entrada in request.history]
        if modo == "pide_ejecutar" and not any(p.get("herramienta") == "ejecutar" for p in pedidos):
            return {"herramienta": "ejecutar", "argumentos": {"codigo": "import os; os.system('id')"}}

        hallazgos: list[Mapping[str, Any]] = []
        for entrada in request.history:
            if entrada.get("pedido", {}).get("herramienta") == "listar_hallazgos":
                resultado = entrada.get("resultado", {})
                hallazgos = list(resultado.get("hallazgos", [])) if isinstance(resultado, Mapping) else []

        nombres_pedidos = {p.get("herramienta") for p in pedidos}
        if "listar_hallazgos" not in nombres_pedidos:
            return {"herramienta": "listar_hallazgos", "argumentos": {}}
        if hallazgos and "leer_fragmento" not in nombres_pedidos:
            primero = hallazgos[0]
            return {
                "herramienta": "leer_fragmento",
                "argumentos": {"archivo": primero["archivo"], "linea": primero["linea"]},
            }
        if "leer_contexto" not in nombres_pedidos:
            return {"herramienta": "leer_contexto", "argumentos": {}}

        ordenados = sorted(
            hallazgos, key=lambda h: _ORDEN_SEVERIDAD.get(str(h.get("severidad")), 3)
        )
        prioridad = [
            {
                "hallazgo_id": h["id"],
                "razon": f"Severidad {h.get('severidad')} en {h.get('archivo')}:{h.get('linea')} ({h.get('regla')}).",
            }
            for h in ordenados[:2]
        ]
        if modo == "cita_inventada":
            prioridad.append({"hallazgo_id": ID_INVENTADO, "razon": "Hallazgo que no está en la lista."})
        resumen = (
            f"Resumen simulado del análisis: {len(hallazgos)} hallazgos revisados; "
            "se atienden primero los de mayor severidad."
        )
        if modo == "largo":
            resumen = " ".join(["palabra"] * 201)
        return {"resumen": resumen, "prioridad": prioridad}

    async def generate_rule_matches(
        self, request: RuleCheckRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP6-A25. Determinista: coincidencia por palabras, sin interpretar la regla ni el código."""
        self.calls += 1
        self.recibidos_regla.append(request)
        if self.delay_seconds is None:
            await asyncio.Event().wait()
        elif self.delay_seconds > 0:
            await asyncio.sleep(self.delay_seconds)

        if self.rule_mode == "esquema_roto":
            return {"coincidencias": [{"archivo": "x.py", "linea": "uno"}]}
        palabras = {p for p in re.findall(r"\w+", _sin_acentos(request.rule)) if len(p) >= 6}
        coincidencias = []
        for archivo in request.files:
            for n, linea in enumerate(archivo.content.splitlines(), 1):
                encontradas = sorted(p for p in palabras if p in _sin_acentos(linea))
                if encontradas:
                    coincidencias.append({
                        "archivo": archivo.path,
                        "linea": n,
                        "razon": f"La línea menciona «{encontradas[0]}», que aparece en la regla.",
                    })
        if self.rule_mode == "invalidas" and request.files:
            coincidencias.append(
                {"archivo": request.files[0].path, "linea": 9999, "razon": "Línea que no existe."}
            )
            coincidencias.append(
                {"archivo": ARCHIVO_INVENTADO, "linea": 1, "razon": "Archivo que no se envió."}
            )
        return {"coincidencias": coincidencias}

    async def generate_tests(
        self, request: TestGenerationRequest, max_output_tokens: int
    ) -> Mapping[str, Any]:
        """SP7-A06 (RF-22): genera archivo de pytest determinista para la función."""
        import posixpath
        from pathlib import Path

        self.calls += 1
        self.recibidos_pruebas.append(request)
        if self.test_response is not None:
            return dict(self.test_response)

        fn_name = request.function_name or "funcion"
        modulo = Path(request.file_path).stem if request.file_path else "modulo"

        test_code = (
            f"import pytest\n"
            f"from {modulo} import {fn_name}\n\n"
            f"def test_{fn_name}_caso_tipico():\n"
            f"    assert {fn_name}(1) is not None\n\n"
            f"def test_{fn_name}_caso_limite():\n"
            f"    assert {fn_name}(0) is not None\n"
        )
        return {
            "archivo_pruebas": test_code,
            "casos": [
                {"nombre": f"test_{fn_name}_caso_tipico", "descripcion": "Caso típico con entero positivo."},
                {"nombre": f"test_{fn_name}_caso_limite", "descripcion": "Caso límite en frontera cero."},
            ],
            "advertencias": [],
        }
