import ast
import re
import math
import hashlib
import json
import logging
import os
import subprocess
import sys
from typing import TypedDict

registro_log = logging.getLogger(__name__)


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
    "regla propia eval-dato-externo", "regla propia exec-dato-externo",
    "regla propia eval-valor-fijo",
    "regla propia os-system-dato-externo", "regla propia subprocess-shell-dato-externo",
    "regla propia sql-armado-execute",
    "regla propia llave-aws", "regla propia token-github",
    "regla propia password-literal", "regla propia cadena-al-azar",
    "regla propia pickle-dato-externo", "regla propia yaml-load-sin-loader",
    "regla propia hash-debil-contrasena", "regla propia random-para-token",
    "regla propia dependencia-vulnerable",
    "regla propia concatenacion-en-bucle", "regla propia append-a-comprension",
    "regla propia range-len", "regla propia in-lista-en-bucle",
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
    arboles = _Arboles()
    for archivo in archivos:
        ruta_norm = archivo["ruta"].replace("\\", "/").lower()
        if not ruta_norm.endswith(".py"):
            arboles[archivo["ruta"]] = None
            continue
        try:
            arboles[archivo["ruta"]] = ast.parse(archivo["contenido"])
        except (SyntaxError, RecursionError, ValueError, MemoryError):
            # S042-P2 (H7): código patológico (una expresión con miles de términos, bytes nulos)
            # se trata igual que un error de sintaxis: ese archivo no se analiza con el árbol y
            # los demás siguen. Antes un RecursionError tumbaba el análisis completo con un 500.
            arboles[archivo["ruta"]] = None

    for archivo in archivos:
        ruta = archivo["ruta"]
        contenido = archivo["contenido"]
        nombre_base = ruta.replace("\\", "/").rsplit("/", 1)[-1].lower()

        if nombre_base == "requirements.txt":
            hallazgos.extend(_analizar_dependencias(ruta, contenido))
            continue

        if not nombre_base.endswith(".py"):
            continue

        hallazgos.extend(_analizar_ruff(ruta, contenido, version_ruff))
        try:
            hallazgos.extend(_analizar_con_arbol(ruta, contenido, arboles))
        except RecursionError:
            # S042-P2 (H7): hay árboles que `ast.parse` sí lee pero que desbordan la pila de las
            # reglas que los recorren (~1000 niveles). Ese archivo queda como uno que no se pudo
            # leer: se descarta su árbol y se repite el paso sin él.
            arboles[ruta] = None
            arboles.nombres_usados = None  # el árbol descartado ya no cuenta como «uso»
            hallazgos.extend(_analizar_con_arbol(ruta, contenido, arboles))

    return _numerar_ids(hallazgos)


def _id_hallazgo(archivo: str, linea: int, regla: str, ordinal: int) -> str:
    """Identificador corto de un hallazgo: `h-` y 20 dígitos hexadecimales de un sha1.

    S042-P2.1: antes era `h-{ruta}-{linea}-{regla}` recortado a 100 caracteres. Con una ruta larga
    (las de un repositorio bajado de GitHub pasan fácil de 98) el recorte se comía la línea y la
    regla: todos los hallazgos del archivo quedaban con el MISMO id, la base rechazaba el lote y
    el análisis se guardaba sin hallazgos. El resumen usa la ruta completa, la línea, la regla y
    el ordinal; mide 22 caracteres sin importar la ruta. Nadie debe interpretar su contenido.
    """
    datos = "\x00".join((archivo, str(linea), regla, str(ordinal)))
    return "h-" + hashlib.sha1(datos.encode("utf-8"), usedforsecurity=False).hexdigest()[:20]


def _numerar_ids(hallazgos: list[Hallazgo]) -> list[Hallazgo]:
    """Pone el id definitivo: único dentro del análisis y el mismo entre corridas.

    El ordinal cuenta los hallazgos con el mismo (archivo, línea, regla) en el orden en que salen
    (dos `eval` en una línea son 0 y 1). El motor es determinista, así que el mismo proyecto da
    los mismos ids.
    """
    vistos: dict[tuple[str, int, str], int] = {}
    for h in hallazgos:
        trio = (h["archivo"], h["linea"], h["regla"])
        ordinal = vistos.get(trio, 0)
        vistos[trio] = ordinal + 1
        h["id"] = _id_hallazgo(h["archivo"], h["linea"], h["regla"], ordinal)
    return hallazgos


