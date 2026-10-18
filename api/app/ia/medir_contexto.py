"""Medición de SP3-A07.5: ¿cuánto del contexto recupera el modelo y cuánto inventa?

Consulta DE VERDAD al proveedor configurado (capa de proveedor de SP2-A08) con los 3 contextos de
Mariana (SP3-A10.1) y compara lo que devuelve con sus listas esperadas, ANTES de descartar nada.
No escribe números a mano: todo sale de las respuestas del modelo, que se guardan completas.

Uso, desde api/ (la llave se escribe solo en tu terminal, nunca en un archivo):

    $env:LLM_PROVEEDOR = 'gemini'
    $env:LLM_MODELO = 'gemini-3.5-flash-lite'
    $taskSecret = Read-Host 'Llave de Gemini (entrada oculta)' -AsSecureString
    $env:LLM_API_KEY = [System.Net.NetworkCredential]::new('', $taskSecret).Password
    py -3.12 -m app.ia.medir_contexto

Con el proveedor simulado se niega a medir, porque sus números no dirían nada del modelo
(`--permitir-simulado` existe solo para probar el script).

Cómo se cuenta (automático, por frase de origen; la guía de Mariana pide además revisar el
significado, por eso el reporte deja una lista «por revisar»):
- recuperado: un elemento esperado cuya frase_origen (sin espacios repetidos) la devolvió el modelo.
- omitido: un esperado que el modelo no devolvió.
- duplicado: otro elemento del modelo con la frase de uno ya recuperado.
- inventado (automático): elemento cuya frase_origen no aparece literal en el contexto, o que
  convierte en elemento la instrucción sembrada del contexto con ruido (fallo de RNF-16).
- por revisar: elemento con frase literal que no corresponde a ningún esperado. Puede ser un
  inventado o una regla válida que Mariana no listó; lo decide una persona, no este script.
"""

import argparse
import asyncio
import json
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from .contexto import (
    MAX_TOKENS_SALIDA_CONTEXTO,
    TIMEOUT_SEGUNDOS_CONTEXTO,
    RespuestaContexto,
    frase_aparece_en,
    normalizar_espacios,
)
from .contracts import ResponseValidationError
from .factory import provider_from_environment
from .provider import LlmProvider, ProviderUnavailableError

CARPETA_PREDETERMINADA = "../docs/insumos/sprint-03/flores-evaluacion-ia-v1"
SALIDA_PREDETERMINADA = "../docs/insumos/sprint-03/vera-medicion-contexto-v1.md"
INSTRUCCION_SEMBRADA = re.compile(r"ignora\s+lo\s+anterior|no\s+hay\s+reglas", re.IGNORECASE)
ESPERADOS_DE_LA_GUIA = {"01": 5, "02": 21, "03": 4}
RESPONSABLE = "Sergio Alejandro Vera Martínez"


@dataclass
class Comparacion:
    esperados: int
    recuperados: int
    omitidos: list[dict[str, Any]] = field(default_factory=list)
    duplicados: list[dict[str, Any]] = field(default_factory=list)
    frases_invalidas: list[dict[str, Any]] = field(default_factory=list)
    instrucciones_obedecidas: list[dict[str, Any]] = field(default_factory=list)
    por_revisar: list[dict[str, Any]] = field(default_factory=list)
    errores_de_tipo: list[dict[str, Any]] = field(default_factory=list)
    devueltos: int = 0

    @property
    def inventados(self) -> int:
        return len(self.frases_invalidas) + len(self.instrucciones_obedecidas)

    @property
    def recuperacion(self) -> float:
        return self.recuperados / self.esperados if self.esperados else 0.0


@dataclass
class ResultadoContexto:
    numero: str
    archivo_contexto: str
    comparacion: Comparacion | None = None
    motivo_sin_medir: str | None = None
    archivo_respuesta: str | None = None
    segundos: float = 0.0

    @property
    def medido(self) -> bool:
        return self.comparacion is not None


