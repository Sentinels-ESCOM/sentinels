"""Verificador automático de la corrección propuesta por la IA (SP5-A15.1, criterio de SP4-A36.3).

Recibe los archivos del proyecto, el hallazgo que se quiere corregir y la corrección como diff
unificado de un solo archivo. Aplica el diff sobre el texto y revisa tres criterios:

- `sintaxis`: el archivo corregido se sigue leyendo (`ast.parse`).
- `regla_resuelta`: la regla que originó el hallazgo se dispara menos veces en ese archivo.
- `sin_hallazgos_nuevos`: ninguna otra (archivo, regla) aparece más veces que antes.

Regla que no se negocia (CLAUDE.md, ADR-0003): el código del proyecto analizado nunca se importa,
se evalúa ni se ejecuta, ni el original ni el corregido. Aquí solo hay texto, el árbol sintáctico
de `ast.parse` (que lee, no corre) y el motor estático, que también trabaja sobre el texto.

Si ruff no está, `MotorNoDisponible` se propaga: no se inventa un veredicto (sin verdes gratis).
El estado «sin validar» de la respuesta (RN-03) lo decide quien llama (SP5-A06) con `cumple`.
"""

import ast
import posixpath
import re
from collections import Counter
from dataclasses import dataclass

from app.motor import analizar
from app.motor.analizar import Hallazgo

LIMITE_DIFF_BYTES = 200 * 1024

SINTAXIS = "sintaxis"
REGLA_RESUELTA = "regla_resuelta"
SIN_HALLAZGOS_NUEVOS = "sin_hallazgos_nuevos"

NO_SE_EVALUO = "no se evaluó: el archivo no se puede leer"

_CABECERA_BLOQUE = r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@"
# Líneas que git pone antes de las cabeceras --- / +++ y que no cambian nada.
_PREAMBULO_PERMITIDO = ("diff --git ", "index ")


@dataclass(frozen=True)
class Criterio:
    nombre: str
    cumple: bool
    detalle: str

    def a_dict(self) -> dict:
        return {"nombre": self.nombre, "cumple": self.cumple, "detalle": self.detalle}


@dataclass(frozen=True)
class Veredicto:
    """Lo que SP5-A06 pone en `veredicto` de la respuesta de corrección."""

    cumple: bool
    resumen: str
    criterios: tuple[Criterio, ...] = ()

    def a_dict(self) -> dict:
        return {
            "cumple": self.cumple,
            "resumen": self.resumen,
            "criterios": [c.a_dict() for c in self.criterios],
        }


class DiffNoAplica(ValueError):
    """El diff no se puede aplicar exacto sobre el archivo del hallazgo."""


# --- Aplicar el diff (Python puro, sin fuzz) -----------------------------------------------------


def _normalizar_ruta(ruta: str) -> str:
    return ruta.replace("\\", "/")


def _ruta_de_cabecera(linea: str, marca: str) -> str:
    """La ruta de una cabecera `--- a/x` o `+++ b/x`, sin prefijo a/ b/ ni fecha."""
    ruta = linea[len(marca):].split("\t", 1)[0].strip()
    if ruta.startswith('"') and ruta.endswith('"') and len(ruta) >= 2:
        ruta = ruta[1:-1]
    ruta = _normalizar_ruta(ruta)
    if ruta.startswith(("a/", "b/")):
        ruta = ruta[2:]
    return ruta


def _validar_ruta(ruta: str, esperada: str) -> None:
    if ruta == "/dev/null":
        raise DiffNoAplica("el diff crea o borra un archivo; solo se acepta modificar el del hallazgo")
    if ruta.startswith("/") or re.match(r"^[A-Za-z]:", ruta):
        raise DiffNoAplica(f"el diff usa una ruta absoluta ({ruta})")
    if ".." in ruta.split("/"):
        raise DiffNoAplica(f"el diff usa una ruta con '..' ({ruta})")
    if posixpath.normpath(ruta) != posixpath.normpath(esperada):
        raise DiffNoAplica(f"el diff toca otro archivo ({ruta}), no el del hallazgo ({esperada})")


