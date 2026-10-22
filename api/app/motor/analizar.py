import ast
import hashlib
import json
import os
import subprocess
import sys
from typing import TypedDict


class Hallazgo(TypedDict):
    id: str
    archivo: str
    linea: int
    regla: str
    rf: str
    severidad: str
    mensaje: str
    instrumento: dict
    estado: str
    version_motor: str


VERSION_MOTOR = "0.1.0"

# Lo que el motor evalúa (RN-06): lo que no está aquí no se evaluó.
REGLAS_EVALUADAS = (
    "ruff N801", "ruff N802", "ruff N803", "ruff N806", "ruff N815", "ruff N816",
    "ruff D100", "ruff D101", "ruff D102", "ruff D103",
    "ruff E501", "ruff F401", "ruff F841",
    "regla propia constante-minuscula",
    "regla propia complejidad-ciclomatica", "regla propia funcion-larga",
    "regla propia anidamiento-excesivo",
    "regla propia codigo-muerto", "regla propia codigo-duplicado",
    "regla propia except-sin-tipo", "regla propia except-silencioso",
)

# Umbrales en variables de entorno (A01.3)
UMBRAL_COMPLEJIDAD = int(os.getenv("UMBRAL_COMPLEJIDAD", "10"))
UMBRAL_LINEAS_FUNCION = int(os.getenv("UMBRAL_LINEAS_FUNCION", "50"))
UMBRAL_ANIDAMIENTO = int(os.getenv("UMBRAL_ANIDAMIENTO", "4"))
UMBRAL_LINEAS_DUPLICADAS = int(os.getenv("UMBRAL_LINEAS_DUPLICADAS", "6"))


class MotorNoDisponible(RuntimeError):
    """ruff no se pudo ejecutar: el análisis no se hace a medias (sin verdes gratis)."""


RUFF = [sys.executable, "-m", "ruff"]


def _version_ruff() -> str:
    """Lee la version real de ruff instalada (debe coincidir con requirements.txt)."""
    try:
        salida = subprocess.run(
            [*RUFF, "--version"], capture_output=True, timeout=10, check=True
        ).stdout.decode().strip()
    except (OSError, subprocess.SubprocessError) as error:
        raise MotorNoDisponible("ruff no está disponible") from error
    # salida tipica: "ruff 0.15.1"
    return salida.split()[-1]


def analizar(archivos: list[dict]) -> list[Hallazgo]:
    """
    Motor de análisis: recibe archivos como texto y devuelve hallazgos.

    Args:
        archivos: lista de {"ruta": str, "contenido": str}

    Returns:
        lista de hallazgos con el formato de Jessica
    """
    hallazgos = []
    version_ruff = _version_ruff()

    # Para RF-11 (duplicados), necesitamos ver todo el proyecto junto
    arboles = {}
    for archivo in archivos:
        try:
            arboles[archivo["ruta"]] = ast.parse(archivo["contenido"])
        except SyntaxError:
            arboles[archivo["ruta"]] = None

    for archivo in archivos:
        ruta = archivo["ruta"]
        contenido = archivo["contenido"]

        hallazgos.extend(_analizar_ruff(ruta, contenido, version_ruff))
        hallazgos.extend(_analizar_ast(ruta, contenido, arboles))
        hallazgos.extend(_analizar_seguridad(ruta, contenido, arboles))

    return hallazgos


def _analizar_ruff(ruta: str, contenido: str, version: str) -> list[Hallazgo]:
    """RF-07 a RF-09: ruff sobre el texto, sin escribir a disco."""
    try:
        result = subprocess.run(
            [
                *RUFF, "check", "--isolated",
                "--output-format", "json",
                "--stdin-filename", ruta,
                "-",
                "--select", ",".join(r.split()[1] for r in REGLAS_EVALUADAS if r.startswith("ruff ")),
            ],
            input=contenido.encode(),
            capture_output=True,
            timeout=10,
        )
        data = json.loads(result.stdout) if result.stdout else []
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        raise MotorNoDisponible("ruff no respondió") from error

    hallazgos = []
    for item in data:
        regla = item.get("code", "")

        if regla.startswith("N"):
            rf = "RF-07"
        elif regla.startswith("D"):
            rf = "RF-08"
        elif regla.startswith("E501") or regla.startswith("F"):
            rf = "RF-09"
        else:
            continue

        fila = item.get("location", {}).get("row", 1)
        hallazgos.append({
            "id": f"h-{ruta}-{fila}-{regla}-{len(hallazgos)}"[:100],
            "archivo": ruta,
            "linea": fila,
            "regla": f"ruff {regla}",
            "rf": rf,
            "severidad": "baja",
            "mensaje": item.get("message", ""),
            "instrumento": {"nombre": "ruff", "version": version},
            "estado": "detectado por regla",
            "version_motor": VERSION_MOTOR,
        })

    return hallazgos