class _Arboles(dict):
    """Los árboles del proyecto (ruta → árbol o None) y lo que se calcula una sola vez sobre ellos."""

    nombres_usados: set[str] | None = None


def _nombres_usados(arboles: dict) -> set[str]:
    """Nombres llamados o leídos como atributo en TODO el proyecto.

    S042-P2 (H4): antes se recalculaba por cada archivo (cuadrático: 18,6 de 24,2 s en un
    proyecto de 67 archivos). Con `_Arboles` se calcula una vez por análisis; con un `dict`
    cualquiera se calcula en el momento, como siempre.
    """
    guardados = getattr(arboles, "nombres_usados", None)
    if guardados is not None:
        return guardados
    usados: set[str] = set()
    for otro_tree in arboles.values():
        if otro_tree is None:
            continue
        for nodo in ast.walk(otro_tree):
            if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name):
                usados.add(nodo.func.id)
            elif isinstance(nodo, ast.Attribute):
                usados.add(nodo.attr)
    if isinstance(arboles, _Arboles):
        arboles.nombres_usados = usados
    return usados


def _analizar_con_arbol(ruta: str, contenido: str, arboles: dict) -> list[Hallazgo]:
    """Las reglas que leen el árbol sintáctico de un archivo, en el orden de siempre."""
    propios: list[Hallazgo] = []
    propios.extend(_analizar_ast(ruta, contenido, arboles))
    propios.extend(_analizar_secretos(ruta, contenido, arboles))
    propios.extend(_analizar_seguridad(ruta, contenido, arboles))
    propios.extend(_analizar_optimizacion(ruta, contenido, arboles))
    return propios


def _analizar_ruff(ruta: str, contenido: str, version: str) -> list[Hallazgo]:
    """RF-07 a RF-09: ruff sobre el texto, sin escribir a disco."""
    try:
        result = subprocess.run(
            [
                *RUFF, "check", "--isolated", "--line-length", "99",
                "--output-format", "json",
                # S042-P2.1: pegado con «=» para que una ruta que empieza con «-» (`-x.py`) no se
                # lea como una opción de ruff.
                f"--stdin-filename={ruta}",
                "-",
                "--select", ",".join(r.split()[1] for r in REGLAS_EVALUADAS if r.startswith("ruff ")),
            ],
            input=contenido.encode(),
            capture_output=True,
            timeout=10,
        )
        # S042-P2.1: ruff sale con 0 (sin hallazgos) o 1 (con hallazgos). Cualquier otro código es
        # un error suyo; antes, con la salida vacía, se tomaba como «sin hallazgos» (verde falso).
        if result.returncode == 2:
            raise MotorNoDisponible("ruff terminó con el código 2")
        if result.returncode not in (0, 1):
            # Ni 0, ni 1, ni 2: el proceso de ruff se cayó con ESTE archivo (pasa con expresiones
            # de miles de términos, que le desbordan la pila). Igual que en S042-P2 (H7), el
            # archivo queda como uno que no se pudo leer y el resto del proyecto se analiza.
            registro_log.warning(
                "ruff se cayó (código %s) con un archivo de %d bytes; queda sin hallazgos de ruff",
                result.returncode, len(contenido),
            )
            return []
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
            "id": _id_hallazgo(ruta, fila, f"ruff {regla}", 0),  # provisional: ver _numerar_ids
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
                    if not objetivo.id.isupper() and not any(
                        s in objetivo.id.lower()
                        for s in ("password", "passwd", "secret", "token", "clave", "llave")
                    ):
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
        "id": _id_hallazgo(ruta, linea, f"regla propia {regla}", 0),  # provisional: ver _numerar_ids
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


def _es_archivo_o_funcion_de_prueba(ruta: str, nombre_funcion: str = "") -> bool:
    """Identifica si una ruta o función corresponde a pruebas de pytest/unittest (PA-036.5)."""
    ruta_norm = ruta.replace("\\", "/").lower()
    nombre_archivo = ruta_norm.rsplit("/", 1)[-1]
    es_archivo_test = (
        "tests/" in ruta_norm
        or ruta_norm.startswith("tests/")
        or "/tests/" in ruta_norm
        or nombre_archivo.startswith("test_")
        or nombre_archivo.endswith("_test.py")
    )
    if es_archivo_test:
        return True
    if nombre_funcion and nombre_funcion.startswith("test_"):
        return True
    return False


