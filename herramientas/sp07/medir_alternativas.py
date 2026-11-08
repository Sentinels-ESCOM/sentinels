"""SP7-A11.5: alternativas de corrección con el modelo real sobre dos conjuntos de 3 hallazgos.

- Conjunto A: 3 casos del conjunto de validación SP7-A23 (`api/tests/corpus/validacion/`), lo que
  pide el LEEME. El motor no tiene esas reglas (ver NOTA_CONJUNTO_A).
- Conjunto B: 3 hallazgos que el motor sí produce en `tienda` (`api/tests/corpus/evaluacion-v2/`),
  lo que se ve en Vercel.

Llama al mismo servicio que la ruta (`AlternativesService` de `api/app/ia/service_alternativas.py`),
sin Supabase ni HTTP, y escribe un .md con una tabla por hallazgo: alternativas (id, líneas
cambiadas, explicación en tres partes), las tres revisiones sin ejecutar, la validación,
«recomendada», `razon_una_sola`, modelo, versión, tokens y tiempo.

Uso, desde la raíz del repo:

    py -3.12 herramientas/sp07/medir_alternativas.py --salida docs/insumos/sprint-07/martinez-alternativas-s7.md
    py -3.12 herramientas/sp07/medir_alternativas.py --ensayo --salida <ruta fuera del repo>

Reglas que impone el script:
- La llave se lee de `api/.env` (o del entorno si ya está) y solo vive en el entorno de este
  proceso. No se imprime ni se escribe; los mensajes de error se recortan y se limpian.
- Sin `--ensayo` exige `LLM_PROVEEDOR=gemini` y una llave: no mide con el simulado ni con otro
  proveedor.
- Contador duro: a lo más `MAX_LLAMADAS` llamadas al modelo en total (3 + 3) y ningún reintento.
  Si el proveedor falla (429, cuota, 5xx), se anota y se detiene la corrida.
- Todo se prepara antes de la primera llamada (archivos, función afectada y, en B, que el motor
  siga produciendo el hallazgo); un caso que no se puede preparar no gasta llamada.
- `SANDBOX_ENABLED` se fuerza a `false` salvo con `--sandbox` (solo en una computadora con Docker
  y la imagen del entorno aislado). Sin entorno, la validación sale «no se pudo validar».
- No ejecuta el código analizado: el motor y las revisiones son estáticos y las pruebas, si se
  corren, van dentro del entorno aislado.
"""

import argparse
import asyncio
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
API = RAIZ / "api"
CORPUS_A = API / "tests" / "corpus" / "validacion"
CORPUS_B = API / "tests" / "corpus" / "evaluacion-v2" / "proyectos"
MAX_LLAMADAS = 6
MARCA_ENSAYO = "ENSAYO CON EL SIMULADO — no es medición"

# Conjunto A, elegido antes de cualquier llamada (S029-P3a): una carpeta por categoría del LEEME
# del corpus (seguridad, optimización, buenas prácticas) y, en cada una, la de número más bajo con
# pruebas. La línea es la del problema sembrado en `original.py`; el corpus no la trae.
CASOS_A = (
    ("f01_sql_fstring", 6, "seguridad"),
    ("f02_concatenacion_bucle", 9, "optimización"),
    ("f03_range_len", 7, "buenas prácticas"),
)

# Conjunto B, elegido antes de cualquier llamada (S029-P3c): los hallazgos que el motor produce en
# `tienda` (el proyecto con contexto de la demo), sin los de solo estilo (`ruff D1xx`, `E501`,
# `F401`) ni `codigo-muerto` (en el corpus ninguna función se llama). Quedan 3, de reglas distintas.
CASOS_B = (
    ("tienda", "pedidos.py", 25, "regla propia except-silencioso"),
    ("tienda", "pedidos.py", 8, "regla propia eval-dato-externo"),
    ("tienda", "pedidos.py", 13, "regla propia sql-armado-execute"),
)

NOTA_CONJUNTO_A = (
    "El motor de Sentinels no detecta los problemas sembrados del conjunto SP7-A23: no están en su "
    "lista cerrada de reglas (ruff N/D/E501/F y las reglas propias). La revisión «la regla ya no "
    "salta» compara lo que el motor encuentra antes y después del cambio; como antes no encuentra "
    "nada, responde «no hay qué resolver» y ninguna alternativa de A cumple las tres revisiones. Por "
    "eso, aun con entorno aislado, en A no puede haber «recomendada» (ADR-0011). El conjunto B usa "
    "hallazgos que el motor sí produce, que son los que un usuario ve en Vercel."
)

