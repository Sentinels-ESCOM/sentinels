"""Servicio de alternativas de corrección con IA (SP7-A11, RF-35).

El proveedor solo propone `{diff, explicacion}` por alternativa. Todo lo demás lo pone el código:
las tres revisiones sin ejecutar (RF-33), la validación, las líneas cambiadas y «recomendada»
(RF-24 y ADR-0011: «óptima» no se le pregunta al modelo). La respuesta sale validada contra el
contrato v0.7 (`alternativas.schema.json`); si no lo cumple, se lanza `AlternativasInvalida` y la
ruta responde 503 sin mostrar nada del proveedor.
"""

import asyncio
import logging
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from app.esquemas_s7 import AlternativasInvalida, validar_alternativas
from app.tiempos import tiempos_de_alternativa

from .contracts import CorrectionRequest
from .enmascarar import enmascarar_texto
from .provider import LlmProvider
from .verificador_correccion import verificar_correccion

registro_log = logging.getLogger(__name__)

MAX_ALTERNATIVAS = 3

MOTIVO_ENTORNO_APAGADO = "entorno aislado apagado"
MOTIVO_SIN_PRUEBAS = "sin pruebas generadas (SP7-A12 pendiente)"
ESTADO_CONSERVA = "conserva"


@dataclass(frozen=True)
class AlternativasOutcome:
    respuesta: dict[str, Any]
    tokens: dict[str, Any]


def contar_lineas_cambiadas(diff: str) -> int:
    """Por bloque, el mayor entre líneas quitadas y agregadas (cambiar 1 línea = 1, no 2)."""
    total = quitadas = agregadas = 0
    for linea in diff.splitlines():
        if linea.startswith("@@"):
            total += max(quitadas, agregadas)
            quitadas = agregadas = 0
        elif linea.startswith(("---", "+++")):
            continue
        elif linea.startswith("-"):
            quitadas += 1
        elif linea.startswith("+"):
            agregadas += 1
    return total + max(quitadas, agregadas)


_CABECERA_BLOQUE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)$")
_SIN_CUENTAS = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def recontar_cabeceras(diff: str) -> str:
    """Rehace las cuentas de cada cabecera `@@` con el cuerpo real, como `git apply --recount`.

    S030-P7: el modelo cuenta mal las líneas de la cabecera y el aplicador del verificador (estricto,
    sin fuzz) rechazaba el diff entero. Aquí solo cambian las dos cuentas: el inicio se conserva y el
    verificador sigue exigiendo contexto y borrados exactos en su posición. Se cuenta igual que
    `aplicar_diff`: contexto (o línea vacía) suma a viejas y nuevas, `-` a viejas, `+` a nuevas, y
    `\\ No newline at end of file` no cuenta. Un bloque con una línea que no se puede leer, o cuyo
    recuento pasaría de 0 líneas viejas a más (o al revés, que cambia dónde se inserta), queda como
    llegó y lo decide el verificador.
    """
    lineas = diff.split("\n")
    termina_en_salto = lineas[-1] == ""
    if termina_en_salto:
        lineas.pop()
    i = 0
    while i < len(lineas):
        cabecera = _CABECERA_BLOQUE.match(lineas[i].rstrip("\r"))
        if cabecera is None:
            i += 1
            continue
        j = i + 1
        viejas = nuevas = 0
        legible = True
        while j < len(lineas):
            linea = lineas[j].rstrip("\r")
            siguiente = lineas[j + 1] if j + 1 < len(lineas) else ""
            if _CABECERA_BLOQUE.match(linea) or linea.startswith("diff --git ") or (
                linea.startswith("--- ") and siguiente.startswith("+++ ")
            ):
                break  # otro bloque u otro archivo (eso lo rechaza el verificador)
            if linea.startswith("\\"):
                pass
            elif linea == "" or linea[0] == " ":
                viejas += 1
                nuevas += 1
            elif linea[0] == "-":
                viejas += 1
            elif linea[0] == "+":
                nuevas += 1
            else:
                legible = False
                break
            j += 1
        cuenta_vieja = int(cabecera.group(2)) if cabecera.group(2) is not None else 1
        if legible and (viejas == 0) == (cuenta_vieja == 0):
            fin = "\r" if lineas[i].endswith("\r") else ""
            lineas[i] = (
                f"@@ -{cabecera.group(1)},{viejas} +{cabecera.group(3)},{nuevas} @@"
                f"{cabecera.group(5)}{fin}"
            )
        i = max(j, i + 1)
    return "\n".join(lineas) + ("\n" if termina_en_salto else "")