def _funciones_sin_uso(ruta: str, tree: ast.AST, arboles: dict) -> list[Hallazgo]:
    """Funciones definidas en este archivo que nadie llama en TODO el proyecto."""
    if _es_archivo_o_funcion_de_prueba(ruta):
        return []

    hallazgos = []
    definidas = {}

    for nodo in ast.walk(tree):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if (
                not nodo.name.startswith("_")
                and nodo.name not in ("analizar", "main")
                and not _es_archivo_o_funcion_de_prueba(ruta, nodo.name)
            ):
                definidas[nodo.name] = nodo.lineno

    llamadas = _nombres_usados(arboles)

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
    """RF-13, RF-14 y RF-16: sobre el árbol sintáctico, sin ejecutar nada."""
    tree = arboles.get(ruta)
    if tree is None:
        return []

    encontrados = {}
    for ambito, base in _ambitos_seguridad(tree):
        tainted = _asignados_desde_externo(ambito, base)
        for nodo in ast.walk(ambito):
            for linea, regla, rf, severidad, mensaje in _hallazgos_seguridad(nodo, tainted):
                clave = (linea, regla)
                if clave not in encontrados:
                    h = _crear_hallazgo(ruta, linea, regla, rf, severidad, mensaje)
                    h["eje"] = "seguridad"
                    encontrados[clave] = h
    return list(encontrados.values())


def _ambitos_seguridad(tree):
    yield tree, set()
    for nodo in ast.walk(tree):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            params = {a.arg for a in nodo.args.args + nodo.args.kwonlyargs}
            yield nodo, params


def _es_externo(nodo, tainted):
    """True si el valor viene de afuera: input(), sys.argv, request o una variable marcada."""
    if isinstance(nodo, ast.Call):
        if isinstance(nodo.func, ast.Name):
            if nodo.func.id == "input":
                return True
            if nodo.func.id == "compile" and nodo.args:
                return _es_externo(nodo.args[0], tainted)
            return False
        if isinstance(nodo.func, ast.Attribute):
            return _es_externo(nodo.func, tainted)
        return False
    if isinstance(nodo, ast.Name):
        return nodo.id in tainted or nodo.id == "request"
    if isinstance(nodo, ast.Subscript):
        return _es_externo(nodo.value, tainted)
    if isinstance(nodo, ast.Attribute):
        if isinstance(nodo.value, ast.Name) and nodo.value.id == "sys" and nodo.attr == "argv":
            return True
        return _es_externo(nodo.value, tainted)
    if isinstance(nodo, ast.BinOp):
        return _es_externo(nodo.left, tainted) or _es_externo(nodo.right, tainted)
    if isinstance(nodo, ast.JoinedStr):
        return any(
            _es_externo(v.value, tainted)
            for v in nodo.values
            if isinstance(v, ast.FormattedValue)
        )
    return False

def _asignados_desde_externo(ambito, base):
    tainted = set(base)
    cambio = True
    while cambio:
        cambio = False
        for nodo in ast.walk(ambito):
            if isinstance(nodo, ast.Assign) and _es_externo(nodo.value, tainted):
                for objetivo in nodo.targets:
                    if isinstance(objetivo, ast.Name) and objetivo.id not in tainted:
                        tainted.add(objetivo.id)
                        cambio = True
    return tainted


def _arma_texto(nodo):
    if isinstance(nodo, ast.JoinedStr):
        return True
    if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, (ast.Add, ast.Mod)):
        return True
    return isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute) and nodo.func.attr == "format"


def _parece_contrasena(nodo):
    texto = ast.unparse(nodo).lower()
    return "pass" in texto or "contrase" in texto


