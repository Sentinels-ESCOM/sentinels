"""SP8-A06.1: las recomendaciones del modelo real sobre el conjunto de validación (SP7-A23).

Para las 10 funciones de `api/tests/corpus/validacion/` (Mariana Flores López, SP7-A23) llama al
MISMO servicio de alternativas que la ruta (`AlternativesService.propose_alternatives`,
`api/app/ia/service_alternativas.py`), sin HTTP, sin Supabase y sin el candado de la cuota, con el
verificador de las tres revisiones y el validador tal cual. Guarda por función: id, eje, hallazgo,
alternativas (diff), sus tres revisiones, su validación, la recomendada (ADR-0011) o «ninguna
recomendable», modelo, versión, tokens de entrada y salida y tiempo; y un resumen por eje.

Cómo se arma la entrada, igual que la ruta (`api/app/rutas/alternativas.py:125-157`):
- Archivos del proyecto: `original.py` y, si existe, `test_original.py` de la carpeta.
- Hallazgo: si el motor local (`app.motor.analizar`) detecta el problema sembrado (f02, f03, f04;
  `REGLA_DEL_MOTOR`), se usa ese hallazgo (regla y línea del motor). Si no lo detecta, se usa el
  hallazgo que declara el conjunto (`esperado.json` → `hallazgo`) en la línea del primer `def`; en
  ese caso la revisión `regla_resuelta` no puede confirmarse («no hay qué resolver»). Se anota en
  `hallazgo.origen` y `hallazgo.motor_detecta`.
- Solo la función afectada viaja al modelo (`extraer_funcion_afectada`, RN-10).

Uso, desde la raíz del repo (Python 3.12 con `api/requirements.txt`):

    python herramientas/sp08/medir_recomendaciones.py --salida-json <ruta>.json --tope 15 --sha <SHA>
    python herramientas/sp08/medir_recomendaciones.py --salida-json <ruta>.json --funciones f05 f06 --tope 5
    python herramientas/sp08/medir_recomendaciones.py --combinar a.json b.json --salida-md docs/insumos/sprint-08/martinez-recomendaciones-s8.md
    python herramientas/sp08/medir_recomendaciones.py --ensayo --salida-json <ruta fuera del repo>.json

Reglas que impone:
- La llave se lee del entorno o de `api/.env` (o de `--env`) y solo vive en el entorno de este
  proceso. No se imprime ni se escribe: toda la salida pasa por `limpiar`.
- Sin `--ensayo` exige un proveedor real (no el simulado) y una llave; si falta, código 2 sin llamar.
- Tope duro: a lo más `--tope` llamadas al modelo (15 por omisión) y ningún reintento. Al llegar al
  tope, o si el proveedor falla (429, 5xx, red, tiempo), se anota y la corrida se detiene.
- Con el entorno aislado apagado la validación sale «no se pudo validar» con su motivo y así se
  guarda; nunca cuenta como «conserva» (A06.2 y A06.3 esperan el Docker de Sergio).
- No ejecuta el código del conjunto: el motor y el verificador son estáticos; el validador solo
  ejecuta dentro del entorno aislado y solo si SANDBOX_ENABLED vale «true».
"""

import argparse
import asyncio
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
API = RAIZ / "api"
CORPUS = API / "tests" / "corpus" / "validacion"
TOPE_POR_OMISION = 15
MARCA_ENSAYO = "ENSAYO CON EL SIMULADO — no es medición"
NAMESPACE = uuid.UUID("5b1f0a52-7c1e-4f3a-9d8e-a06100000000")
EJES = ("buenas prácticas", "seguridad", "optimización")
NINGUNA = "ninguna recomendable"

# Las tres validaciones posibles (app/ia/validador_alternativa.py). Se escriben aquí a mano para que
# el resumen no dependa de la constante bajo prueba.
CONSERVA = "conserva"
ROMPE = "rompe"
NO_VALIDADO = "no se pudo validar"

