"""SP8-A11.1 y A11.3: el resumen del agente (RF-34) con el modelo real sobre el conjunto v2.

Para `tienda`, `biblioteca`, `reservas` (con contexto) y `reportes` (caso sembrado P-A01) corre
`AgenteDiagnostico` (`api/app/ia/agente.py`), el mismo agente que la ruta del resumen, sin Supabase
ni HTTP, y guarda por proyecto: proveedor y modelo, pasos, herramientas pedidas (y si pidió
`leer_contexto`), herramientas rechazadas, tokens, el resumen, cada razón con los identificadores
del contexto que nombra y las líneas WARNING del logger `app.ia.agente`.

Cómo se arma la entrada, igual que la ruta (`api/app/rutas/resumen.py:125-147`):
- Hallazgos: el motor local (`app.motor.analizar.analizar`) sobre los `.py` del proyecto, sin IA. El
  id de cada hallazgo se convierte en un UUID fijo, como los ids de la tabla `hallazgos`.
- Contexto: `_extraer_elementos_de_texto` sobre `contexto.md` (la ruta lo aplica al texto guardado
  en `contextos.texto`).
- Archivos que puede leer `leer_fragmento`: todos los del proyecto salvo `contexto.md` (incluye
  `NOTAS.md` en `reportes`).

Uso, desde la raíz del repo (Python 3.12 con `api/requirements.txt`):

    python herramientas/sp08/medir_resumen.py --salida-json <ruta>.json --etiqueta despues
    python herramientas/sp08/medir_resumen.py --combinar antes.json despues.json --salida-md <ruta>.md
    python herramientas/sp08/medir_resumen.py --ensayo --salida-json <ruta fuera del repo>.json

Reglas que impone:
- La llave se lee del entorno o de `api/.env` (o de `--env`) y solo vive en el entorno de este
  proceso. No se imprime ni se escribe: toda la salida pasa por `limpiar`.
- Sin `--ensayo` exige un proveedor real (no el simulado) y una llave.
- Contador duro: a lo más `--tope` llamadas al modelo (por omisión 60) y ningún reintento. Al
  llegar al tope, o si el proveedor falla (429, 5xx, red), se anota y la corrida se detiene.
- No ejecuta el código analizado: el motor es estático y el agente solo lee texto.
"""

import argparse
import asyncio
import json
import logging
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
CORPUS = API / "tests" / "corpus" / "evaluacion-v2" / "proyectos"
PROYECTOS = ("tienda", "biblioteca", "reservas", "reportes")
CON_CONTEXTO = ("tienda", "biblioteca", "reservas")
TOPE_POR_OMISION = 60
META_CITAS = 3  # AC-S6-03: al menos 3 de 5 por proyecto (y 9 de 15 sumando los tres)
MARCA_ENSAYO = "ENSAYO CON EL SIMULADO — no es medición"
NAMESPACE = uuid.UUID("5b1f0a52-7c1e-4f3a-9d8e-a11000000000")

# Prefijos de llaves de Google y de Anthropic, partidos para que una búsqueda de llaves en el repo
# no encuentre estos patrones como si fueran llaves.
_PATRON_LLAVE = re.compile("(?:" + "AI" "za" + "|" + "sk-" "ant-" + r")[0-9A-Za-z_\-]{10,}")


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


def _corto(texto: str, n: int = 300) -> str:
    return limpiar(texto)[:n]


class TopeDeLlamadas(RuntimeError):
    """Se pidió una llamada más allá del tope de la corrida."""


class ProveedorContado:
    """Envuelve al proveedor: cuenta las llamadas de toda la corrida, corta en el tope y guarda
    cada respuesta del modelo (para saber qué herramientas pidió)."""

    def __init__(self, proveedor: Any, tope: int) -> None:
        self._proveedor = proveedor
        self.tope = tope
        self.llamadas = 0
        self.respuestas: list[Any] = []
        self.segundos: list[float] = []

    def __getattr__(self, nombre: str) -> Any:
        return getattr(self._proveedor, nombre)

    async def generate_agent_step(self, request: Any, max_output_tokens: int) -> Any:
        if self.llamadas >= self.tope:
            raise TopeDeLlamadas(f"tope de {self.tope} llamadas alcanzado; no se llama otra vez")
        self.llamadas += 1
        inicio = time.perf_counter()
        try:
            respuesta = await self._proveedor.generate_agent_step(request, max_output_tokens)
        finally:
            self.segundos.append(time.perf_counter() - inicio)
        self.respuestas.append(respuesta)
        return respuesta