def aplicar_diff(original: str, diff: str, ruta: str) -> str:
    """Aplica un diff unificado de UN archivo sobre `original`; lanza DiffNoAplica si no cuadra.

    Cada bloque debe coincidir exacto en su posición: mismas líneas de contexto y de borrado, en
    la línea que dice su cabecera. No se busca el bloque en otro lado (sin fuzz).
    """
    if not diff or not diff.strip():
        raise DiffNoAplica("el diff está vacío")
    if len(diff.encode("utf-8")) > LIMITE_DIFF_BYTES:
        raise DiffNoAplica(f"el diff pasa de {LIMITE_DIFF_BYTES // 1024} KB")

    lineas_diff = [linea.rstrip("\r") for linea in diff.split("\n")]
    if lineas_diff and lineas_diff[-1] == "":
        lineas_diff.pop()

    i = 0
    while i < len(lineas_diff) and lineas_diff[i].startswith(_PREAMBULO_PERMITIDO):
        i += 1
    if i + 1 >= len(lineas_diff) or not (
        lineas_diff[i].startswith("--- ") and lineas_diff[i + 1].startswith("+++ ")
    ):
        raise DiffNoAplica("el diff no trae las cabeceras --- y +++ de un archivo")
    esperada = _normalizar_ruta(ruta)
    _validar_ruta(_ruta_de_cabecera(lineas_diff[i], "--- "), esperada)
    _validar_ruta(_ruta_de_cabecera(lineas_diff[i + 1], "+++ "), esperada)
    i += 2

    # Se corta por "\n" igual que el diff. str.splitlines() también corta en \x0c, \x1c-\x1e, \x85,
    # U+2028 y U+2029, que pueden estar dentro de una línea de Python (H1 de S019-P3).
    viejas = original.split("\n")
    if viejas[-1] == "":  # el salto final no abre otra línea
        viejas.pop()
    viejas = [linea.rstrip("\r") for linea in viejas]
    original_termina_en_salto = original.endswith(("\n", "\r"))
    nuevas: list[str] = []
    cursor = 0  # siguiente línea de `viejas` (base 0) que todavía no se copia
    bloques = 0
    nueva_sin_salto_final = False

    while i < len(lineas_diff):
        linea = lineas_diff[i]
        if linea.startswith(("--- ", "diff --git ")):
            raise DiffNoAplica("el diff toca más de un archivo")
        cabecera = re.match(_CABECERA_BLOQUE, linea)
        if cabecera is None:
            raise DiffNoAplica(f"línea {i + 1} del diff no es una cabecera de bloque (@@ … @@)")
        inicio_viejo = int(cabecera.group(1))
        cuenta_vieja = int(cabecera.group(2)) if cabecera.group(2) is not None else 1
        cuenta_nueva = int(cabecera.group(4)) if cabecera.group(4) is not None else 1
        i += 1

        borradas_o_contexto: list[str] = []
        agregadas_o_contexto: list[str] = []
        ultimo_tipo = ""
        while i < len(lineas_diff) and not re.match(_CABECERA_BLOQUE, lineas_diff[i]):
            linea = lineas_diff[i]
            if linea.startswith(("--- ", "diff --git ")) and (
                len(borradas_o_contexto) >= cuenta_vieja
                and len(agregadas_o_contexto) >= cuenta_nueva
            ):
                break
            if linea.startswith("\\"):
                # «\ No newline at end of file»: vale para la línea anterior.
                if ultimo_tipo in ("+", " "):
                    nueva_sin_salto_final = True
            elif linea[:1] == " " or linea == "":
                borradas_o_contexto.append(linea[1:])
                agregadas_o_contexto.append(linea[1:])
                ultimo_tipo = " "
            elif linea[:1] == "-":
                borradas_o_contexto.append(linea[1:])
                ultimo_tipo = "-"
            elif linea[:1] == "+":
                agregadas_o_contexto.append(linea[1:])
                ultimo_tipo = "+"
            else:
                raise DiffNoAplica(f"línea {i + 1} del diff no empieza con ' ', '-' ni '+'")
            i += 1

        if len(borradas_o_contexto) != cuenta_vieja or len(agregadas_o_contexto) != cuenta_nueva:
            raise DiffNoAplica(
                f"el bloque {bloques + 1} no tiene las líneas que dice su cabecera "
                f"(-{cuenta_vieja} +{cuenta_nueva})"
            )
        # Con cuenta 0 la cabecera nombra la línea DESPUÉS de la cual se inserta.
        posicion = inicio_viejo - 1 if cuenta_vieja > 0 else inicio_viejo
        if posicion < cursor or posicion + cuenta_vieja > len(viejas):
            raise DiffNoAplica(f"el bloque {bloques + 1} cae fuera del archivo o encima de otro")
        if viejas[posicion:posicion + cuenta_vieja] != borradas_o_contexto:
            raise DiffNoAplica(
                f"el bloque {bloques + 1} no coincide con el archivo en la línea {inicio_viejo}"
            )
        nuevas.extend(viejas[cursor:posicion])
        nuevas.extend(agregadas_o_contexto)
        cursor = posicion + cuenta_vieja
        bloques += 1

    if bloques == 0:
        raise DiffNoAplica("el diff no trae ningún bloque de cambios")

    nuevas.extend(viejas[cursor:])
    toco_el_final = cursor >= len(viejas)
    if nueva_sin_salto_final:
        termina_en_salto = False
    elif toco_el_final:
        termina_en_salto = bool(nuevas)
    else:
        termina_en_salto = original_termina_en_salto
    return "\n".join(nuevas) + ("\n" if termina_en_salto else "")