# Funciones donde el motor sí detecta el problema sembrado (medido el 11-nov con el motor 0.1.0).
REGLA_DEL_MOTOR = {
    "f02": "regla propia concatenacion-en-bucle",
    "f03": "regla propia range-len",
    "f04": "regla propia in-lista-en-bucle",
}

# Formatos de llave vigentes: Google (`AIza…` y el nuevo `AQ.…`, S029) y Anthropic (`sk-ant-…`).
# Partidos para que una búsqueda de llaves en el repo no encuentre estos patrones como llaves.
_PATRON_LLAVE = re.compile(
    "(?:" + "AI" "za" + r"[0-9A-Za-z_\-]{20,}" + "|" + "AQ" r"\." + r"[0-9A-Za-z_\-]{20,}" + "|"
    + "sk-" "ant-" + r"[0-9A-Za-z_\-]{10,})"
)


def cargar_env(ruta: Path) -> list[str]:
    """Lee `KEY=VALOR` de `ruta` y llena solo lo que falta en el entorno. Devuelve los nombres."""
    nombres: list[str] = []
    if not ruta.is_file():
        return nombres
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        nombre, valor = linea.split("=", 1)
        nombre = nombre.strip().removeprefix("export ").strip()
        valor = valor.strip().strip('"').strip("'")
        if (nombre.startswith("LLM_") or nombre == "ANTHROPIC_API_KEY") and nombre not in os.environ:
            os.environ[nombre] = valor
            nombres.append(nombre)
    return nombres


def limpiar(texto: str) -> str:
    """Quita las llaves del entorno (si aparecen) y cualquier cosa con forma de llave."""
    for variable in ("LLM_API_KEY", "ANTHROPIC_API_KEY"):
        llave = os.environ.get(variable, "")
        if len(llave) >= 8:
            texto = texto.replace(llave, "[llave]")
    return _PATRON_LLAVE.sub("[llave]", texto)


def contiene_llave(texto: str) -> bool:
    """El detector: ¿hay en `texto` la llave del entorno o algo con forma de llave?"""
    for variable in ("LLM_API_KEY", "ANTHROPIC_API_KEY"):
        llave = os.environ.get(variable, "")
        if len(llave) >= 8 and llave in texto:
            return True
    return bool(_PATRON_LLAVE.search(texto))


def _corto(texto: str, n: int = 300) -> str:
    return limpiar(texto)[:n]


class TopeDeLlamadas(RuntimeError):
    """Se pidió una llamada más allá del tope de la corrida."""


class ProveedorContado:
    """Envuelve al proveedor: cuenta las llamadas de toda la corrida y corta en el tope."""

    def __init__(self, proveedor: Any, tope: int) -> None:
        self._proveedor = proveedor
        self.tope = tope
        self.llamadas = 0

    def __getattr__(self, nombre: str) -> Any:
        return getattr(self._proveedor, nombre)

    async def generate_alternatives(self, request: Any, max_output_tokens: int) -> Any:
        if self.llamadas >= self.tope:
            raise TopeDeLlamadas(f"tope de {self.tope} llamadas alcanzado; no se llama otra vez")
        self.llamadas += 1
        return await self._proveedor.generate_alternatives(request, max_output_tokens=max_output_tokens)


def leer_ejes(leeme: Path) -> dict[str, str]:
    """`fNN` → eje, leído de las secciones del LEEME del conjunto (por contenido, no por nombre)."""
    ejes: dict[str, str] = {}
    actual: str | None = None
    for linea in leeme.read_text(encoding="utf-8").splitlines():
        titulo = linea.strip().strip("*").strip().lower()
        if linea.strip().startswith("**"):
            if titulo.startswith("seguridad"):
                actual = "seguridad"
            elif titulo.startswith("optimizaci"):
                actual = "optimización"
            elif titulo.startswith("buenas pr"):
                actual = "buenas prácticas"
            continue
        m = re.match(r"\s*\*\s+`(f\d{2})_", linea)
        if m and actual:
            ejes[m.group(1)] = actual
    return ejes