def normalizar_diff(diff: str) -> str:
    """Llave para comparar diffs (A11.2): sin CRLF, sin espacios al final ni líneas vacías.

    Solo sirve para saber si dos alternativas son la misma; el diff que se revisa y se responde es
    el que mandó el modelo, con sus cabeceras recontadas (una línea de contexto en blanco sí cuenta
    al aplicarlo).
    """
    lineas = (linea.rstrip() for linea in diff.replace("\r\n", "\n").replace("\r", "\n").split("\n"))
    # Las cuentas de la cabecera @@ no distinguen dos alternativas: el contenido sí (S030-P8; si no,
    # una copia con una línea en blanco de más dejaría de contar como repetida tras el recuento).
    return "\n".join(_SIN_CUENTAS.sub(r"@@ -\1 +\2 @@", linea) for linea in lineas if linea)


def _sandbox_encendido() -> bool:
    # Mismo criterio que app/aislado.py: encendido solo si vale exactamente «true».
    return os.environ.get("SANDBOX_ENABLED", "false").strip().lower() == "true"


def validar_alternativa(
    archivos: list[dict], hallazgo: Mapping[str, Any], diff: str
) -> dict[str, Any]:
    """Validación de comportamiento de una alternativa (A11.3, RF-23, SP7-A12 Mau).

    Con el entorno aislado encendido, corre las pruebas generadas o existentes sobre el original
    y sobre el corregido con `ValidadorAlternativaService` y responde «conserva» o «rompe».
    Si no hay entorno aislado o faltan pruebas, responde «no se pudo validar».
    Sin pruebas nunca es «conserva» (A12.2).
    """
    from .validador_alternativa import ValidadorAlternativaService

    validador = ValidadorAlternativaService()
    # Extraer contenido de pruebas si vienen en los archivos del proyecto
    archivo_pruebas = None
    for a in archivos:
        r = a.get("ruta", "")
        if r.startswith("test_") or r.endswith("_test.py") or "tests/" in r:
            archivo_pruebas = a.get("contenido")
            break

    return validador.validar_alternativa_sync(
        archivos_proyecto=archivos,
        hallazgo=hallazgo,
        diff=diff,
        archivo_pruebas_contenido=archivo_pruebas,
    )


def elegir_recomendada(alternativas: list[dict[str, Any]]) -> int | None:
    """ADR-0011: cumple las tres revisiones **y** conserva; entre varias, la de menos líneas.

    Si empatan, la primera en el orden en que llegaron (`min` se queda con la primera). A lo más
    una; si ninguna pasa los dos filtros, ninguna. Lo que diga el modelo no entra aquí.
    """
    candidatas = [
        indice
        for indice, alternativa in enumerate(alternativas)
        if alternativa["veredicto"].get("cumple") is True
        and alternativa["validacion"].get("estado") == ESTADO_CONSERVA
    ]
    if not candidatas:
        return None
    return min(candidatas, key=lambda indice: alternativas[indice]["lineas_cambiadas"])


_HEX_MOJIBAKE = re.compile(r"<([0-9A-Fa-f]{2})>")