def _hallazgos_seguridad(nodo, tainted):
    """Lista de (linea, regla, rf, severidad, mensaje) para un nodo, o [] si no aplica."""
    if isinstance(nodo, ast.FunctionDef) and "token" in nodo.name.lower():
        # RF-16: random dentro de una función que genera un token (ej. generar_token)
        for sub in ast.walk(nodo):
            if (
                isinstance(sub, ast.Call)
                and isinstance(sub.func, ast.Attribute)
                and isinstance(sub.func.value, ast.Name)
                and sub.func.value.id == "random"
            ):
                return [(sub.lineno, "random-para-token", "RF-16", "alta",
                         "random no sirve para generar tokens")]
        return []

    if isinstance(nodo, ast.Assign) and isinstance(nodo.value, ast.Call):
        f = nodo.value.func
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "random":
            for objetivo in nodo.targets:
                if isinstance(objetivo, ast.Name) and "token" in objetivo.id.lower():
                    return [(nodo.lineno, "random-para-token", "RF-16", "alta",
                             "random no sirve para generar tokens")]
        return []

    if not isinstance(nodo, ast.Call):
        return []

    f = nodo.func
    args = nodo.args
    kw = {k.arg: k.value for k in nodo.keywords}
    if isinstance(f, ast.Name) and f.id in ("eval", "exec") and args:
        if _es_externo(args[0], tainted):
            return [(nodo.lineno, f"{f.id}-dato-externo", "RF-13", "crítica",
                     f"{f.id}() recibe un dato de afuera")]
        if f.id == "eval" and isinstance(args[0], ast.Constant) and isinstance(args[0].value, str):
            return [(nodo.lineno, "eval-valor-fijo", "RF-13", "baja",
                     "eval() sobre un valor fijo")]
    if not isinstance(f, ast.Attribute):
        return []

    base = f.value.id if isinstance(f.value, ast.Name) else ""
    if base == "os" and f.attr == "system" and args and _es_externo(args[0], tainted):
        return [(nodo.lineno, "os-system-dato-externo", "RF-13", "crítica",
                 "os.system() ejecuta un comando armado con un dato de afuera")]
    if base == "subprocess" and isinstance(kw.get("shell"), ast.Constant) and kw["shell"].value is True:
        if args and _es_externo(args[0], tainted):
            return [(nodo.lineno, "subprocess-shell-dato-externo", "RF-13", "crítica",
                     "subprocess con shell=True ejecuta un comando armado con un dato de afuera")]
    if f.attr == "execute" and args and _arma_texto(args[0]):
        return [(nodo.lineno, "sql-armado-execute", "RF-14", "crítica",
                 "consulta SQL armada con texto y pasada a execute")]
    if base == "pickle" and f.attr in ("load", "loads") and args and _es_externo(args[0], tainted):
        return [(nodo.lineno, "pickle-dato-externo", "RF-16", "alta",
                 "pickle carga datos de afuera")]
    if base == "yaml" and f.attr == "load" and "Loader" not in kw:
        return [(nodo.lineno, "yaml-load-sin-loader", "RF-16", "alta",
                 "yaml.load sin Loader seguro")]
    if base == "hashlib" and f.attr in ("md5", "sha1") and args and _parece_contrasena(args[0]):
        return [(nodo.lineno, "hash-debil-contrasena", "RF-16", "alta",
                 f"hashlib.{f.attr} para una contraseña")]
    return []


# --- SP5-A02 · Secretos en el código (RF-15) ---
_PATRONES_SECRETO = [
    ("llave-aws", re.compile(r"AKIA[0-9A-Z]{16}"), "llave de AWS"),
    ("token-github", re.compile(r"ghp_[A-Za-z0-9]{36}"), "token de GitHub"),
]
_NOMBRE_PASSWORD = ("pass", "contrase", "pwd")
_NOMBRE_LLAVE = ("key", "token", "secret", "clave", "llave", "api")
_CANDIDATO_AL_AZAR = re.compile(r"[A-Za-z0-9+/=_-]{20,}")


def _enmascarar(valor: str) -> str:
    """Muestra solo el inicio y el final del valor: ghp_****…f3."""
    if len(valor) <= 8:
        return "****"
    return valor[:4] + "****…" + valor[-2:]


def _entropia(texto: str) -> float:
    conteo = {}
    for c in texto:
        conteo[c] = conteo.get(c, 0) + 1
    total = len(texto)
    return -sum((n / total) * math.log2(n / total) for n in conteo.values())


def _umbral_entropia() -> float:
    try:
        return float(os.getenv("UMBRAL_ENTROPIA", "4.0"))
    except ValueError:
        return 4.0