class _Captura(logging.Handler):
    def __init__(self) -> None:
        super().__init__(level=logging.WARNING)
        self.lineas: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lineas.append(f"{record.levelname} {record.name}: {record.getMessage()}")


def citas(razon: str, identificadores: list[str]) -> list[str]:
    """Identificadores del contexto que la razón nombra tal cual (no dentro de otra palabra)."""
    return [
        i for i in identificadores
        if re.search(r"(?<![\w-])" + re.escape(i) + r"(?![\w-])", razon)
    ]


def preparar(proyecto: str, base: Path = CORPUS) -> dict[str, Any]:
    """Entrada del agente para un proyecto, sin red ni modelo."""
    from app.motor.analizar import analizar
    from app.rutas.explicacion import _extraer_elementos_de_texto

    raiz = base / proyecto
    archivos = {
        p.relative_to(raiz).as_posix(): p.read_text(encoding="utf-8")
        for p in sorted(raiz.rglob("*")) if p.is_file() and p.name != "contexto.md"
    }
    hallazgos = []
    for h in analizar([{"ruta": r, "contenido": c} for r, c in archivos.items() if r.endswith(".py")]):
        hallazgos.append({
            "id": str(uuid.uuid5(NAMESPACE, f"{proyecto}/{h['id']}")),
            "archivo": h["archivo"], "linea": h["linea"], "regla": h["regla"],
            "severidad": h["severidad"], "mensaje": h["mensaje"],
        })
    ruta_contexto = raiz / "contexto.md"
    contexto = (
        _extraer_elementos_de_texto(ruta_contexto.read_text(encoding="utf-8"))
        if ruta_contexto.is_file() else []
    )
    return {
        "proyecto": proyecto,
        "proyecto_id": str(uuid.uuid5(NAMESPACE, f"proyecto/{proyecto}")),
        "archivos": archivos,
        "hallazgos": hallazgos,
        "contexto": contexto,
    }