# --- Los tres criterios --------------------------------------------------------------------------


def _conteo(hallazgos: list[Hallazgo]) -> Counter:
    # El id incluye la línea: no sirve para comparar antes y después de un diff.
    return Counter((h["archivo"], h["regla"]) for h in hallazgos)


def _criterio_sintaxis(ruta: str, corregido: str) -> Criterio:
    try:
        ast.parse(corregido, filename=ruta)
    except SyntaxError as error:
        return Criterio(
            SINTAXIS, False, f"el archivo corregido no se puede leer: línea {error.lineno}, {error.msg}"
        )
    except ValueError as error:  # p. ej. un byte nulo en el texto
        return Criterio(SINTAXIS, False, f"el archivo corregido no se puede leer: {error}")
    return Criterio(SINTAXIS, True, "el archivo corregido se lee sin errores de sintaxis")


def _criterio_regla_resuelta(clave: tuple[str, str], antes: Counter, despues: Counter) -> Criterio:
    archivo, regla = clave
    if antes[clave] == 0:
        return Criterio(
            REGLA_RESUELTA, False,
            f"el motor no encuentra {regla} en {archivo} en el original; no hay qué resolver",
        )
    if despues[clave] < antes[clave]:
        return Criterio(
            REGLA_RESUELTA, True,
            f"{regla} en {archivo}: {antes[clave]} antes, {despues[clave]} después",
        )
    return Criterio(
        REGLA_RESUELTA, False,
        f"{regla} sigue en {archivo}: {antes[clave]} antes, {despues[clave]} después",
    )


def _criterio_sin_hallazgos_nuevos(
    clave: tuple[str, str], antes: Counter, despues: Counter
) -> Criterio:
    nuevos = sorted(
        (archivo, regla, antes[(archivo, regla)], cuenta)
        for (archivo, regla), cuenta in despues.items()
        if (archivo, regla) != clave and cuenta > antes[(archivo, regla)]
    )
    if not nuevos:
        return Criterio(SIN_HALLAZGOS_NUEVOS, True, "no aparece ningún hallazgo nuevo")
    descripcion = "; ".join(
        f"{regla} en {archivo} ({previos} → {ahora})" for archivo, regla, previos, ahora in nuevos
    )
    return Criterio(SIN_HALLAZGOS_NUEVOS, False, f"aparecen hallazgos nuevos: {descripcion}")


def _resumen(criterios: tuple[Criterio, ...]) -> str:
    fallidos = [c.nombre for c in criterios if not c.cumple]
    if not fallidos:
        return "cumple los 3 criterios"
    return "no cumple: " + ", ".join(fallidos)


def verificar_correccion(archivos: list[dict], hallazgo: Hallazgo, diff: str) -> Veredicto:
    """Aplica `diff` sobre el archivo del hallazgo y devuelve el veredicto de los tres criterios.

    `archivos` es lo mismo que recibe el motor: `[{"ruta", "contenido"}]`, todo el proyecto (una
    regla, `codigo-muerto`, mira todos los archivos). No se modifica: se trabaja sobre copias.
    """
    ruta = _normalizar_ruta(hallazgo["archivo"])
    original = next(
        (a for a in archivos if _normalizar_ruta(a["ruta"]) == ruta), None
    )
    if original is None:
        return Veredicto(False, f"no aplica: el archivo del hallazgo ({ruta}) no está en el proyecto")
    try:
        corregido = aplicar_diff(original["contenido"], diff, original["ruta"])
    except DiffNoAplica as motivo:
        return Veredicto(False, f"no aplica: {motivo}")

    sintaxis = _criterio_sintaxis(original["ruta"], corregido)
    if not sintaxis.cumple:
        criterios = (
            sintaxis,
            Criterio(REGLA_RESUELTA, False, NO_SE_EVALUO),
            Criterio(SIN_HALLAZGOS_NUEVOS, False, NO_SE_EVALUO),
        )
        return Veredicto(False, _resumen(criterios), criterios)

    proyecto_original = [{"ruta": a["ruta"], "contenido": a["contenido"]} for a in archivos]
    proyecto_corregido = [
        {"ruta": a["ruta"], "contenido": corregido if a is original else a["contenido"]}
        for a in archivos
    ]
    antes = _conteo(analizar(proyecto_original))
    despues = _conteo(analizar(proyecto_corregido))
    # El motor reporta `archivo` tal como viene la ruta en `archivos`.
    clave = (original["ruta"], hallazgo["regla"])
    criterios = (
        sintaxis,
        _criterio_regla_resuelta(clave, antes, despues),
        _criterio_sin_hallazgos_nuevos(clave, antes, despues),
    )
    return Veredicto(all(c.cumple for c in criterios), _resumen(criterios), criterios)