def _analizar_secretos(ruta: str, contenido: str, arboles: dict) -> list[Hallazgo]:
    """RF-15: secretos por patrón y por entropía, sin ejecutar nada."""
    tree = arboles.get(ruta)
    if tree is None:
        return []

    encontrados = {}

    def agregar(linea, regla, mensaje):
        clave = (linea, regla)
        if clave not in encontrados:
            h = _crear_hallazgo(ruta, linea, regla, "RF-15", "alta", mensaje)
            h["eje"] = "seguridad"
            encontrados[clave] = h

    for nodo in ast.walk(tree):
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
            for regla, patron, nombre in _PATRONES_SECRETO:
                for m in patron.finditer(nodo.value):
                    agregar(nodo.lineno, regla, f"posible {nombre}: {_enmascarar(m.group(0))}")

        if (
            isinstance(nodo, ast.Assign)
            and isinstance(nodo.value, ast.Constant)
            and isinstance(nodo.value.value, str)
            and nodo.value.value
        ):
            valor = nodo.value.value
            for objetivo in nodo.targets:
                if not isinstance(objetivo, ast.Name):
                    continue
                nombre_var = objetivo.id.lower()
                if any(p in nombre_var for p in _NOMBRE_PASSWORD):
                    agregar(nodo.lineno, "password-literal",
                            f"contraseña escrita en el código: {_enmascarar(valor)}")
                elif (
                    any(p in nombre_var for p in _NOMBRE_LLAVE)
                    and _CANDIDATO_AL_AZAR.fullmatch(valor)
                    and _entropia(valor) >= _umbral_entropia()
                ):
                    agregar(nodo.lineno, "cadena-al-azar",
                            f"cadena de alta entropía asignada a {objetivo.id}: {_enmascarar(valor)}")
    return list(encontrados.values())


# --- SP10-A01.4 · Dependencias con vulnerabilidades conocidas (RF-17) ---
_DEPENDENCIAS_VULNERABLES: dict[str, list[tuple[tuple[str, ...], str, str, str]]] = {
    "pyyaml": [
        (
            ("3.12", "3.13", "5.1", "5.1.1", "5.1.2", "5.2", "5.3", "5.3.1"),
            "CVE-2020-14343",
            "GHSA-8q59-q68h-6hv4",
            "crítica",
        ),
    ],
    "urllib3": [
        (
            ("1.24", "1.24.1", "1.24.2", "1.25", "1.25.1", "1.25.2", "1.25.3", "1.25.8", "1.26.4"),
            "CVE-2021-33503",
            "GHSA-q2q7-5pp4-w6pg",
            "alta",
        ),
    ],
    "requests": [
        (
            ("2.19.0", "2.19.1", "2.20.0", "2.25.0", "2.28.0", "2.30.0"),
            "CVE-2023-32681",
            "GHSA-j8r2-6x86-q33q",
            "media",
        ),
    ],
    "jinja2": [
        (
            ("2.10", "2.10.1", "2.11.0", "2.11.1", "2.11.2"),
            "CVE-2020-28493",
            "GHSA-g3rq-g295-4j3m",
            "media",
        ),
    ],
    "flask": [
        (
            ("0.12", "0.12.1", "0.12.2", "1.0", "2.2.0", "2.2.4"),
            "CVE-2023-30861",
            "GHSA-m2qf-hxjv-5gpq",
            "alta",
        ),
    ],
    "django": [
        (
            ("2.2", "2.2.1", "3.0", "3.1", "3.2.18"),
            "CVE-2023-31047",
            "GHSA-954w-2Fr3-9c2m",
            "alta",
        ),
    ],
    "cryptography": [
        (
            ("3.3.2", "38.0.0", "39.0.0"),
            "CVE-2023-23931",
            "GHSA-w7pp-m8wf-vj6r",
            "alta",
        ),
    ],
    "pillow": [
        (
            ("8.0.0", "8.1.0", "9.0.0", "9.4.0"),
            "CVE-2023-44271",
            "GHSA-j7hp-h8jx-5ppr",
            "alta",
        ),
    ],
}

_RE_DEPENDENCIA = re.compile(r"^\s*([A-Za-z0-9_.\-]+)\s*(?:\[[^\]]*\])?\s*==\s*([A-Za-z0-9_.\-]+)")