def _limpiar_mojibake(cadena: str) -> str:
    """Convierte escapes '<FE>', '<FA>', '<E1>', etc. (Latin-1/CP1252 de modelos ligeros) a UTF-8."""
    if "<" not in cadena:
        return cadena

    def _reemplazar(m: re.Match[str]) -> str:
        codigo = int(m.group(1), 16)
        # Mapeo frecuente donde el modelo ligero emite <FE> para 'ó' en palabras como funci<FE>n
        if codigo == 0xFE:
            return "ó"
        if codigo == 0xFA:
            return "ó"
        if 0xA0 <= codigo <= 0xFF:
            return chr(codigo)
        return m.group(0)

    # Casos contextuales en español donde el modelo usa <FA> para 'í' (vac<FA>a) vs 'ó' (c<FA>digo)
    limpio = re.sub(r"(?i)(vac)<FA>(a)", r"\1í\2", cadena)
    return _HEX_MOJIBAKE.sub(_reemplazar, limpio)


def _texto(valor: Any) -> str | None:
    if not isinstance(valor, str) or not valor.strip():
        return None
    return _limpiar_mojibake(valor.strip())


def _leer_propuesta(propuesta: Any) -> tuple[str, dict[str, str]] | None:
    """`(diff, explicacion)` si la propuesta trae las cuatro piezas como texto; si no, None."""
    if not isinstance(propuesta, Mapping):
        return None
    diff = propuesta.get("diff")
    explicacion = propuesta.get("explicacion")
    if not isinstance(diff, str) or not diff.strip() or not isinstance(explicacion, Mapping):
        return None
    # El diff no se recorta: su última línea de contexto puede ser una línea en blanco (" ").
    if not diff.endswith("\n"):
        diff += "\n"
    diff = recontar_cabeceras(diff)  # S030-P8: el modelo cuenta mal las líneas de la cabecera
    # La marca [IA] no es un campo: la pinta la pantalla (como en RF-33 y regla-ahora).
    partes = {
        clave: _texto(explicacion.get(clave))
        for clave in ("que_cambia", "por_que_resuelve", "que_conserva")
    }
    textos = {clave: texto for clave, texto in partes.items() if texto is not None}
    if len(textos) != len(partes):
        return None
    return diff, textos


def _registrar_descarte(numero: int, motivo: str) -> None:
    """S030-P8: por qué se quitó cada propuesta (INFO). Solo el motivo, recortado; nunca el diff."""
    registro_log.info("Alternativas: propuesta %d descartada: %s", numero, motivo[:200])


def _razon_una_sola(raw: Mapping[str, Any], propuestas: int, repetidas: int, descartadas: int) -> str:
    """Por qué la respuesta trae una sola alternativa (A11.2): la del modelo o la nuestra."""
    if propuestas == 1:
        return _texto(raw.get("razon_una_sola")) or (
            "El modelo propuso una sola alternativa y no dio su razón."
        )
    partes = []
    if repetidas:
        partes.append(f"{repetidas} repetida{'s' if repetidas > 1 else ''}")
    if descartadas:
        partes.append(
            f"{descartadas} que no se pudo leer o aplicar" if descartadas == 1
            else f"{descartadas} que no se pudieron leer o aplicar"
        )
    verbo = "se quitó" if repetidas + descartadas == 1 else "se quitaron"
    return f"El modelo propuso {propuestas}; {verbo} {' y '.join(partes)}."