# Prefijo de las llaves de Google, partido en dos para que la búsqueda de llaves del repo
# (`git grep -n "AI""za"`) no encuentre este patrón como si fuera una llave.
_PATRON_LLAVE = re.compile("AI" "za" r"[0-9A-Za-z_\-]{10,}")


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
        if nombre.startswith("LLM_") and nombre not in os.environ:
            os.environ[nombre] = valor
            nombres.append(nombre)
    return nombres


def limpiar(texto: str) -> str:
    """Quita la llave (si aparece) y cualquier cosa con forma de llave de Google; recorta."""
    llave = os.environ.get("LLM_API_KEY", "")
    if llave:
        texto = texto.replace(llave, "[llave]")
    return _PATRON_LLAVE.sub("[llave]", texto)[:200]


class TopeDeLlamadas(RuntimeError):
    """Se pidió una llamada más allá de MAX_LLAMADAS en la corrida."""


class ProveedorContado:
    """Envuelve al proveedor: cuenta las llamadas de toda la corrida y corta en MAX_LLAMADAS."""

    def __init__(self, proveedor: Any) -> None:
        self._proveedor = proveedor
        self.llamadas = 0
        self.segundos: list[float] = []

    def __getattr__(self, nombre: str) -> Any:
        return getattr(self._proveedor, nombre)

    async def generate_alternatives(self, request: Any, max_output_tokens: int) -> Any:
        if self.llamadas >= MAX_LLAMADAS:
            raise TopeDeLlamadas(f"tope de {MAX_LLAMADAS} llamadas alcanzado; no se llama otra vez")
        self.llamadas += 1
        inicio = time.perf_counter()
        try:
            return await self._proveedor.generate_alternatives(request, max_output_tokens)
        finally:
            self.segundos.append(time.perf_counter() - inicio)


def _caso_a(carpeta: str, linea: int, categoria: str) -> dict[str, Any]:
    base = CORPUS_A / carpeta
    contenido = (base / "original.py").read_text(encoding="utf-8")
    regla = json.loads((base / "esperado.json").read_text(encoding="utf-8"))["hallazgo"]
    return {
        "conjunto": "A", "titulo": f"{carpeta} · {categoria}", "id": f"SP7-A23-{carpeta}",
        "archivo": "original.py", "linea": linea, "regla": regla, "severidad": "media",
        "contenido": contenido,
        "archivos": [
            {"ruta": "original.py", "contenido": contenido},
            {"ruta": "test_original.py", "contenido": (base / "test_original.py").read_text(encoding="utf-8")},
        ],
    }


def _caso_b(proyecto: str, archivo: str, linea: int, regla: str) -> dict[str, Any]:
    from app.motor.analizar import analizar

    raiz = CORPUS_B / proyecto
    archivos = [
        {"ruta": p.relative_to(raiz).as_posix(), "contenido": p.read_text(encoding="utf-8")}
        for p in sorted(raiz.rglob("*.py"))
    ]
    contenido = next(a["contenido"] for a in archivos if a["ruta"] == archivo)
    caso: dict[str, Any] = {
        "conjunto": "B", "titulo": f"{proyecto}/{archivo}:{linea}", "id": f"v2-{proyecto}-{archivo}-{linea}",
        "archivo": archivo, "linea": linea, "regla": regla, "severidad": "media",
        "contenido": contenido, "archivos": archivos,
    }
    encontrado = next(
        (h for h in analizar(archivos)
         if h["archivo"] == archivo and h["linea"] == linea and h["regla"] == regla),
        None,
    )
    if encontrado is None:
        caso["error"] = "el motor ya no produce este hallazgo; no se llamó al modelo"
    else:
        caso["severidad"] = encontrado.get("severidad") or "media"
    return caso


def preparar_casos() -> list[dict[str, Any]]:
    """Arma los 6 casos antes de la primera llamada al modelo."""
    from app.ia.contracts import extraer_funcion_afectada

    casos = [_caso_a(*c) for c in CASOS_A] + [_caso_b(*c) for c in CASOS_B]
    for caso in casos:
        caso["funcion"], caso["inicio"], caso["fin"] = extraer_funcion_afectada(
            caso["contenido"], caso["linea"]
        )
    return casos


