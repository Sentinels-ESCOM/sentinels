"""SP7-A11.5: alternativas de corrección con el modelo real sobre 3 casos del conjunto SP7-A23.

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
- Contador duro: a lo más `MAX_LLAMADAS` llamadas al modelo y ningún reintento. Si el proveedor
  falla (429, cuota, 5xx), se anota y se detiene la corrida.
- `SANDBOX_ENABLED` se fuerza a `false` salvo con `--sandbox` (solo en una computadora con Docker
  y la imagen del entorno aislado). Sin entorno, la validación sale «no se pudo validar».
- No ejecuta el código del corpus: las revisiones son estáticas y las pruebas, si se corren, van
  dentro del entorno aislado.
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
CORPUS = API / "tests" / "corpus" / "validacion"
MAX_LLAMADAS = 6
MARCA_ENSAYO = "ENSAYO CON EL SIMULADO — no es medición"

# Elegidos antes de cualquier llamada (S029-P3a): una carpeta por categoría del LEEME del corpus
# (seguridad, optimización, buenas prácticas) y, en cada una, la de número más bajo con pruebas.
# La línea es la del problema sembrado en `original.py`; el corpus no la trae y el motor de
# Sentinels no detecta estos hallazgos (no están en su lista cerrada de reglas).
CASOS = (
    ("f01_sql_fstring", 6, "seguridad"),
    ("f02_concatenacion_bucle", 9, "optimización"),
    ("f03_range_len", 7, "buenas prácticas"),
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


class ProveedorContado:
    """Envuelve al proveedor: cuenta llamadas, mide el tiempo y corta en MAX_LLAMADAS."""

    def __init__(self, proveedor: Any) -> None:
        self._proveedor = proveedor
        self.llamadas = 0
        self.segundos: list[float] = []

    def __getattr__(self, nombre: str) -> Any:
        return getattr(self._proveedor, nombre)

    async def generate_alternatives(self, request: Any, max_output_tokens: int) -> Any:
        if self.llamadas >= MAX_LLAMADAS:
            raise RuntimeError(f"tope de {MAX_LLAMADAS} llamadas alcanzado; no se llama otra vez")
        self.llamadas += 1
        inicio = time.perf_counter()
        try:
            return await self._proveedor.generate_alternatives(request, max_output_tokens)
        finally:
            self.segundos.append(time.perf_counter() - inicio)


def _celda(texto: Any) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def _bloque_caso(caso: dict[str, Any]) -> list[str]:
    lineas = [
        f"## {caso['carpeta']} · {caso['categoria']} · «{caso['regla']}» (original.py:{caso['linea']})",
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
        "| Alternativa | Líneas cambiadas | Qué cambia | Por qué resuelve | Qué conserva | Revisiones (sin ejecutar) | Validación | Recomendada |",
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
        "- Actividad: SP7-A11.5 · Demo de IA del sprint sobre 3 hallazgos del conjunto SP7-A23",
        "- Responsable: Luis Fernando Martínez González",
        f"- Fecha: {datetime.now():%Y-%m-%d %H:%M}",
        f"- Proveedor: `{proveedor}` · llamadas al modelo: {llamadas} (tope {MAX_LLAMADAS}, sin reintentos)",
        f"- Entorno aislado: {'encendido' if sandbox else 'apagado (SANDBOX_ENABLED=false)'}",
        f"- Comando: `{comando}`",
        "- Servicio: `AlternativesService` (el de la ruta), sin Supabase ni HTTP. Al modelo viaja solo",
        "  la función afectada, enmascarada. Las revisiones son estáticas; «recomendada» la calcula el",
        "  código (ADR-0011), nunca el modelo.",
        "- Criterio de los 3 casos (fijado antes de llamar al modelo): uno por categoría del LEEME del",
        "  corpus y, en cada categoría, la carpeta de número más bajo con pruebas.",
        "",
    ]
    for caso in casos:
        lineas += _bloque_caso(caso)
    lineas += [
        "## Lo que falta: validar en la computadora de Sergio con Docker",
        "",
        "Sin entorno aislado la validación responde «no se pudo validar» y, por ADR-0011, no hay",
        "recomendada. Falta correr este mismo script con `--sandbox` en una computadora con Docker y la",
        "imagen del entorno aislado, para ver «conserva» o «rompe» con las pruebas del corpus.",
        "",
    ]
    return "\n".join(lineas)


async def correr(proveedor: ProveedorContado) -> list[dict[str, Any]]:
    from app.ia.contracts import CorrectionRequest, extraer_funcion_afectada
    from app.ia.service_alternativas import AlternativesService

    servicio = AlternativesService(proveedor)
    casos: list[dict[str, Any]] = []
    for carpeta, linea, categoria in CASOS:
        base = CORPUS / carpeta
        contenido = (base / "original.py").read_text(encoding="utf-8")
        regla = json.loads((base / "esperado.json").read_text(encoding="utf-8"))["hallazgo"]
        caso: dict[str, Any] = {"carpeta": carpeta, "linea": linea, "categoria": categoria, "regla": regla}
        casos.append(caso)
        funcion, inicio, fin = extraer_funcion_afectada(contenido, linea)
        solicitud = CorrectionRequest(
            finding_id=f"SP7-A23-{carpeta}", file_path="original.py", line=linea, rule=regla,
            severity="media", function_code=funcion, file_content=contenido,
            function_start_line=inicio, function_end_line=fin,
        )
        archivos = [
            {"ruta": "original.py", "contenido": contenido},
            {"ruta": "test_original.py", "contenido": (base / "test_original.py").read_text(encoding="utf-8")},
        ]
        hallazgo = {"id": solicitud.finding_id, "archivo": "original.py", "linea": linea,
                    "regla": regla, "severidad": "media"}
        antes = len(proveedor.segundos)
        try:
            resultado = await servicio.propose_alternatives(solicitud, archivos, hallazgo)
        except Exception as error:  # se anota y se para: sin reintentos
            caso["error"] = f"{type(error).__name__}: {limpiar(str(error))}"
            caso["segundos"] = sum(proveedor.segundos[antes:])
            break
        caso["respuesta"] = resultado.respuesta
        caso["segundos"] = sum(proveedor.segundos[antes:])
    return casos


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

    casos = asyncio.run(correr(proveedor))
    comando = "py -3.12 herramientas/sp07/medir_alternativas.py " + " ".join(argv if argv is not None else sys.argv[1:])
    md = construir_md(casos, ensayo=args.ensayo, proveedor=proveedor.name, llamadas=proveedor.llamadas,
                      sandbox=args.sandbox, comando=comando.strip())
    Path(args.salida).write_text(md, encoding="utf-8")
    for caso in casos:
        if caso.get("error"):
            print(f"{caso['carpeta']}: sin respuesta ({caso['error']})")
        else:
            r = caso["respuesta"]
            print(f"{caso['carpeta']}: {len(r['alternativas'])} alternativas, {caso['segundos']:.1f} s, "
                  f"tokens {r['tokens'].get('totalTokenCount', '—')}")
    print(f"Llamadas al modelo: {proveedor.llamadas} · salida: {args.salida}")
    return 0 if all("respuesta" in c for c in casos) and len(casos) == len(CASOS) else 1


if __name__ == "__main__":
    sys.exit(main())