class AlternativesService:
    def __init__(self, provider: LlmProvider, max_output_tokens: int = 4096) -> None:
        self.provider = provider
        self.max_output_tokens = max_output_tokens

    async def propose_alternatives(
        self,
        request: CorrectionRequest,
        project_files: list[dict],
        hallazgo_motor: dict,
    ) -> AlternativasOutcome:
        """Una sola llamada al proveedor; la respuesta sale validada contra el contrato v0.7."""
        # Enmascarar la función afectada antes de enviarla (RN-10, SP5-A07.1), igual que RF-33.
        req_enmascarado = CorrectionRequest(
            finding_id=request.finding_id,
            file_path=request.file_path,
            line=request.line,
            rule=request.rule,
            severity=request.severity,
            function_code=enmascarar_texto(request.function_code),
            file_content=request.file_content,
            function_start_line=request.function_start_line,
            function_end_line=request.function_end_line,
        )
        raw = await self.provider.generate_alternatives(
            req_enmascarado, max_output_tokens=self.max_output_tokens
        )

        tokens = getattr(self.provider, "last_usage", None) or {
            "promptTokenCount": 0,
            "candidatesTokenCount": 0,
            "totalTokenCount": 0,
        }
        version = (
            getattr(self.provider, "last_model_version", None)
            or ("1.0.0" if self.provider.name == "simulado" else "v1")
        )

        propuestas = raw.get("alternativas") if isinstance(raw, Mapping) else None
        if not isinstance(propuestas, list):
            raise AlternativasInvalida(["El proveedor no devolvió una lista de alternativas."])

        alternativas: list[dict[str, Any]] = []
        vistas: set[str] = set()
        repetidas = descartadas = 0
        for numero, propuesta in enumerate(propuestas, 1):
            leida = _leer_propuesta(propuesta)
            if leida is None:
                descartadas += 1
                _registrar_descarte(numero, "no trae diff o alguna de las tres partes de la explicación")
                continue
            diff, partes = leida
            llave = normalizar_diff(diff)
            if llave in vistas:
                repetidas += 1  # dos con el mismo diff normalizado cuentan como una (A11.2)
                _registrar_descarte(numero, "repetida")
                continue
            if len(alternativas) == MAX_ALTERNATIVAS:
                continue  # el modelo mandó más de 3 distintas: se quedan las primeras 3
            # S042-P2 (H1): el motor corre en un hilo; en el event loop congelaba toda la API.
            veredicto = await asyncio.to_thread(
                verificar_correccion, project_files, hallazgo_motor, diff
            )
            if not veredicto.criterios:
                # Sin criterios = el diff no se pudo aplicar sobre el archivo: no es alternativa.
                # Su llave no se registra: una copia igual que sí aplique (H1) no es «repetida» de ella.
                descartadas += 1
                _registrar_descarte(numero, veredicto.resumen)
                continue
            vistas.add(llave)
            validacion = await asyncio.to_thread(
                validar_alternativa, project_files, hallazgo_motor, diff
            )
            alternativas.append(
                {
                    "id": f"alt-{len(alternativas) + 1}",
                    "diff": diff,
                    "explicacion": partes,
                    "veredicto": veredicto.a_dict(),
                    "validacion": validacion,
                    # Contadas del diff por el código, nunca pedidas al modelo.
                    "lineas_cambiadas": contar_lineas_cambiadas(diff),
                    # Lo decide elegir_recomendada; cualquier «recomendada» del modelo se ignora.
                    "recomendada": False,
                }
            )

        # RF-20 (SP8-A07.3): tiempos en el formato del contrato v0.8 en las de optimización.
        tiempos = await asyncio.to_thread(tiempos_de_alternativa, hallazgo_motor)
        if tiempos is not None:
            for alternativa in alternativas:
                alternativa["tiempos"] = dict(tiempos)

        recomendada = elegir_recomendada(alternativas)
        if recomendada is not None:
            alternativas[recomendada]["recomendada"] = True

        if repetidas or descartadas:
            # El contrato no tiene campo para contarlas cuando quedan varias; queda en el registro.
            registro_log.info(
                "Alternativas: %d propuestas, %d repetidas, %d descartadas, %d quedan",
                len(propuestas), repetidas, descartadas, len(alternativas),
            )

        respuesta = {
            "alternativas": alternativas,
            "razon_una_sola": (
                _razon_una_sola(raw, len(propuestas), repetidas, descartadas)
                if len(alternativas) == 1
                else None
            ),
            # Sin pruebas ejecutadas: el esquema admite null y no tiene un origen «ninguna».
            "pruebas": None,
            "modelo": self.provider.model,
            "version": version,
            "tokens": tokens,
        }
        return AlternativasOutcome(respuesta=validar_alternativas(respuesta), tokens=tokens)