def _analizar_ast(ruta: str, contenido: str, arboles: dict) -> list[Hallazgo]:
    """RF-10 a RF-12: sobre el arbol sintactico, sin ejecutar nada."""
    tree = arboles.get(ruta)
    if tree is None:
        return []

    hallazgos = []

    # RF-07: constantes a nivel de modulo deben ir en MAYUSCULAS.
    # Ruff no trae una regla para esto, asi que se revisa a mano.
    for nodo_top in tree.body:
        if isinstance(nodo_top, ast.Assign) and isinstance(nodo_top.value, ast.Constant):
            for objetivo in nodo_top.targets:
                if isinstance(objetivo, ast.Name) and not objetivo.id.startswith("_"):
                    if not objetivo.id.isupper():
                        hallazgos.append(_crear_hallazgo(
                            ruta, nodo_top.lineno, "constante-minuscula", "RF-07",
                            "baja",
                            f"La constante de modulo '{objetivo.id}' deberia "
                            f"ir en MAYUSCULAS",
                        ))

    for nodo in ast.walk(tree):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # RF-10: complejidad ciclomatica
            complejidad = _complejidad_ciclomatica(nodo)
            if complejidad > UMBRAL_COMPLEJIDAD:
                hallazgos.append(_crear_hallazgo(
                    ruta, nodo.lineno, "complejidad-ciclomatica", "RF-10",
                    "media",
                    f"La funcion '{nodo.name}' tiene complejidad {complejidad} "
                    f"(umbral: {UMBRAL_COMPLEJIDAD})",
                ))

            # RF-10: longitud de la funcion
            lineas = (nodo.end_lineno or nodo.lineno) - nodo.lineno + 1
            if lineas > UMBRAL_LINEAS_FUNCION:
                hallazgos.append(_crear_hallazgo(
                    ruta, nodo.lineno, "funcion-larga", "RF-10",
                    "media",
                    f"La funcion '{nodo.name}' tiene {lineas} lineas "
                    f"(umbral: {UMBRAL_LINEAS_FUNCION})",
                ))

            # RF-10: anidamiento
            profundidad = _profundidad_anidamiento(nodo)
            if profundidad > UMBRAL_ANIDAMIENTO:
                hallazgos.append(_crear_hallazgo(
                    ruta, nodo.lineno, "anidamiento-excesivo", "RF-10",
                    "media",
                    f"La funcion '{nodo.name}' tiene anidamiento de "
                    f"{profundidad} niveles (umbral: {UMBRAL_ANIDAMIENTO})",
                ))

        # RF-12: manejo de errores
        if isinstance(nodo, ast.ExceptHandler):
            if nodo.type is None:
                hallazgos.append(_crear_hallazgo(
                    ruta, nodo.lineno, "except-sin-tipo", "RF-12", "media",
                    "Bloque 'except:' sin tipo especifico",
                ))
            elif _es_except_pass(nodo):
                hallazgos.append(_crear_hallazgo(
                    ruta, nodo.lineno, "except-silencioso", "RF-12", "media",
                    "Bloque 'except Exception: pass' silencia el error",
                ))

    # RF-11: funciones que nadie llama (en este mismo archivo/proyecto)
    hallazgos.extend(_funciones_sin_uso(ruta, tree, arboles))


    # RF-11: bloques duplicados de 6+ lineas
    hallazgos.extend(_bloques_duplicados(ruta, contenido, arboles))

    return hallazgos


def _crear_hallazgo(ruta, linea, regla, rf, severidad, mensaje) -> Hallazgo:
    return {
        "id": f"h-{ruta}-{linea}-{regla}"[:100],
        "archivo": ruta,
        "linea": linea,
        "regla": f"regla propia {regla}",
        "rf": rf,
        "severidad": severidad,
        "mensaje": mensaje,
        "instrumento": {"nombre": "regla propia", "version": VERSION_MOTOR},
        "estado": "detectado por regla",
        "version_motor": VERSION_MOTOR,
    }