def _analizar_dependencias(ruta: str, contenido: str) -> list[Hallazgo]:
    """RF-17: detecta dependencias con vulnerabilidades conocidas en requirements.txt."""
    hallazgos: list[Hallazgo] = []
    for num_linea, linea in enumerate(contenido.splitlines(), start=1):
        limpia = linea.split("#", 1)[0].strip()
        if not limpia:
            continue
        m = _RE_DEPENDENCIA.match(limpia)
        if not m:
            continue
        paquete_orig, version = m.group(1), m.group(2)
        paquete_norm = paquete_orig.lower().replace("_", "-")
        avisos = _DEPENDENCIAS_VULNERABLES.get(paquete_norm, [])
        for versiones_vuln, cve, ghsa, severidad in avisos:
            if version in versiones_vuln:
                h = _crear_hallazgo(
                    ruta,
                    num_linea,
                    "dependencia-vulnerable",
                    "RF-17",
                    severidad,
                    f"Dependencia vulnerable {paquete_orig}=={version} ({cve} / {ghsa})",
                )
                h["eje"] = "seguridad"
                hallazgos.append(h)
                break
    return hallazgos


# --- SP7-A01 · Detección de patrones ineficientes (RF-18) ---
def _tipos_iniciales(tree):
    tipos = {}
    for nodo in ast.walk(tree):
        if not isinstance(nodo, ast.Assign):
            continue
        for objetivo in nodo.targets:
            if not isinstance(objetivo, ast.Name):
                continue
            v = nodo.value
            if isinstance(v, ast.List):
                tipos[objetivo.id] = "lista_vacia" if not v.elts else "lista"
            elif isinstance(v, ast.Constant) and isinstance(v.value, str):
                tipos[objetivo.id] = "texto"
    return tipos


_ANOTACION_HASH = {"set", "frozenset", "dict", "Set", "FrozenSet", "Dict", "AbstractSet",
                   "MutableSet", "Mapping", "MutableMapping", "Counter", "defaultdict", "OrderedDict"}


def _anotacion_es_hash(anotacion):
    """True si la anotación dice set, frozenset o dict (también typing.X, X[...], X | None, "X")."""
    if anotacion is None:
        return False
    if isinstance(anotacion, ast.Constant) and isinstance(anotacion.value, str):
        try:
            anotacion = ast.parse(anotacion.value, mode="eval").body
        except SyntaxError:
            return False
    if isinstance(anotacion, ast.BinOp) and isinstance(anotacion.op, ast.BitOr):
        return _anotacion_es_hash(anotacion.left) or _anotacion_es_hash(anotacion.right)
    if isinstance(anotacion, ast.Subscript):
        base = anotacion.value
        nombre = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", None)
        if nombre in ("Optional", "Union"):
            partes = anotacion.slice.elts if isinstance(anotacion.slice, ast.Tuple) else [anotacion.slice]
            return any(_anotacion_es_hash(parte) for parte in partes)
        return _anotacion_es_hash(base)
    if isinstance(anotacion, ast.Attribute):
        return anotacion.attr in _ANOTACION_HASH
    return isinstance(anotacion, ast.Name) and anotacion.id in _ANOTACION_HASH


def _nodos_de_la_funcion(funcion):
    """Nodos del cuerpo de una función sin entrar a funciones, lambdas ni clases anidadas."""
    pendientes = list(funcion.body)
    while pendientes:
        nodo = pendientes.pop()
        yield nodo
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        pendientes.extend(ast.iter_child_nodes(nodo))


def _parametros_sin_hash(funcion):
    """Parámetros que pueden ser una lista: sin anotación de set/frozenset/dict y sin reasignar."""
    a = funcion.args
    candidatos = {arg.arg for arg in (*a.posonlyargs, *a.args, *a.kwonlyargs)
                  if not _anotacion_es_hash(arg.annotation)}
    candidatos -= {"self", "cls"}
    for nodo in _nodos_de_la_funcion(funcion):
        if isinstance(nodo, ast.Name) and isinstance(nodo.ctx, ast.Store):
            candidatos.discard(nodo.id)
    return candidatos