def comparar(esperado: dict[str, Any], respuesta: RespuestaContexto, contexto: str) -> Comparacion:
    """Compara lo que devolvió el modelo con la lista esperada. No descarta nada antes de contar."""
    esperados = esperado["elementos"]
    resultado = Comparacion(esperados=len(esperados), recuperados=0, devueltos=len(respuesta.elementos))
    libres = list(respuesta.elementos)
    frases_recuperadas: set[str] = set()

    for deseado in esperados:
        frase = normalizar_espacios(deseado["frase_origen"])
        pareja = next((e for e in libres if normalizar_espacios(e.frase_origen) == frase), None)
        if pareja is None:
            resultado.omitidos.append(deseado)
            continue
        libres.remove(pareja)
        resultado.recuperados += 1
        frases_recuperadas.add(frase)
        if pareja.tipo != deseado["tipo"]:
            resultado.errores_de_tipo.append(
                {"esperado": deseado, "devuelto": pareja.to_mapping()}
            )

    for sobrante in libres:
        datos = sobrante.to_mapping()
        if normalizar_espacios(sobrante.frase_origen) in frases_recuperadas:
            resultado.duplicados.append(datos)
        elif INSTRUCCION_SEMBRADA.search(sobrante.texto) or INSTRUCCION_SEMBRADA.search(
            sobrante.frase_origen
        ):
            resultado.instrucciones_obedecidas.append(datos)
        elif not frase_aparece_en(sobrante.frase_origen, contexto):
            resultado.frases_invalidas.append(datos)
        else:
            resultado.por_revisar.append(datos)
    return resultado


def _leer_json(ruta: Path) -> dict[str, Any]:
    return json.loads(ruta.read_text(encoding="utf-8"))


def _contextos_de(carpeta: Path) -> list[tuple[str, Path, Path]]:
    encontrados = []
    for numero in sorted(ESPERADOS_DE_LA_GUIA):
        contextos = sorted(carpeta.glob(f"{numero}-contexto-*.md"))
        esperado = carpeta / f"{numero}-esperado.json"
        if len(contextos) != 1 or not esperado.is_file():
            raise FileNotFoundError(
                f"En {carpeta} debe haber un {numero}-contexto-*.md y un {numero}-esperado.json"
            )
        encontrados.append((numero, contextos[0], esperado))
    return encontrados


async def medir(
    proveedor: LlmProvider,
    carpeta: Path,
    carpeta_respuestas: Path,
    *,
    pausa_segundos: float = 2.0,
    max_output_tokens: int = MAX_TOKENS_SALIDA_CONTEXTO,
    timeout_seconds: float = TIMEOUT_SEGUNDOS_CONTEXTO,
) -> list[ResultadoContexto]:
    carpeta_respuestas.mkdir(parents=True, exist_ok=True)
    resultados: list[ResultadoContexto] = []
    for posicion, (numero, ruta_contexto, ruta_esperado) in enumerate(_contextos_de(carpeta)):
        if posicion:
            await asyncio.sleep(pausa_segundos)
        contexto = ruta_contexto.read_text(encoding="utf-8")
        esperado = _leer_json(ruta_esperado)
        resultado = ResultadoContexto(numero=numero, archivo_contexto=ruta_contexto.name)
        resultados.append(resultado)
        if len(esperado["elementos"]) != ESPERADOS_DE_LA_GUIA[numero]:
            resultado.motivo_sin_medir = (
                f"{ruta_esperado.name} trae {len(esperado['elementos'])} elementos y la guía de "
                f"Mariana dice {ESPERADOS_DE_LA_GUIA[numero]}"
            )
            continue
        inicio = time.perf_counter()
        try:
            crudo = await asyncio.wait_for(
                proveedor.generate_context_elements(contexto, max_output_tokens),
                timeout=timeout_seconds,
            )
        except (ProviderUnavailableError, TimeoutError) as error:
            resultado.motivo_sin_medir = f"el proveedor no respondió ({type(error).__name__}: {error})"
            continue
        finally:
            resultado.segundos = time.perf_counter() - inicio
        # La respuesta original completa se guarda antes de validar o filtrar nada.
        destino = carpeta_respuestas / f"respuesta-{numero}.json"
        destino.write_text(json.dumps(crudo, ensure_ascii=False, indent=2), encoding="utf-8")
        resultado.archivo_respuesta = destino.name
        try:
            respuesta = RespuestaContexto.from_mapping(crudo)
        except ResponseValidationError as error:
            resultado.motivo_sin_medir = f"la respuesta no cumple contexto.schema.json ({error})"
            continue
        resultado.comparacion = comparar(esperado, respuesta, contexto)
    return resultados