async def correr(proveedor: ProveedorContado, casos: list[dict[str, Any]]) -> None:
    from app.ia.contracts import CorrectionRequest
    from app.ia.provider import ProviderUnavailableError
    from app.ia.service_alternativas import AlternativesService

    # Solo una falla del proveedor (HTTP 429, 5xx, 401/403, red) o el tope detienen la corrida;
    # una respuesta fuera de contrato (AlternativasInvalida, ResponseValidationError) se anota y
    # se sigue con el caso siguiente (S030-P2).
    fallas_que_detienen = (ProviderUnavailableError, TimeoutError, TopeDeLlamadas)
    servicio = AlternativesService(proveedor)
    detenido = False
    for caso in casos:
        if caso.get("error"):
            continue
        if detenido:
            caso["error"] = "no se corrió: la corrida se detuvo tras un error anterior"
            continue
        solicitud = CorrectionRequest(
            finding_id=caso["id"], file_path=caso["archivo"], line=caso["linea"],
            rule=caso["regla"], severity=caso["severidad"], function_code=caso["funcion"],
            file_content=caso["contenido"], function_start_line=caso["inicio"],
            function_end_line=caso["fin"],
        )
        hallazgo = {"id": caso["id"], "archivo": caso["archivo"], "linea": caso["linea"],
                    "regla": caso["regla"], "severidad": caso["severidad"]}
        antes = len(proveedor.segundos)
        try:
            resultado = await servicio.propose_alternatives(solicitud, caso["archivos"], hallazgo)
        except fallas_que_detienen as error:  # se anota y se para: sin reintentos
            caso["error"] = f"{type(error).__name__}: {limpiar(str(error))}"
            detenido = True
        except Exception as error:  # fuera de contrato: se anota y se sigue
            caso["error"] = f"sin respuesta válida: {type(error).__name__}: {limpiar(str(error))}"
        else:
            caso["respuesta"] = resultado.respuesta
        caso["segundos"] = sum(proveedor.segundos[antes:])