def localizar_conjunto(base: Path = CORPUS) -> list[Path]:
    """Las carpetas `fNN_*` con `original.py` y `esperado.json`. El llamador exige que sean 10."""
    return sorted(
        p for p in base.iterdir()
        if p.is_dir() and re.match(r"f\d{2}_", p.name)
        and (p / "original.py").is_file() and (p / "esperado.json").is_file()
    )


def preparar(carpeta: Path, ejes: dict[str, str]) -> dict[str, Any]:
    """Entrada del servicio para una función, sin red ni modelo."""
    from app.motor.analizar import analizar

    prefijo = carpeta.name[:3]
    original = (carpeta / "original.py").read_text(encoding="utf-8")
    esperado = json.loads((carpeta / "esperado.json").read_text(encoding="utf-8"))
    archivos = [{"ruta": "original.py", "contenido": original}]
    if (carpeta / "test_original.py").is_file():
        archivos.append({"ruta": "test_original.py", "contenido": (carpeta / "test_original.py").read_text(encoding="utf-8")})

    regla_motor = REGLA_DEL_MOTOR.get(prefijo)
    del_motor = None
    if regla_motor:
        del_motor = next(
            (h for h in analizar([{"ruta": "original.py", "contenido": original}]) if h["regla"] == regla_motor),
            None,
        )
    if del_motor is not None:
        hallazgo = {"regla": del_motor["regla"], "linea": del_motor["linea"], "severidad": del_motor["severidad"],
                    "origen": "motor", "motor_detecta": True}
    else:
        primera_def = next(
            (n for n, linea in enumerate(original.splitlines(), 1) if linea.lstrip().startswith("def ")), 1
        )
        hallazgo = {"regla": str(esperado.get("hallazgo", carpeta.name)), "linea": primera_def,
                    "severidad": "alta" if ejes.get(prefijo) == "seguridad" else "media",
                    "origen": "esperado.json del conjunto", "motor_detecta": False}
    hallazgo["id"] = str(uuid.uuid5(NAMESPACE, carpeta.name))
    hallazgo["archivo"] = "original.py"
    return {
        "id": carpeta.name,
        "eje": ejes.get(prefijo, "sin eje"),
        "esperado": {"correcta": esperado.get("con_correcta"), "saboteada": esperado.get("con_saboteada")},
        "archivos": archivos,
        "hallazgo": hallazgo,
    }


def _alternativa(a: dict[str, Any]) -> dict[str, Any]:
    validacion = a.get("validacion") or {}
    return {
        "id": a.get("id"),
        "diff": a.get("diff"),
        "lineas_cambiadas": a.get("lineas_cambiadas"),
        "revisiones": a.get("veredicto"),
        "validacion": {"estado": validacion.get("estado"), "motivo": validacion.get("motivo")},
        "recomendada": bool(a.get("recomendada")),
    }