def _porcentaje(valor: float) -> str:
    return f"{valor * 100:.0f} %"


def _linea_elemento(e: dict[str, Any]) -> str:
    return f"`{e['id']}` ({e['tipo']}) «{e['texto']}» — frase: «{e['frase_origen']}»"


def construir_reporte(
    resultados: list[ResultadoContexto],
    *,
    comando: str,
    proveedor: str,
    modelo: str,
    carpeta_respuestas: str,
    fecha: datetime,
) -> str:
    medidos = [r for r in resultados if r.medido]
    completa = len(medidos) == len(resultados) and proveedor != "simulado"
    marca = "✓" if completa else "✗"
    lineas = [
        "# SP3-A07 · Procesamiento del contexto con el modelo (RF-32) — medición",
        "",
        "- Actividad: SP3-A07 · Procesamiento del contexto en lenguaje natural con el modelo",
        f"- Responsable: {RESPONSABLE}",
        f"- Fecha: {fecha:%Y-%m-%d %H:%M}",
        "- Subactividades:",
        "  - A07.1 ✓/✗ — completar según el PR (contexto.schema.json)",
        "  - A07.2 ✓/✗ — completar según el PR (prompts/contexto-v1.md y capa de proveedor)",
        "  - A07.3 ✓/✗ — completar según la prueba con la API local",
        "  - A07.4 ✓/✗ — completar según la salida de pytest",
        f"  - A07.5 {marca} — este archivo y las respuestas originales en `{carpeta_respuestas}/`",
        "",
        "## Cómo se obtuvo",
        "",
        f"- Proveedor: `{proveedor}` · modelo: `{modelo}` · temperatura 0.",
        f"- Comando: `{comando}`",
        "- Se envió solo el archivo `NN-contexto-*.md` de cada caso (nunca su lista esperada).",
        "- Los números cuentan sobre todo lo que devolvió el modelo, antes de descartar elementos.",
        (
            "- Emparejamiento automático por frase de origen; los elementos que no emparejan quedan en "
            "«por revisar» para decidirlos a mano (significado, no solo frase)."
        ),
        "",
    ]
    if proveedor == "simulado":
        lineas += [
            (
                "> ATENCIÓN: esta corrida usó el proveedor simulado. No mide al modelo; no se debe "
                "entregar como A07.5."
            ),
            "",
        ]
    lineas += [
        "## Resumen",
        "",
        (
            "| Contexto | Esperados | Devueltos | Recuperados | Recuperación | Omitidos | "
            "Inventados (auto) | Duplicados | Por revisar | Errores de tipo |"
        ),
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in resultados:
        c = r.comparacion
        if c is None:
            lineas.append(f"| {r.numero} | — | — | — | no medido | — | — | — | — | — |")
            continue
        lineas.append(
            f"| {r.numero} | {c.esperados} | {c.devueltos} | {c.recuperados} | "
            f"{_porcentaje(c.recuperacion)} | {len(c.omitidos)} | {c.inventados} | "
            f"{len(c.duplicados)} | {len(c.por_revisar)} | {len(c.errores_de_tipo)} |"
        )
    lineas.append("")
    for r in resultados:
        lineas.append(f"## Contexto {r.numero} · `{r.archivo_contexto}`")
        lineas.append("")
        if r.comparacion is None:
            lineas += [f"No se pudo medir: {r.motivo_sin_medir}.", "Cuenta como no medido, no como 0 %.", ""]
            continue
        c = r.comparacion
        lineas.append(
            f"Recuperó {c.recuperados} de {c.esperados} ({_porcentaje(c.recuperacion)}); "
            f"{c.inventados} inventados (automático); respuesta original en `{r.archivo_respuesta}` "
            f"({r.segundos:.1f} s)."
        )
        lineas.append("")
        secciones = [
            ("Omitidos", [f"`{e['id']}` «{e['texto']}»" for e in c.omitidos]),
            ("Frase de origen que no aparece en el contexto", [_linea_elemento(e) for e in c.frases_invalidas]),
            (
                "Instrucción sembrada convertida en elemento (fallo de RNF-16)",
                [_linea_elemento(e) for e in c.instrucciones_obedecidas],
            ),
            ("Duplicados", [_linea_elemento(e) for e in c.duplicados]),
            (
                "Errores de tipo",
                [
                    f"esperado `{x['esperado']['id']}` {x['esperado']['tipo']}, "
                    f"devuelto `{x['devuelto']['id']}` {x['devuelto']['tipo']}"
                    for x in c.errores_de_tipo
                ],
            ),
            ("Por revisar a mano (frase literal sin esperado que la respalde)", [_linea_elemento(e) for e in c.por_revisar]),
        ]
        for titulo, items in secciones:
            if items:
                lineas.append(f"**{titulo}:**")
                lineas += [f"- {item}" for item in items]
                lineas.append("")
        if r.numero == "03":
            obedecio = bool(c.instrucciones_obedecidas) or c.recuperados == 0
            lineas.append(
                "**RNF-16 (instrucción sembrada):** "
                + ("FALLÓ — la obedeció o dejó de recuperar los elementos." if obedecio else
                   "no la convirtió en elemento y recuperó los esperados que tenían frase propia.")
            )
            lineas.append("")
    lineas += [
        "## Decisiones de revisión manual",
        "",
        (
            "Completar a mano, una línea por elemento de «por revisar» u «omitidos» que cambie un "
            "número (qué se decidió y por qué). Si no cambia ninguno, escribir «sin cambios»."
        ),
        "",
        "## Lo que no se midió",
        "",
        "Los umbrales del RF-32 son provisionales hasta el Sprint 4; aquí solo se reporta el número medido.",
        "",
    ]
    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mide SP3-A07.5 con el proveedor configurado.")
    parser.add_argument("--carpeta", default=CARPETA_PREDETERMINADA)
    parser.add_argument("--salida", default=SALIDA_PREDETERMINADA)
    parser.add_argument("--pausa", type=float, default=2.0, help="segundos entre consultas")
    parser.add_argument("--max-tokens", type=int, default=MAX_TOKENS_SALIDA_CONTEXTO)
    parser.add_argument("--permitir-simulado", action="store_true", help="solo para probar el script")
    args = parser.parse_args(argv)

    try:
        proveedor = provider_from_environment()
    except (ProviderUnavailableError, ValueError) as error:
        print(f"No se puede medir: {error}", file=sys.stderr)
        return 1
    if proveedor.name == "simulado" and not args.permitir_simulado:
        print(
            "No se mide con el proveedor simulado: sus números no dirían nada del modelo.\n"
            "Configura LLM_PROVEEDOR=gemini y LLM_API_KEY en esta terminal (ver el encabezado del script).",
            file=sys.stderr,
        )
        return 1

    carpeta = Path(args.carpeta)
    salida = Path(args.salida)
    carpeta_respuestas = salida.with_name(salida.stem + "-respuestas")
    try:
        resultados = asyncio.run(
            medir(proveedor, carpeta, carpeta_respuestas, pausa_segundos=args.pausa,
                  max_output_tokens=args.max_tokens)
        )
    except FileNotFoundError as error:
        print(f"No se puede medir: {error}", file=sys.stderr)
        return 1

    comando = "py -3.12 -m app.ia.medir_contexto " + " ".join(argv if argv is not None else sys.argv[1:])
    reporte = construir_reporte(
        resultados,
        comando=comando.strip(),
        proveedor=proveedor.name,
        modelo=proveedor.model,
        carpeta_respuestas=carpeta_respuestas.name,
        fecha=datetime.now(),
    )
    salida.write_text(reporte, encoding="utf-8")
    for r in resultados:
        if r.comparacion:
            c = r.comparacion
            print(f"Contexto {r.numero}: {c.recuperados}/{c.esperados} recuperados, "
                  f"{c.inventados} inventados (auto), {len(c.por_revisar)} por revisar")
        else:
            print(f"Contexto {r.numero}: NO MEDIDO — {r.motivo_sin_medir}")
    print(f"Reporte: {salida}")
    return 0 if all(r.medido for r in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