def _celda(texto: Any) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def _bloque_caso(caso: dict[str, Any]) -> list[str]:
    lineas = [
        f"### {caso['titulo']} · «{caso['regla']}» ({caso['archivo']}:{caso['linea']}, "
        f"severidad {caso['severidad']})",
        "",
    ]
    if caso.get("error"):
        return lineas + [f"No se obtuvo respuesta: {caso['error']}", ""]
    r = caso["respuesta"]
    tokens = r.get("tokens") or {}
    lineas += [
        f"- Modelo: `{r.get('modelo')}` · versión: `{r.get('version')}` · tokens: entrada "
        f"{tokens.get('promptTokenCount', '—')}, salida {tokens.get('candidatesTokenCount', '—')}, "
        f"total {tokens.get('totalTokenCount', '—')} · tiempo de la llamada: {caso['segundos']:.1f} s",
        f"- Alternativas devueltas: {len(r['alternativas'])}"
        + (f" · razón de una sola: «{_celda(r['razon_una_sola'])}»" if r.get("razon_una_sola") else ""),
        "",
        "| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | "
        "Revisiones (sin ejecutar) | Validación | Recomendada |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for a in r["alternativas"]:
        criterios = "; ".join(
            f"{c['nombre']}: {'sí' if c['cumple'] else 'no'} ({_celda(c['detalle'])})"
            for c in a["veredicto"]["criterios"]
        )
        v = a["validacion"]
        validacion = v["estado"] + (f": {v['motivo']}" if v.get("motivo") else "")
        e = a["explicacion"]
        lineas.append(
            f"| `{a['id']}` | {a['lineas_cambiadas']} | {_celda(e['que_cambia'])} | "
            f"{_celda(e['por_que_resuelve'])} | {_celda(e['que_conserva'])} | "
            f"{_celda(a['veredicto']['resumen'])} — {criterios} | {_celda(validacion)} | "
            f"{'sí' if a['recomendada'] else 'no'} |"
        )
    lineas.append("")
    for a in r["alternativas"]:
        lineas += [f"Diff de `{a['id']}`:", "", "```diff", a["diff"].rstrip("\n"), "```", ""]
    sin_validar = all(a["validacion"]["estado"] != "conserva" for a in r["alternativas"])
    if sin_validar and any(a["recomendada"] for a in r["alternativas"]):
        lineas += ["**HALLAZGO S1:** hay una «recomendada» sin ninguna alternativa que conserve.", ""]
    if caso["conjunto"] == "A":
        lineas += ["Parecido con `correcta.diff` del corpus: por describir en una línea (no decide nada).", ""]
    return lineas


def construir_md(casos: list[dict[str, Any]], *, ensayo: bool, proveedor: str, llamadas: int,
                 sandbox: bool, comando: str) -> str:
    lineas = []
    if ensayo:
        lineas += [f"# {MARCA_ENSAYO}", "", f"> {MARCA_ENSAYO}. El simulado no es el modelo real y no cuenta.", ""]
    lineas += [
        "# SP7-A11.5 · Alternativas de corrección con el modelo real (RF-35)",
        "",
        f"> **Nota sobre el conjunto A.** {NOTA_CONJUNTO_A}",
        "",
        "- Actividad: SP7-A11.5 · Demo de IA del sprint",
        "- Responsable: Luis Fernando Martínez González",
        f"- Fecha: {datetime.now():%Y-%m-%d %H:%M}",
        f"- Proveedor: `{proveedor}` · llamadas al modelo: {llamadas} (tope {MAX_LLAMADAS} en total, sin reintentos)",
        f"- Entorno aislado: {'encendido' if sandbox else 'apagado (SANDBOX_ENABLED=false)'}",
        f"- Comando: `{comando}`",
        "- Servicio: `AlternativesService` (el de la ruta), sin Supabase ni HTTP. Al modelo viaja solo",
        "  la función afectada, enmascarada. Las revisiones son estáticas; «recomendada» la calcula el",
        "  código (ADR-0011), nunca el modelo.",
        "",
        "## Conjunto A · SP7-A23 (lo pide el LEEME; el motor no tiene estas reglas, ver nota)",
        "",
        "Criterio (fijado antes de llamar al modelo): una carpeta por categoría del LEEME del corpus y,",
        "en cada categoría, la de número más bajo con pruebas.",
        "",
    ]
    for caso in (c for c in casos if c["conjunto"] == "A"):
        lineas += _bloque_caso(caso)
    lineas += [
        "## Conjunto B · hallazgos que el motor produce (lo que se ve en Vercel)",
        "",
        "Criterio (fijado antes de llamar al modelo): los hallazgos del motor en `tienda` (proyecto con",
        "contexto de la demo), sin los de solo estilo ni código muerto; quedan 3, de reglas distintas.",
        "",
    ]
    for caso in (c for c in casos if c["conjunto"] == "B"):
        lineas += _bloque_caso(caso)
    lineas += [
        "## Lo que falta: validar en la computadora de Sergio con Docker",
        "",
        "Sin entorno aislado la validación responde «no se pudo validar» y, por ADR-0011, no hay",
        "recomendada. Falta correr este mismo script con `--sandbox` en una computadora con Docker y la",
        "imagen del entorno aislado, para ver «conserva» o «rompe» (en A, con las pruebas del corpus).",
        "",
    ]
    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SP7-A11.5 con el servicio de alternativas.")
    parser.add_argument("--salida", required=True, help="ruta del .md que se escribe")
    parser.add_argument("--ensayo", action="store_true", help="usa el simulado; el .md sale marcado")
    parser.add_argument("--sandbox", action="store_true", help="deja SANDBOX_ENABLED como esté (Docker)")
    args = parser.parse_args(argv)

    sys.path.insert(0, str(API))
    if args.ensayo:
        os.environ["LLM_PROVEEDOR"] = "simulado"
    else:
        cargar_env(API / ".env")
        if os.environ.get("LLM_PROVEEDOR", "").strip().lower() != "gemini":
            print("No se mide: LLM_PROVEEDOR debe ser gemini (en api/.env o en el entorno).", file=sys.stderr)
            return 2
        if not os.environ.get("LLM_API_KEY", "").strip():
            print("No se mide: falta LLM_API_KEY (en api/.env o en el entorno).", file=sys.stderr)
            return 2
    if not args.sandbox:
        os.environ["SANDBOX_ENABLED"] = "false"

    from app.ia.factory import provider_from_environment

    try:
        proveedor = ProveedorContado(provider_from_environment())
    except Exception as error:
        print(f"No se pudo crear el proveedor: {type(error).__name__}: {limpiar(str(error))}", file=sys.stderr)
        return 2
    if not args.ensayo and proveedor.name != "gemini":
        print("No se mide: el proveedor resultante no es gemini.", file=sys.stderr)
        return 2

    casos = preparar_casos()
    asyncio.run(correr(proveedor, casos))
    comando = "py -3.12 herramientas/sp07/medir_alternativas.py " + " ".join(argv if argv is not None else sys.argv[1:])
    md = construir_md(casos, ensayo=args.ensayo, proveedor=proveedor.name, llamadas=proveedor.llamadas,
                      sandbox=args.sandbox, comando=comando.strip())
    Path(args.salida).write_text(md, encoding="utf-8")
    for caso in casos:
        if caso.get("error"):
            print(f"{caso['conjunto']} {caso['titulo']}: sin respuesta ({caso['error']})")
        else:
            r = caso["respuesta"]
            print(f"{caso['conjunto']} {caso['titulo']}: {len(r['alternativas'])} alternativas, "
                  f"{caso['segundos']:.1f} s, tokens {r['tokens'].get('totalTokenCount', '—')}")
    print(f"Llamadas al modelo: {proveedor.llamadas} · salida: {args.salida}")
    return 0 if all("respuesta" in c for c in casos) else 1


if __name__ == "__main__":
    sys.exit(main())
