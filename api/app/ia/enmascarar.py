"""Enmascarar secretos antes de mandar texto al proveedor de IA (SP5-A07.1, RN-10).

Antes de explicar (y, cuando exista SP5-A06, de corregir) un hallazgo, el fragmento de código y las
frases de contexto pasan por un detector de secretos. Cada tramo que el detector marca se reemplaza
por «secreto enmascarado» en la COPIA que se manda al proveedor; el texto original no cambia.

Un detector cumple `DetectorSecretos`: recibe el texto y devuelve los tramos `[inicio, fin)` que son
secreto. El de uso por omisión es `detector_por_omision`, la unión de `detector_rf15` (las reglas de
RF-15 del motor de Sergio, SP5-A02, aplicadas a texto suelto) y `detector_provisional` (el de la S019,
que se conserva para no perder ningún caso que ya cubría).

Si el detector falla, no se manda nada: `enmascarar` lanza `EnmascaradoFallo` y quien llama responde
sin consultar al proveedor. Un fallo nunca deja pasar el texto sin enmascarar.
"""

import re
from collections.abc import Callable
from dataclasses import replace

from app.motor.analizar import (
    _CANDIDATO_AL_AZAR,
    _NOMBRE_LLAVE,
    _NOMBRE_PASSWORD,
    _PATRONES_SECRETO,
    _entropia,
    _umbral_entropia,
)

from .contracts import CorrectionRequest, ExplanationRequest

Tramo = tuple[int, int]
DetectorSecretos = Callable[[str], list[Tramo]]

MARCA_SECRETO = "«secreto enmascarado»"


class EnmascaradoFallo(RuntimeError):
    """El detector de secretos falló o devolvió tramos inválidos: no se envía nada."""


# Detector de la S019, escrito antes de SP5-A02. No es el detector de RF-15: tres patrones; sigue
# dentro de detector_por_omision. No marca valores que se leen del entorno (`password = os.environ["X"]`).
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


# --- Detector de RF-15 (SP5-A02) sobre texto suelto ---------------------------------------------
# _analizar_secretos (app/motor/analizar.py, Sergio) recorre el árbol de `ast` de un archivo entero y
# devuelve hallazgos con línea. Aquí llegan fragmentos y frases de contexto que pueden no ser Python
# válido, así que sus mismas reglas se aplican con expresiones regulares, sin `ast.parse` ni ejecutar
# nada: los patrones (_PATRONES_SECRETO) sobre todo el texto, y las asignaciones `nombre = "valor"`
# con los nombres de contraseña (_NOMBRE_PASSWORD) o de llave (_NOMBRE_LLAVE, con
# _CANDIDATO_AL_AZAR y _entropia >= _umbral_entropia(), es decir UMBRAL_ENTROPIA).
# Diferencias con el motor, todas hacia enmascarar de más: los patrones también se buscan fuera de
# las cadenas (en comentarios o texto libre) y el nombre puede ser un atributo (`self.password`) o un
# argumento con nombre (`f(password="…")`). La entropía se mide sobre el texto entre comillas tal
# cual (sin interpretar escapes).
_LITERAL = (
    r'"""(?:\\.|[^\\])*?"""'
    r"|'''(?:\\.|[^\\])*?'''"
    r'|"(?:\\.|[^"\\\n])*"'
    r"|'(?:\\.|[^'\\\n])*'"
)
_ASIGNACION_LITERAL = re.compile(
    r"(?<!\w)(?P<nombre>[^\W\d]\w*)\s*"  # identificador
    # Anotación opcional (`password: str = "…"`), acotada: sin `\s*` que se encime con ella, una
    # línea larga de contexto no hace retroceder a la expresión.
    r"(?::[^=\n]{0,80})?"
    r"(?<![=!<>])=(?!=)\s*"  # `=` que asigna, no `==`, `!=`, `<=` ni `>=`
    r"[rRuU]?(?P<literal>" + _LITERAL + r")"  # cadena (no f-string ni bytes, como el motor)
)


def detector_rf15(texto: str) -> list[Tramo]:
    """Tramos de los secretos de RF-15: llave de AWS, token de GitHub, contraseña literal y cadena
    de alta entropía asignada a un nombre de llave. Solo el valor; el nombre no se marca."""
    tramos = [m.span() for _, patron, _ in _PATRONES_SECRETO for m in patron.finditer(texto)]
    for m in _ASIGNACION_LITERAL.finditer(texto):
        literal = m.group("literal")
        comillas = 3 if literal[:3] in ('"""', "'''") else 1
        inicio, fin = m.start("literal") + comillas, m.end("literal") - comillas
        valor = texto[inicio:fin]
        if not valor:
            continue
        nombre = m.group("nombre").lower()
        if any(p in nombre for p in _NOMBRE_PASSWORD) or (
            any(p in nombre for p in _NOMBRE_LLAVE)
            and _CANDIDATO_AL_AZAR.fullmatch(valor)
            and _entropia(valor) >= _umbral_entropia()
        ):
            tramos.append((inicio, fin))
    return tramos


def detector_por_omision(texto: str) -> list[Tramo]:
    """La unión de detector_rf15 y detector_provisional; `enmascarar` fusiona los tramos."""
    return [*detector_rf15(texto), *detector_provisional(texto)]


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


def enmascarar_conservando_lineas(texto: str, detector: DetectorSecretos) -> tuple[str, int]:
    """Como `enmascarar`, pero cada tramo conserva sus saltos de línea (SP6-A25).

    Un secreto de varias líneas queda como MARCA_SECRETO seguida de los mismos saltos, así que el
    texto enmascarado tiene el mismo número de líneas que el original y la línea N sigue siendo la N.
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
        partes.append(MARCA_SECRETO + "\n" * texto.count("\n", inicio, fin))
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


def enmascarar_texto(texto: str, detector: DetectorSecretos = detector_por_omision) -> str:
    """Reemplaza secretos en `texto` usando el detector; devuelve el texto enmascarado."""
    enmascarado, _ = enmascarar(texto, detector)
    return enmascarado


def enmascarar_solicitud_correccion(
    request: CorrectionRequest, detector: DetectorSecretos = detector_por_omision
) -> tuple[CorrectionRequest, int]:
    """Copia de `CorrectionRequest` con la función afectada enmascarada; no toca el original."""
    funcion, total = enmascarar(request.function_code, detector)
    return replace(request, function_code=funcion), total