async def correr(proveedor: ProveedorContado, entradas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from app.esquemas_s7 import AlternativasInvalida
    from app.ia.contracts import CorrectionRequest, extraer_funcion_afectada
    from app.ia.provider import ProviderUnavailableError
    from app.ia.service_alternativas import AlternativesService

    servicio = AlternativesService(proveedor)
    resultados: list[dict[str, Any]] = []
    detenido: str | None = None
    for entrada in entradas:
        h = entrada["hallazgo"]
        fila: dict[str, Any] = {
            "id": entrada["id"], "eje": entrada["eje"], "esperado": entrada["esperado"],
            "hallazgo": {k: h[k] for k in ("regla", "linea", "severidad", "origen", "motor_detecta")},
        }
        resultados.append(fila)
        if detenido:
            fila["error"] = f"no se corrió: la corrida se detuvo antes ({detenido})"
            continue
        contenido = entrada["archivos"][0]["contenido"]
        funcion, inicio_f, fin_f = extraer_funcion_afectada(contenido, h["linea"])
        solicitud = CorrectionRequest(
            finding_id=h["id"], file_path=h["archivo"], line=h["linea"], rule=h["regla"],
            severity=h["severidad"], function_code=funcion, file_content=contenido,
            function_start_line=inicio_f, function_end_line=fin_f,
        )
        hallazgo_motor = {k: h[k] for k in ("id", "archivo", "linea", "regla", "severidad")}
        llamadas_antes = proveedor.llamadas
        inicio = time.perf_counter()
        try:
            outcome = await servicio.propose_alternatives(solicitud, entrada["archivos"], hallazgo_motor)
        except (ProviderUnavailableError, TimeoutError, TopeDeLlamadas) as error:
            fila["error"] = f"{type(error).__name__}: {_corto(str(error))}"
            detenido = type(error).__name__
        except AlternativasInvalida as error:
            fila["error"] = f"respuesta fuera del contrato: {len(error.motivos)} motivo(s)"
        except Exception as error:  # cualquier otra: se anota y se sigue (no se reintenta)
            fila["error"] = f"sin respuesta válida: {type(error).__name__}: {_corto(str(error))}"
        else:
            r = outcome.respuesta
            alternativas = [_alternativa(a) for a in r.get("alternativas", [])]
            fila["alternativas"] = alternativas
            fila["recomendada"] = next((a["id"] for a in alternativas if a["recomendada"]), NINGUNA)
            fila["razon_una_sola"] = r.get("razon_una_sola")
            fila["modelo"] = r.get("modelo")
            fila["version"] = r.get("version")
            tokens = r.get("tokens") or {}
            fila["tokens"] = {"entrada": tokens.get("promptTokenCount"), "salida": tokens.get("candidatesTokenCount")}
        fila["segundos"] = round(time.perf_counter() - inicio, 1)
        fila["llamadas"] = proveedor.llamadas - llamadas_antes
    return resultados


def resumen_por_eje(resultados: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    """Por eje: funciones, con respuesta, alternativas, cuántas cumplen las 3 revisiones, cuántas
    conservan / rompen / no se pudieron validar, y funciones con recomendada. «No se pudo validar»
    nunca entra en «conservan»: se cuenta solo con el estado exacto."""
    resumen: dict[str, dict[str, int]] = {}
    for eje in (*EJES, "total"):
        resumen[eje] = {"funciones": 0, "con_respuesta": 0, "alternativas": 0, "cumplen_3_revisiones": 0,
                        "conservan": 0, "rompen": 0, "no_validadas": 0, "con_recomendada": 0}
    for f in resultados:
        for eje in (f["eje"], "total"):
            if eje not in resumen:
                continue
            s = resumen[eje]
            s["funciones"] += 1
            if "alternativas" not in f:
                continue
            s["con_respuesta"] += 1
            for a in f["alternativas"]:
                s["alternativas"] += 1
                if (a.get("revisiones") or {}).get("cumple") is True:
                    s["cumplen_3_revisiones"] += 1
                estado = (a.get("validacion") or {}).get("estado")
                if estado == CONSERVA:
                    s["conservan"] += 1
                elif estado == ROMPE:
                    s["rompen"] += 1
                else:
                    s["no_validadas"] += 1
            if f.get("recomendada") not in (None, NINGUNA):
                s["con_recomendada"] += 1
    return resumen


def construir_corrida(resultados: list[dict[str, Any]], *, etiqueta: str, sha: str, proveedor: Any,
                      llamadas: int, tope: int, ensayo: bool, inicio: str, fin: str) -> dict[str, Any]:
    return {
        "marca": MARCA_ENSAYO if ensayo else None,
        "etiqueta": etiqueta, "sha": sha, "ensayo": ensayo,
        "proveedor": getattr(proveedor, "name", "?"), "modelo": getattr(proveedor, "model", "?"),
        "entorno_aislado": os.environ.get("SANDBOX_ENABLED", "false").strip().lower() == "true",
        "llamadas": llamadas, "tope": tope, "inicio": inicio, "fin": fin,
        "tokens": {
            "entrada": sum((f.get("tokens") or {}).get("entrada") or 0 for f in resultados),
            "salida": sum((f.get("tokens") or {}).get("salida") or 0 for f in resultados),
        },
        "funciones": resultados,
        "resumen_por_eje": resumen_por_eje(resultados),
    }


def serializar(corrida: dict[str, Any]) -> str:
    """El .json de la corrida, ya limpio de llaves."""
    return limpiar(json.dumps(corrida, ensure_ascii=False, indent=1))


def fusionar(corridas: list[dict[str, Any]]) -> dict[str, Any]:
    """Une partes de una corrida (p. ej. la repetición de las funciones que no corrieron tras un 503).
    Por función queda el último resultado con respuesta o, si ninguno la tiene, el último intento."""
    base = {**corridas[0], "funciones": [], "partes": [], "llamadas": 0, "tokens": {"entrada": 0, "salida": 0}}
    for c in corridas:
        base["llamadas"] += c["llamadas"]
        base["tokens"]["entrada"] += (c.get("tokens") or {}).get("entrada", 0)
        base["tokens"]["salida"] += (c.get("tokens") or {}).get("salida", 0)
        base["partes"].append(f"{c['inicio']} → {c['fin']}: {c['llamadas']} llamada(s)")
        base["fin"] = c["fin"]
        base["ensayo"] = bool(base.get("ensayo")) or bool(c.get("ensayo"))
        for f in c["funciones"]:
            previo = next((p for p in base["funciones"] if p["id"] == f["id"]), None)
            if previo is None:
                base["funciones"].append(f)
            elif "alternativas" in f or "alternativas" not in previo:
                base["funciones"][base["funciones"].index(previo)] = f
    base["funciones"].sort(key=lambda f: f["id"])
    base["resumen_por_eje"] = resumen_por_eje(base["funciones"])
    base["marca"] = MARCA_ENSAYO if base["ensayo"] else None
    return base


def _celda(texto: Any) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def construir_md(corridas: list[dict[str, Any]]) -> str:
    c = fusionar(corridas)
    s = c["resumen_por_eje"]
    lineas: list[str] = []
    if c.get("ensayo"):
        lineas += [f"# {MARCA_ENSAYO}", ""]
    lineas += [
        "# SP8-A06 · Recomendaciones del modelo, validadas en el entorno aislado",
        "",
        "- Actividad: SP8-A06 · Responsable: Luis Fernando Martínez González",
        "- Conjunto: `api/tests/corpus/validacion/` (SP7-A23, Mariana Flores López): 10 funciones, cada una con su",
        "  corrección correcta (`conserva`) y su saboteada (`rompe`).",
        "- Método (A06.1): `herramientas/sp08/medir_recomendaciones.py` llama al mismo servicio de alternativas que la",
        "  ruta (`AlternativesService`), sin HTTP ni Supabase, con el verificador de las tres revisiones y el validador",
        "  tal cual. La recomendada la decide ADR-0011 (tres revisiones **y** «conserva»; menos líneas).",
        "",
        "## A06.1 · Corrida con el modelo real",
        "",
        "| Código | Proveedor · modelo | Entorno aislado | Inicio → fin | Llamadas (tope) | Tokens entrada / salida |",
        "|---|---|---|---|---|---|",
        f"| `{(c.get('sha') or '')[:7]}` | `{c['proveedor']}` · `{c['modelo']}` | "
        f"{'encendido' if c.get('entorno_aislado') else 'apagado'} | {c['inicio']} → {c['fin']} | "
        f"{c['llamadas']} ({c['tope']}) | {c['tokens']['entrada']} / {c['tokens']['salida']} |",
        "",
    ]
    if len(c["partes"]) > 1:
        lineas += ["Se corrió en partes: " + "; ".join(c["partes"]) + ".", ""]
    lineas += [
        "### Por eje (A06.1, entorno aislado apagado)",
        "",
        "| Eje | Funciones | Con respuesta | Alternativas | Cumplen las 3 revisiones | Conservan | Rompen | "
        "No se pudieron validar | Con recomendada |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for eje in (*EJES, "total"):
        e = s[eje]
        nombre = "**Total**" if eje == "total" else eje
        lineas.append(
            f"| {nombre} | {e['funciones']} | {e['con_respuesta']} | {e['alternativas']} | "
            f"{e['cumplen_3_revisiones']} | {e['conservan']} | {e['rompen']} | {e['no_validadas']} | "
            f"{e['con_recomendada']} |"
        )
    lineas += [
        "",
        "De dónde sale cada número: «Alternativas» son las que devolvió el servicio (las repetidas o las que no aplican",
        "se descartan antes); «Cumplen las 3 revisiones» = `veredicto.cumple` del verificador (sintaxis, la regla se",
        "resuelve, sin hallazgos nuevos); «Conservan / Rompen / No se pudieron validar» = `validacion.estado` exacto",
        "(«no se pudo validar» nunca cuenta como «conserva»); «Con recomendada» = funciones donde ADR-0011 eligió una.",
        "",
        "### Por función",
        "",
        "| Función | Eje | Hallazgo (origen) | Alternativas | Cumplen 3 revisiones | Validación | Recomendada | "
        "Tokens entrada / salida | Tiempo |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for f in c["funciones"]:
        h = f["hallazgo"]
        origen = "motor" if h.get("motor_detecta") else "conjunto; el motor no lo detecta"
        if "alternativas" not in f:
            lineas.append(
                f"| `{f['id']}` | {f['eje']} | {_celda(h['regla'])} ({origen}) | sin respuesta: "
                f"{_celda(f.get('error'))} | — | — | — | — | {f.get('segundos', '—')} s |"
            )
            continue
        alts = f["alternativas"]
        validaciones = ", ".join(
            f"{(a['validacion'] or {}).get('estado')} ({(a['validacion'] or {}).get('motivo') or '—'})" for a in alts
        ) or "—"
        tokens = f.get("tokens") or {}
        lineas.append(
            f"| `{f['id']}` | {f['eje']} | {_celda(h['regla'])} ({origen}) | {len(alts)} | "
            f"{sum(1 for a in alts if (a.get('revisiones') or {}).get('cumple') is True)} de {len(alts)} | "
            f"{_celda(validaciones)} | {f.get('recomendada')} | {tokens.get('entrada', '—')} / "
            f"{tokens.get('salida', '—')} | {f.get('segundos', '—')} s |"
        )
    lineas += [
        "",
        "## A06.2 · Corrida con el entorno aislado encendido",
        "",
        "**[PENDIENTE A06.2]** Se llena al correr el mismo comando con `SANDBOX_ENABLED=true` (Docker en la computadora",
        "de Sergio o el servidor de SP8-A09): la misma tabla por eje, con «conservan / rompen» medidos.",
        "",
        "## A06.3 · Arrastre de SP7-A11.5",
        "",
        "**[PENDIENTE A06.3]** Las alternativas de `martinez-alternativas-s7.md` validadas con Docker, y la corrección",
        "saboteada de Mariana debe salir «rompe» (AC-S7-04).",
        "",
        "## Lo que no se pudo medir y por qué (A06.4, parcial)",
        "",
        "- Con el entorno aislado apagado ninguna alternativa se puede validar; por eso ninguna puede ser «recomendada»",
        "  (ADR-0011 exige «conserva»). No es un 0 % de calidad: es «no medido» hasta A06.2.",
        "- En las funciones donde el motor no detecta el problema sembrado, la revisión «la regla se resuelve» no se puede",
        "  confirmar («no hay qué resolver»): es la brecha motor/conjunto (PA-029.7), no un defecto de la alternativa.",
        "",
        "## Anexo · diffs propuestos",
        "",
    ]
    for f in c["funciones"]:
        for a in f.get("alternativas") or []:
            lineas += [f"### `{f['id']}` · {a['id']}", "", "```diff", (a.get("diff") or "").rstrip(), "```", ""]
    return limpiar("\n".join(lineas) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SP8-A06.1: recomendaciones del modelo real sobre el conjunto SP7-A23.")
    parser.add_argument("--salida-json", help="ruta del .json de esta corrida")
    parser.add_argument("--etiqueta", default="a06.1", help="nombre de la corrida")
    parser.add_argument("--sha", default="", help="SHA del código medido (solo se anota)")
    parser.add_argument("--tope", type=int, default=TOPE_POR_OMISION, help="llamadas máximas al modelo")
    parser.add_argument("--env", default=str(API / ".env"), help="archivo .env con las variables LLM_*")
    parser.add_argument("--ensayo", action="store_true", help="usa el simulado; la salida sale marcada")
    parser.add_argument("--funciones", nargs="+", help="solo estas (prefijos fNN), p. ej. para repetir")
    parser.add_argument("--combinar", nargs="+", help="corridas .json a combinar en un .md")
    parser.add_argument("--salida-md", help="ruta del .md (con --combinar, o junto con --salida-json)")
    args = parser.parse_args(argv)

    if args.combinar:
        if not args.salida_md:
            parser.error("--combinar necesita --salida-md")
        corridas = [json.loads(Path(p).read_text(encoding="utf-8")) for p in args.combinar]
        Path(args.salida_md).write_text(construir_md(corridas), encoding="utf-8")
        print(f"Escrito: {args.salida_md}")
        return 0
    if not args.salida_json:
        parser.error("falta --salida-json")
    if args.tope < 1:
        print("No se mide: el tope debe ser al menos 1.", file=sys.stderr)
        return 2

    carpetas = localizar_conjunto()
    if len(carpetas) != 10:
        print(f"No se mide: el conjunto SP7-A23 debe tener 10 funciones y tiene {len(carpetas)}.", file=sys.stderr)
        return 2
    if args.funciones:
        carpetas = [c for c in carpetas if c.name[:3] in set(args.funciones)]

    sys.path.insert(0, str(API))
    if args.ensayo:
        os.environ["LLM_PROVEEDOR"] = "simulado"
    else:
        cargar_env(Path(args.env))
        nombre = (os.environ.get("LLM_PROVEEDOR") or "").strip().lower()
        if nombre in ("", "simulado"):
            print("No se mide: LLM_PROVEEDOR debe ser un proveedor real.", file=sys.stderr)
            return 2
        if not (os.environ.get("LLM_API_KEY") or os.environ.get("ANTHROPIC_API_KEY") or "").strip():
            print("No se mide: falta la llave del proveedor.", file=sys.stderr)
            return 2

    from app.ia.factory import provider_from_environment

    try:
        proveedor = ProveedorContado(provider_from_environment(), args.tope)
    except Exception as error:
        print(f"No se pudo crear el proveedor: {type(error).__name__}: {_corto(str(error))}", file=sys.stderr)
        return 2

    ejes = leer_ejes(CORPUS / "LEEME.md")
    entradas = [preparar(c, ejes) for c in carpetas]  # todo se prepara antes de la primera llamada
    inicio = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    resultados = asyncio.run(correr(proveedor, entradas))
    fin = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    corrida = construir_corrida(
        resultados, etiqueta=args.etiqueta, sha=args.sha, proveedor=proveedor,
        llamadas=proveedor.llamadas, tope=args.tope, ensayo=args.ensayo, inicio=inicio, fin=fin,
    )
    Path(args.salida_json).write_text(serializar(corrida), encoding="utf-8")
    if args.salida_md:
        Path(args.salida_md).write_text(construir_md([corrida]), encoding="utf-8")
    for f in resultados:
        if "alternativas" in f:
            print(limpiar(f"{f['id']} ({f['eje']}): {len(f['alternativas'])} alternativa(s) · recomendada: "
                          f"{f['recomendada']} · {f.get('segundos')} s"))
        else:
            print(f"{f['id']}: sin respuesta ({_corto(f.get('error', ''), 160)})")
    t = corrida["resumen_por_eje"]["total"]
    print(f"Llamadas al modelo: {proveedor.llamadas} (tope {args.tope}) · alternativas {t['alternativas']} · "
          f"conservan {t['conservan']} · rompen {t['rompen']} · no validadas {t['no_validadas']} · "
          f"salida: {args.salida_json}")
    return 0 if all("alternativas" in f for f in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