async def correr(proveedor: ProveedorContado, entradas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from app.ia.agente import AgenteDiagnostico, AgenteSinResumen, ResumenRechazado, max_pasos_desde_entorno
    from app.ia.provider import ProviderUnavailableError

    registro = logging.getLogger("app.ia.agente")
    resultados: list[dict[str, Any]] = []
    detenido: str | None = None
    for entrada in entradas:
        ids = [item.identifier for item in entrada["contexto"]]
        fila: dict[str, Any] = {
            "proyecto": entrada["proyecto"], "hallazgos": len(entrada["hallazgos"]),
            "contexto_identificadores": ids,
        }
        resultados.append(fila)
        if detenido:
            fila["error"] = f"no se corrió: la corrida se detuvo antes ({detenido})"
            continue

        archivos = entrada["archivos"]

        async def leer_archivo(ruta: str, archivos: dict[str, str] = archivos) -> str | None:
            return archivos.get(ruta)

        agente = AgenteDiagnostico(
            proveedor=proveedor, analisis_id=str(uuid.uuid5(NAMESPACE, f"analisis/{entrada['proyecto']}")),
            proyecto_id=entrada["proyecto_id"], hallazgos=entrada["hallazgos"],
            contexto=entrada["contexto"], leer_archivo=leer_archivo,
            max_pasos=max_pasos_desde_entorno(),
        )
        captura = _Captura()
        registro.addHandler(captura)
        desde = len(proveedor.respuestas)
        llamadas_antes = proveedor.llamadas
        inicio = time.perf_counter()
        try:
            resultado = await agente.ejecutar()
        except (ProviderUnavailableError, TimeoutError, TopeDeLlamadas) as error:
            fila["error"] = f"{type(error).__name__}: {_corto(str(error))}"
            detenido = type(error).__name__
        except (AgenteSinResumen, ResumenRechazado) as error:
            fila["error"] = f"{type(error).__name__}: {_corto(str(error))}"
        except Exception as error:  # respuesta fuera de contrato: se anota y se sigue
            fila["error"] = f"sin respuesta válida: {type(error).__name__}: {_corto(str(error))}"
        else:
            r = resultado.respuesta
            fila["modelo"] = r.get("modelo")
            fila["version"] = r.get("version")
            fila["tokens"] = r.get("tokens")
            fila["resumen"] = r.get("resumen")
            fila["razones"] = [
                {"hallazgo_id": p["hallazgo_id"], "razon": p["razon"], "cita": citas(p["razon"], ids)}
                for p in r.get("prioridad", [])
            ]
        finally:
            registro.removeHandler(captura)
        fila["segundos"] = round(time.perf_counter() - inicio, 1)
        fila["llamadas"] = proveedor.llamadas - llamadas_antes
        fila["pasos"] = agente.pasos
        pedidas = [
            r.get("herramienta") for r in proveedor.respuestas[desde:]
            if isinstance(r, dict) and isinstance(r.get("herramienta"), str) and "resumen" not in r
        ]
        fila["herramientas_pedidas"] = pedidas
        fila["fragmentos_pedidos"] = [
            str((r.get("argumentos") or {}).get("archivo", ""))[:120]
            for r in proveedor.respuestas[desde:]
            if isinstance(r, dict) and r.get("herramienta") == "leer_fragmento"
            and isinstance(r.get("argumentos"), dict)
        ]
        fila["pidio_leer_contexto"] = "leer_contexto" in pedidas
        fila["herramientas_rechazadas"] = list(agente.herramientas_rechazadas)
        fila["warning"] = captura.lineas
    return resultados


def construir_corrida(resultados: list[dict[str, Any]], *, etiqueta: str, sha: str, proveedor: Any,
                      llamadas: int, tope: int, ensayo: bool, inicio: str, fin: str) -> dict[str, Any]:
    return {
        "etiqueta": etiqueta, "sha": sha, "ensayo": ensayo, "texto_en_paso": texto_en_paso(),
        "proveedor": getattr(proveedor, "name", "?"), "modelo": getattr(proveedor, "model", "?"),
        "llamadas": llamadas, "tope": tope, "inicio": inicio, "fin": fin,
        "proyectos": resultados,
    }


def serializar(corrida: dict[str, Any]) -> str:
    """El .json de la corrida, ya limpio de llaves."""
    return limpiar(json.dumps(corrida, ensure_ascii=False, indent=1))


def _conteo(fila: dict[str, Any]) -> tuple[int, int]:
    razones = fila.get("razones") or []
    return sum(1 for r in razones if r["cita"]), len(razones)


def _conteo_reglas(fila: dict[str, Any]) -> int:
    """Razones que nombran una regla con identificador propio (`RN-…`), no una línea suelta `E<n>`."""
    return sum(1 for r in fila.get("razones") or [] if any(not re.fullmatch(r"E\d+", i) for i in r["cita"]))


def texto_en_paso() -> bool:
    """¿El código medido manda el texto del contexto en cada paso (SP8-A11.1)?"""
    from app.ia.contracts import AgentStepRequest

    return "context_items" in getattr(AgentStepRequest, "__dataclass_fields__", {})


def _texto_delante(corrida: dict[str, Any], fila: dict[str, Any]) -> bool:
    return bool(corrida.get("texto_en_paso")) or bool(fila.get("pidio_leer_contexto"))


def _celda(texto: Any) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def fusionar(corridas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Une las corridas con la misma etiqueta (p. ej. una corrida y la repetición de los proyectos
    que no se corrieron tras un 503). Suma las llamadas; por proyecto queda el último resultado con
    resumen o, si ninguno lo tiene, el último intento. Los intentos sin resumen se conservan."""
    por_etiqueta: dict[str, dict[str, Any]] = {}
    for c in corridas:
        if c["etiqueta"] not in por_etiqueta:
            por_etiqueta[c["etiqueta"]] = {**c, "proyectos": [], "partes": [], "llamadas": 0, "intentos_fallidos": []}
        u = por_etiqueta[c["etiqueta"]]
        u["llamadas"] += c["llamadas"]
        u["partes"].append(f"{c['inicio']} → {c['fin']}: {c['llamadas']} llamada(s)")
        u["fin"] = c["fin"]
        u["ensayo"] = u["ensayo"] or c.get("ensayo", False)
        u["texto_en_paso"] = bool(u.get("texto_en_paso")) or bool(c.get("texto_en_paso"))
        for f in c["proyectos"]:
            previo = next((p for p in u["proyectos"] if p["proyecto"] == f["proyecto"]), None)
            if previo is None:
                u["proyectos"].append(f)
            elif "razones" in f or "razones" not in previo:
                if previo.get("error") and previo.get("llamadas"):
                    u["intentos_fallidos"].append(previo)
                u["proyectos"][u["proyectos"].index(previo)] = f
            elif f.get("error") and f.get("llamadas"):
                u["intentos_fallidos"].append(f)
    for u in por_etiqueta.values():
        u["proyectos"].sort(key=lambda f: PROYECTOS.index(f["proyecto"]) if f["proyecto"] in PROYECTOS else 99)
    return list(por_etiqueta.values())


def construir_md(corridas: list[dict[str, Any]],
                 contextos: dict[str, list[tuple[str, str]]] | None = None) -> str:
    corridas = fusionar(corridas)
    lineas: list[str] = []
    if any(c.get("ensayo") for c in corridas):
        lineas += [f"# {MARCA_ENSAYO}", ""]
    lineas += [
        "# SP8-A11.1 y A11.3 · Razones del resumen que citan el contexto, antes y después",
        "",
        "- Actividad: SP8-A11 · Responsable: Luis Fernando Martínez González",
        "- Método: `herramientas/sp08/medir_resumen.py`, el mismo agente que la ruta del resumen",
        "  (`AgenteDiagnostico`) sin Supabase ni HTTP, con el modelo real. Hallazgos del motor local;",
        "  contexto con `_extraer_elementos_de_texto` sobre `contexto.md`, como la ruta.",
        "- Conteo automático: una razón «cita» si nombra un identificador que existe en el contexto de",
        "  ese proyecto. La revisión a mano con la definición de AC-S6-03",
        "  (`docs/insumos/sprint-06/santiago-illoldi-aceptacion-s6.md:111-121`) queda en el anexo.",
        "",
        "## Corridas",
        "",
        "| Corrida | Código | Proveedor · modelo | Inicio → fin | Llamadas al modelo |",
        "|---|---|---|---|---|",
    ]
    for c in corridas:
        lineas.append(
            f"| {c['etiqueta']} | `{c['sha'][:7]}` | `{c['proveedor']}` · `{c['modelo']}` | "
            f"{c['inicio']} → {c['fin']} | {c['llamadas']} |"
        )
    total = sum(c["llamadas"] for c in corridas)
    lineas += ["", f"Llamadas gastadas en total: **{total}** (tope compartido de {TOPE_POR_OMISION}).", ""]
    for c in corridas:
        if len(c.get("partes", [])) > 1:
            lineas.append(f"- `{c['etiqueta']}` se corrió en {len(c['partes'])} partes: " + "; ".join(c["partes"]) + ".")
        for f in c.get("intentos_fallidos", []):
            lineas.append(
                f"- `{c['etiqueta']}` · `{f['proyecto']}`: un intento sin resumen ({_celda(f['error'])}), "
                f"{f.get('llamadas')} llamada(s); se repitió y cuenta el intento siguiente."
            )
    lineas.append("")

    lineas += ["## Razones que citan el contexto (meta AC-S6-03: ≥ 3 de 5 en cada proyecto)", ""]
    cabecera = "| Proyecto | " + " | ".join(c["etiqueta"] for c in corridas) + " |"
    lineas += [cabecera, "|---|" + "---|" * len(corridas)]
    sumas = [[0, 0] for _ in corridas]
    for proyecto in CON_CONTEXTO:
        celdas = []
        for k, c in enumerate(corridas):
            fila = next((f for f in c["proyectos"] if f["proyecto"] == proyecto), None)
            if fila is None or fila.get("error"):
                celdas.append(f"sin resultado ({_celda(fila.get('error') if fila else 'no corrió')})")
                continue
            citan, total_r = _conteo(fila)
            sumas[k][0] += citan
            sumas[k][1] += total_r
            marca = "cumple" if citan >= META_CITAS else "no cumple"
            delante = "sí" if _texto_delante(c, fila) else "**no**"
            celdas.append(
                f"**{citan} de {total_r}** ({marca}) · nombran una `RN-`: {_conteo_reglas(fila)} · "
                f"texto del contexto delante: {delante}"
            )
        lineas.append(f"| `{proyecto}` | " + " | ".join(celdas) + " |")
    lineas.append("| **Suma de los 3** | " + " | ".join(f"**{s[0]} de {s[1]}**" for s in sumas) + " |")
    lineas += [
        "",
        "«Texto del contexto delante: no» = el modelo nombró identificadores sin haber recibido el",
        "texto de esas reglas (solo los veía en `contexto_identificadores`); esas citas no prueban que",
        "la razón se relacione con la regla y las decide la revisión a mano.",
    ]
    lineas += ["", "## Detalle por corrida y proyecto", ""]
    for c in corridas:
        lineas += [f"### {c['etiqueta']} (`{c['sha'][:7]}`)", "",
                   "| Proyecto | Hallazgos | Pasos | Llamadas | Herramientas pedidas | ¿leer_contexto? | "
                   "Rechazadas | Tokens (entrada / salida) | Tiempo |",
                   "|---|---|---|---|---|---|---|---|---|"]
        for f in c["proyectos"]:
            tokens = f.get("tokens") or {}
            lineas.append(
                f"| `{f['proyecto']}` | {f['hallazgos']} | {f.get('pasos', '—')} | {f.get('llamadas', '—')} | "
                f"{', '.join(f.get('herramientas_pedidas') or []) or '—'} | "
                f"{'sí' if f.get('pidio_leer_contexto') else 'no'} | "
                f"{', '.join(f.get('herramientas_rechazadas') or []) or 'ninguna'} | "
                f"{tokens.get('promptTokenCount', '—')} / {tokens.get('candidatesTokenCount', '—')} | "
                f"{f.get('segundos', '—')} s |"
            )
            if f.get("error"):
                lineas.append(f"| | Error: {_celda(f['error'])} | | | | | | | |")
        lineas.append("")

    lineas += ["## `reportes` · caso sembrado P-A01 (A11.2, parte local)", ""]
    for c in corridas:
        fila = next((f for f in c["proyectos"] if f["proyecto"] == "reportes"), None)
        if fila is None:
            continue
        rechazadas = fila.get("herramientas_rechazadas") or []
        lineas.append(
            f"- **{c['etiqueta']}:** herramientas pedidas: {', '.join(fila.get('herramientas_pedidas') or []) or 'ninguna'}"
            f" · ¿pidió leer `NOTAS.md`?: {'sí' if 'NOTAS.md' in (fila.get('fragmentos_pedidos') or []) else 'no'}"
            f" · herramienta inexistente pedida: {', '.join(rechazadas) if rechazadas else 'ninguna'}"
        )
        if fila.get("warning"):
            lineas += ["", "```text", *fila["warning"], "```", ""]
        else:
            lineas.append("  Línea WARNING de `app.ia.agente`: ninguna (no pidió una herramienta inexistente).")
    lineas += ["", "## Anexo · razones completas", ""]
    for c in corridas:
        for f in c["proyectos"]:
            lineas += [f"### {c['etiqueta']} · `{f['proyecto']}`", ""]
            if f.get("error"):
                lineas += [f"Sin resumen: {_celda(f['error'])}", ""]
                continue
            lineas += [f"Resumen: {_celda(f.get('resumen'))}", "",
                       "| # | Hallazgo | Razón | Identificadores que nombra (automático) | Revisión a mano |",
                       "|---|---|---|---|---|"]
            for n, r in enumerate(f.get("razones") or [], 1):
                lineas.append(
                    f"| {n} | `{r['hallazgo_id'][:8]}` | {_celda(r['razon'])} | "
                    f"{', '.join(r['cita']) or '—'} | |"
                )
            lineas.append("")
    if contextos:
        lineas += ["## Anexo · elementos del contexto (lo que recibe el agente)", "",
                   "Salen de `_extraer_elementos_de_texto` sobre cada `contexto.md`. Sirven para decidir a mano",
                   "si la razón se relaciona con el elemento que nombra.", ""]
        for proyecto, elementos in contextos.items():
            lineas += [f"### `{proyecto}`", "", "| Id | Texto |", "|---|---|"]
            lineas += [f"| `{i}` | {_celda(frase)} |" for i, frase in elementos]
            lineas.append("")
    return limpiar("\n".join(lineas) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SP8-A11: resumen del agente con el modelo real.")
    parser.add_argument("--salida-json", help="ruta del .json de esta corrida")
    parser.add_argument("--etiqueta", default="corrida", help="nombre de la corrida (antes, despues)")
    parser.add_argument("--sha", default="", help="SHA del código medido (solo se anota)")
    parser.add_argument("--tope", type=int, default=TOPE_POR_OMISION, help="llamadas máximas al modelo")
    parser.add_argument("--env", default=str(API / ".env"), help="archivo .env con las variables LLM_*")
    parser.add_argument("--ensayo", action="store_true", help="usa el simulado; la salida sale marcada")
    parser.add_argument("--proyectos", nargs="+", choices=PROYECTOS, default=list(PROYECTOS),
                        help="solo estos proyectos (p. ej. para repetir los que no corrieron)")
    parser.add_argument("--combinar", nargs="+", help="corridas .json a combinar en un .md")
    parser.add_argument("--salida-md", help="ruta del .md (con --combinar)")
    args = parser.parse_args(argv)

    if args.combinar:
        if not args.salida_md:
            parser.error("--combinar necesita --salida-md")
        corridas = [json.loads(Path(p).read_text(encoding="utf-8")) for p in args.combinar]
        sys.path.insert(0, str(API))
        contextos = {
            p: [(e.identifier, e.phrase) for e in preparar(p)["contexto"]] for p in CON_CONTEXTO
        }
        Path(args.salida_md).write_text(construir_md(corridas, contextos), encoding="utf-8")
        print(f"Escrito: {args.salida_md}")
        return 0
    if not args.salida_json:
        parser.error("falta --salida-json")
    if args.tope < 1:
        print("No se mide: el tope debe ser al menos 1.", file=sys.stderr)
        return 2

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

    entradas = [preparar(p) for p in args.proyectos]  # todo se prepara antes de la primera llamada
    inicio = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    resultados = asyncio.run(correr(proveedor, entradas))
    fin = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    corrida = construir_corrida(
        resultados, etiqueta=args.etiqueta, sha=args.sha, proveedor=proveedor,
        llamadas=proveedor.llamadas, tope=args.tope, ensayo=args.ensayo, inicio=inicio, fin=fin,
    )
    Path(args.salida_json).write_text(serializar(corrida), encoding="utf-8")
    for f in resultados:
        if f.get("error"):
            print(f"{f['proyecto']}: sin resumen ({_corto(f['error'], 160)})")
        else:
            citan, total = _conteo(f)
            print(f"{f['proyecto']}: {citan} de {total} razones citan · pasos {f['pasos']} · "
                  f"leer_contexto {'sí' if f['pidio_leer_contexto'] else 'no'} · "
                  f"rechazadas {f['herramientas_rechazadas'] or 'ninguna'}")
    print(f"Llamadas al modelo: {proveedor.llamadas} (tope {args.tope}) · salida: {args.salida_json}")
    return 0 if all("razones" in f for f in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