def _analizar_optimizacion(ruta, contenido, arboles):
    """RF-18: patrones que funcionan pero hacen trabajo de mas (sin ejecutar nada)."""
    tree = arboles.get(ruta)
    if tree is None:
        return []
    tipos = _tipos_iniciales(tree)
    encontrados = {}

    def agregar(linea, regla, mensaje):
        clave = (linea, regla)
        if clave not in encontrados:
            h = _crear_hallazgo(ruta, linea, regla, "RF-18", "baja", mensaje)
            h["eje"] = "optimizacion"
            encontrados[clave] = h

    for bucle in ast.walk(tree):
        if not isinstance(bucle, (ast.For, ast.While)):
            continue
        for sub in ast.walk(bucle):
            if (isinstance(sub, ast.AugAssign) and isinstance(sub.op, ast.Add)
                    and isinstance(sub.target, ast.Name)
                    and tipos.get(sub.target.id) == "texto"):
                agregar(sub.lineno, "concatenacion-en-bucle",
                        f"'{sub.target.id}' crece con += dentro de un bucle; "
                        f"junta una lista con ''.join")
            if (isinstance(sub, ast.Compare) and len(sub.ops) == 1
                    and isinstance(sub.ops[0], ast.In)
                    and isinstance(sub.comparators[0], ast.Name)
                    and tipos.get(sub.comparators[0].id) in ("lista", "lista_vacia")):
                agregar(sub.lineno, "in-lista-en-bucle",
                        f"'{sub.comparators[0].id}' es una lista: in la recorre entera en cada vuelta; usa un set")
        if (isinstance(bucle, ast.For) and isinstance(bucle.iter, ast.Call)
                and isinstance(bucle.iter.func, ast.Name) and bucle.iter.func.id == "range"
                and len(bucle.iter.args) == 1
                and isinstance(bucle.iter.args[0], ast.Call)
                and isinstance(bucle.iter.args[0].func, ast.Name)
                and bucle.iter.args[0].func.id == "len"
                and len(bucle.iter.args[0].args) == 1
                and isinstance(bucle.iter.args[0].args[0], ast.Name)
                and isinstance(bucle.target, ast.Name)):
            seq = bucle.iter.args[0].args[0].id
            indice = bucle.target.id
            usa_como_indice = any(
                isinstance(s, ast.Subscript) and isinstance(s.value, ast.Name)
                and s.value.id == seq and isinstance(s.slice, ast.Name)
                and s.slice.id == indice
                for s in ast.walk(bucle))
            if usa_como_indice:
                agregar(bucle.lineno, "range-len",
                        f"'{indice}' recorre range(len({seq})) solo para leer {seq}[{indice}]; recorre {seq} directamente")
            else:
                # SP7-A01.3: también sin seq[indice]; la clave (línea, regla) deja uno solo.
                agregar(bucle.lineno, "range-len",
                        f"'{indice}' recorre range(len({seq})); recorre {seq} directamente "
                        f"o usa enumerate({seq}) si necesitas la posición")
        if isinstance(bucle, ast.For) and len(bucle.body) == 1:
            st = bucle.body[0]
            if (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call)
                    and isinstance(st.value.func, ast.Attribute)
                    and st.value.func.attr == "append"
                    and isinstance(st.value.func.value, ast.Name)
                    and tipos.get(st.value.func.value.id) == "lista_vacia"
                    and len(st.value.args) == 1 and not st.value.keywords):
                agregar(st.lineno, "append-a-comprension",
                        f"llenar '{st.value.func.value.id}' con append en un bucle "
                        f"simple; usa una comprension de listas")
    # SP7-A01.3: `x in <parámetro>` en un bucle, si el parámetro no está anotado como set/dict.
    for funcion in ast.walk(tree):
        if not isinstance(funcion, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        parametros = _parametros_sin_hash(funcion)
        if not parametros:
            continue
        for bucle in _nodos_de_la_funcion(funcion):
            if not isinstance(bucle, (ast.For, ast.While)):
                continue
            for sub in ast.walk(bucle):
                if (isinstance(sub, ast.Compare) and len(sub.ops) == 1
                        and isinstance(sub.ops[0], ast.In)
                        and isinstance(sub.comparators[0], ast.Name)
                        and sub.comparators[0].id in parametros):
                    nombre = sub.comparators[0].id
                    agregar(sub.lineno, "in-lista-en-bucle",
                            f"'{nombre}' es un parámetro sin anotación de set: si es una lista, in la "
                            f"recorre entera en cada vuelta; conviértela a set una vez antes del bucle")
    return list(encontrados.values())
