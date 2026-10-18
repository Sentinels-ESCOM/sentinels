"""Motor provisional de buenas prácticas (SP4-A19) mientras llega el motor de Sergio.

Solo se usa si se arranca la API con SENTINELS_MOTOR=provisional (desarrollo y pruebas locales);
nunca en lo desplegado. Analiza de verdad el código que recibe, pero con tres reglas mínimas, y
cada mensaje lo dice: «[motor provisional]».

Regla que no se negocia: el código del usuario se lee como texto con ast.parse. Nunca se importa,
se evalúa ni se ejecuta.
"""

import ast
import re

VERSION_MOTOR = "0.0.1"
PREFIJO = "[motor provisional] "

REGLAS = {
    "nombres-snake-case": ("RF-07", "baja"),
    "docstring-funcion": ("RF-08", "baja"),
    "except-sin-tipo": ("RF-12", "media"),
}
_SNAKE = re.compile(r"[a-z][a-z0-9_]*")


def reglas_evaluadas() -> list[str]:
    return sorted(REGLAS)


def _hallazgo(ruta: str, linea: int, regla: str, mensaje: str) -> dict:
    rf, severidad = REGLAS[regla]
    return {
        "id": "sin-asignar",
        "archivo": ruta,
        "linea": linea,
        "regla": regla,
        "rf": rf,
        "severidad": severidad,
        "mensaje": PREFIJO + mensaje,
        "instrumento": {"nombre": "regla propia", "version": VERSION_MOTOR},
        "estado": "detectado por regla",
        "version_motor": VERSION_MOTOR,
    }


def _es_snake_case(nombre: str) -> bool:
    """Acepta _privada y __dunder__: se quitan los guiones bajos de los extremos."""
    nucleo = nombre.strip("_")
    return nucleo == "" or _SNAKE.fullmatch(nucleo) is not None


def _revisar(ruta: str, arbol: ast.AST) -> list[dict]:
    hallazgos = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.FunctionDef | ast.AsyncFunctionDef):
            if not _es_snake_case(nodo.name):
                mensaje = f"La función {nodo.name} no está en snake_case"
                hallazgos.append(_hallazgo(ruta, nodo.lineno, "nombres-snake-case", mensaje))
            if not nodo.name.startswith("_") and ast.get_docstring(nodo) is None:
                mensaje = f"La función {nodo.name} no tiene docstring"
                hallazgos.append(_hallazgo(ruta, nodo.lineno, "docstring-funcion", mensaje))
        elif isinstance(nodo, ast.ExceptHandler) and nodo.type is None:
            mensaje = "El bloque except no indica qué error captura"
            hallazgos.append(_hallazgo(ruta, nodo.lineno, "except-sin-tipo", mensaje))
    return hallazgos


def analizar(archivos: list[dict]) -> list[dict]:
    """Recibe [{ruta, contenido}] y devuelve hallazgos. Si un archivo no se puede leer, se omite."""
    hallazgos = []
    for archivo in archivos:
        try:
            arbol = ast.parse(archivo["contenido"])
        except (SyntaxError, ValueError):
            continue
        hallazgos.extend(_revisar(archivo["ruta"], arbol))
    return hallazgos
