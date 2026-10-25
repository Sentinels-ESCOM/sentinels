"""Enmascarar secretos antes de mandar texto al proveedor de IA (SP5-A07.1, RN-10).

Antes de explicar (y, cuando exista SP5-A06, de corregir) un hallazgo, el fragmento de código y las
frases de contexto pasan por un detector de secretos. Cada tramo que el detector marca se reemplaza
por «secreto enmascarado» en la COPIA que se manda al proveedor; el texto original no cambia.

La interfaz que tiene que cumplir el detector de SP5-A02 (o adaptarse a ella) es `DetectorSecretos`:
recibe el texto y devuelve los tramos `[inicio, fin)` que son secreto. Mientras A02 no exista se usa
`detector_provisional`, que NO es el detector de RF-15.

Si el detector falla, no se manda nada: `enmascarar` lanza `EnmascaradoFallo` y quien llama responde
sin consultar al proveedor. Un fallo nunca deja pasar el texto sin enmascarar.
"""

import re
from collections.abc import Callable
from dataclasses import replace

from .contracts import CorrectionRequest, ExplanationRequest

Tramo = tuple[int, int]
DetectorSecretos = Callable[[str], list[Tramo]]

MARCA_SECRETO = "«secreto enmascarado»"


class EnmascaradoFallo(RuntimeError):
    """El detector de secretos falló o devolvió tramos inválidos: no se envía nada."""


# PROVISIONAL hasta SP5-A02 (detector de Sergio). No es el detector de RF-15: solo tres patrones para
# probar el enchufe. No marca valores que se leen del entorno (`password = os.environ["X"]`).
_TOKEN_GITHUB = r"ghp_[A-Za-z0-9]{36}"
_LLAVE_AWS = r"AKIA[0-9A-Z]{16}"
# Solo el valor literal entre comillas, no el nombre: password = "…", api_key = '…', db_token = "…".
_VALOR_ASIGNADO = (
    r"(?i)\b\w*?(?:password|passwd|secret|token|api_key)\s*=\s*"
    r"(?P<comilla>[\"'])(?P<valor>[^\"'\n]+)(?P=comilla)"
)


def detector_provisional(texto: str) -> list[Tramo]:
    """Tramos de tokens de GitHub (ghp_), llaves de AWS (AKIA) y valores asignados a password & cía."""
    tramos = [m.span() for m in re.finditer(_TOKEN_GITHUB, texto)]
    tramos += [m.span() for m in re.finditer(_LLAVE_AWS, texto)]
    tramos += [m.span("valor") for m in re.finditer(_VALOR_ASIGNADO, texto)]
    return tramos


def _fusionar(tramos: list[Tramo], largo: int) -> list[Tramo]:
    fusionados: list[Tramo] = []
    for inicio, fin in sorted(tramos):
        if not (isinstance(inicio, int) and isinstance(fin, int) and 0 <= inicio < fin <= largo):
            raise EnmascaradoFallo(f"el detector devolvió un tramo inválido ({inicio}, {fin})")
        if fusionados and inicio <= fusionados[-1][1]:
            fusionados[-1] = (fusionados[-1][0], max(fusionados[-1][1], fin))
        else:
            fusionados.append((inicio, fin))
    return fusionados


def enmascarar(texto: str, detector: DetectorSecretos) -> tuple[str, int]:
    """Reemplaza cada tramo secreto por MARCA_SECRETO; devuelve el texto y cuántos reemplazó.

    Los tramos que se enciman o se tocan se fusionan en uno solo.
    """
    try:
        tramos = list(detector(texto))
    except Exception as error:
        raise EnmascaradoFallo(f"el detector de secretos falló: {type(error).__name__}") from error
    fusionados = _fusionar(tramos, len(texto))
    partes = []
    cursor = 0
    for inicio, fin in fusionados:
        partes.append(texto[cursor:inicio])
        partes.append(MARCA_SECRETO)
        cursor = fin
    partes.append(texto[cursor:])
    return "".join(partes), len(fusionados)


def enmascarar_solicitud(
    request: ExplanationRequest, detector: DetectorSecretos
) -> tuple[ExplanationRequest, int]:
    """Copia de `request` con el fragmento y cada frase de contexto enmascarados; no toca el original."""
    fragmento, total = enmascarar(request.code_fragment, detector)
    contexto = []
    for item in request.context_items:
        frase, cuantos = enmascarar(item.phrase, detector)
        contexto.append(replace(item, phrase=frase))
        total += cuantos
    return replace(request, code_fragment=fragmento, context_items=tuple(contexto)), total


def enmascarar_texto(texto: str, detector: DetectorSecretos | None = None) -> str:
    """Reemplaza secretos en `texto` usando el detector; devuelve el texto enmascarado."""
    det = detector if detector is not None else detector_provisional
    enmascarado, _ = enmascarar(texto, det)
    return enmascarado


def enmascarar_solicitud_correccion(
    request: CorrectionRequest, detector: DetectorSecretos = detector_provisional
) -> tuple[CorrectionRequest, int]:
    """Copia de `CorrectionRequest` con la función afectada enmascarada; no toca el original."""
    funcion, total = enmascarar(request.function_code, detector)
    return replace(request, function_code=funcion), total