def _complejidad_ciclomatica(nodo: ast.AST) -> int:
    """Cuenta puntos de decision: if, for, while, except, and/or, etc."""
    complejidad = 1
    for sub in ast.walk(nodo):
        if isinstance(sub, (ast.If, ast.For, ast.AsyncFor, ast.While,
                             ast.ExceptHandler, ast.With, ast.AsyncWith)):
            complejidad += 1
        elif isinstance(sub, ast.BoolOp):
            complejidad += len(sub.values) - 1
    return complejidad


def _profundidad_anidamiento(nodo: ast.AST, nivel: int = 0) -> int:
    """Profundidad maxima de if/for/while anidados dentro de la funcion."""
    maxima = nivel
    for hijo in ast.iter_child_nodes(nodo):
        if isinstance(hijo, (ast.If, ast.For, ast.AsyncFor, ast.While,
                              ast.With, ast.AsyncWith)):
            maxima = max(maxima, _profundidad_anidamiento(hijo, nivel + 1))
        else:
            maxima = max(maxima, _profundidad_anidamiento(hijo, nivel))
    return maxima


def _es_except_pass(nodo: ast.ExceptHandler) -> bool:
    tipo_generico = isinstance(nodo.type, ast.Name) and nodo.type.id == "Exception"
    cuerpo_vacio = len(nodo.body) == 1 and isinstance(nodo.body[0], ast.Pass)
    return tipo_generico and cuerpo_vacio


def _funciones_sin_uso(ruta: str, tree: ast.AST, arboles: dict) -> list[Hallazgo]:
    """Funciones definidas en este archivo que nadie llama en TODO el proyecto."""
    hallazgos = []
    definidas = {}

    for nodo in ast.walk(tree):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not nodo.name.startswith("_") and nodo.name not in ("analizar", "main"):
                definidas[nodo.name] = nodo.lineno

    llamadas = set()
    for otro_tree in arboles.values():
        if otro_tree is None:
            continue
        for nodo in ast.walk(otro_tree):
            if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name):
                llamadas.add(nodo.func.id)
            elif isinstance(nodo, ast.Attribute):
                llamadas.add(nodo.attr)

    hallazgos = []
    for nombre, linea in definidas.items():
        if nombre not in llamadas:
            hallazgos.append(_crear_hallazgo(
                ruta, linea, "codigo-muerto", "RF-11", "media",
                f"La funcion '{nombre}' no se llama en ningun lugar del proyecto",
            ))
    return hallazgos


def _bloques_duplicados(ruta: str, contenido: str, arboles: dict) -> list[Hallazgo]:
    """Bloques identicos de 6+ lineas (comparando linea por linea, sin
    quitar las lineas en blanco: quitarlas rompe la posicion y genera
    falsos positivos entre ventanas vecinas que solo comparten relleno)."""
    lineas = contenido.splitlines()
    tam = UMBRAL_LINEAS_DUPLICADAS
    if len(lineas) < tam:
        return []

    vistos = {}
    hallazgos = []
    for i in range(len(lineas) - tam + 1):
        ventana = [l.strip() for l in lineas[i:i + tam]]
        no_blancas = [l for l in ventana if l]
        # Exige que el bloque sea casi todo contenido real, no relleno
        if len(no_blancas) < tam - 1:
            continue
        bloque = "\n".join(ventana)
        h = hashlib.sha256(bloque.encode()).hexdigest()
        if h in vistos and vistos[h] + tam <= i:
            hallazgos.append(_crear_hallazgo(
                ruta, i + 1, "codigo-duplicado", "RF-11", "media",
                f"Bloque identico al de la linea {vistos[h] + 1} "
                f"({tam}+ lineas)",
            ))
        elif h not in vistos:
            vistos[h] = i

    return hallazgos


def _analizar_seguridad(ruta: str, contenido: str, arboles: dict) -> list[Hallazgo]:
    """RF-13 a RF-16: sobre el árbol sintáctico, sin ejecutar nada."""
    tree = arboles.get(ruta)
    if tree is None:
        return []

    hallazgos = []
    for nodo in ast.walk(tree):
        # RF-13 (primera regla): eval o exec con un argumento que no es constante
        if (
            isinstance(nodo, ast.Call)
            and isinstance(nodo.func, ast.Name)
            and nodo.func.id in ("eval", "exec")
            and nodo.args
            and not isinstance(nodo.args[0], ast.Constant)
        ):
            h = _crear_hallazgo(
                ruta, nodo.lineno, "eval-dato-externo", "RF-13", "crítica",
                f"{nodo.func.id}() recibe un valor que no es constante",
            )
            h["eje"] = "seguridad"
            hallazgos.append(h)
    return hallazgos
