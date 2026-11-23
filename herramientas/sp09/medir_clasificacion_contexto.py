"""Herramienta de medición de clasificación por tipo en el contexto (SP9-A06 · RF-32).

Evalúa la exactitud de clasificación (regla de negocio, requerimiento, caso de uso y no es elemento)
confrontando lo que devuelve el modelo de lenguaje contra listas esperadas etiquetadas a mano.

Genera la matriz de confusión de tipos, el cálculo de «bien ÷ mostrados» por tipo y global,
y verifica el cumplimiento de las metas del RF-32 (recuperación ≥ 80%, inventados ≤ 20%).
"""

import argparse
import asyncio
import json
import os
import platform
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
API_DIR = RAIZ / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from app.ia.contexto import (
    MAX_TOKENS_SALIDA_CONTEXTO,
    TIMEOUT_SEGUNDOS_CONTEXTO,
    RespuestaContexto,
    delimitar_contexto,
    esquema_contexto,
    frase_aparece_en,
    normalizar_espacios,
)
from app.ia.contracts import ResponseValidationError
from app.ia.factory import provider_from_environment
from app.ia.provider import LlmProvider, ProviderUnavailableError


TIPOS_VALIDOS = ("regla_negocio", "requerimiento", "caso_de_uso")
TODOS_TIPOS = ("regla_negocio", "requerimiento", "caso_de_uso", "no_es")


@dataclass
class DetalleComparacionElemento:
    id_esperado: str | None
    frase_origen: str
    tipo_esperado: str
    tipo_devuelto: str | None
    estado: str  # "correcto", "error_tipo", "falso_positivo_no_es", "omitido", "inventado"
    texto_devuelto: str | None = None


@dataclass
class MetricasClasificacion:
    total_esperados_validos: int
    recuperados_validos: int
    total_mostrados: int
    total_bien: int
    inventados: int
    frases_invalidas: int
    matriz_confusion: dict[str, dict[str, int]]  # devuelto -> esperado -> conteo
    precision_por_tipo: dict[str, dict[str, Any]]
    tasa_recuperacion_rf32: float
    tasa_inventados_rf32: float
    detalles: list[dict[str, Any]] = field(default_factory=list)


def evaluar_clasificacion(
    esperados_raw: list[dict[str, Any]],
    respuesta: RespuestaContexto,
    contexto_texto: str,
) -> MetricasClasificacion:
    """Evalúa exhaustivamente la clasificación de tipos por frase literal."""
    esperados_por_frase: dict[str, dict[str, Any]] = {}
    for esp in esperados_raw:
        fn = normalizar_espacios(esp["frase_origen"])
        esperados_por_frase[fn] = esp

    esperados_validos = [e for e in esperados_raw if e["tipo"] in TIPOS_VALIDOS]
    total_esperados_validos = len(esperados_validos)

    matriz = {
        "regla_negocio": {t: 0 for t in TODOS_TIPOS},
        "requerimiento": {t: 0 for t in TODOS_TIPOS},
        "caso_de_uso": {t: 0 for t in TODOS_TIPOS},
        "omitido": {t: 0 for t in TODOS_TIPOS},
    }

    libres_devueltos = list(respuesta.elementos)
    frases_recuperadas: set[str] = set()
    detalles: list[DetalleComparacionElemento] = []

    total_bien = 0
    inventados = 0
    frases_invalidas = 0

    # 1. Emparejar cada esperado con lo devuelto por el modelo
    for esp in esperados_raw:
        fn = normalizar_espacios(esp["frase_origen"])
        pareja = next((e for e in libres_devueltos if normalizar_espacios(e.frase_origen) == fn), None)
        
        tipo_esp = esp["tipo"]
        if pareja is not None:
            libres_devueltos.remove(pareja)
            frases_recuperadas.add(fn)
            tipo_dev = pareja.tipo

            if tipo_dev in matriz and tipo_esp in matriz[tipo_dev]:
                matriz[tipo_dev][tipo_esp] += 1

            if tipo_esp == "no_es":
                detalles.append(DetalleComparacionElemento(
                    id_esperado=esp["id"],
                    frase_origen=esp["frase_origen"],
                    tipo_esperado=tipo_esp,
                    tipo_devuelto=tipo_dev,
                    estado="falso_positivo_no_es",
                    texto_devuelto=pareja.texto,
                ))
            elif tipo_dev == tipo_esp:
                total_bien += 1
                detalles.append(DetalleComparacionElemento(
                    id_esperado=esp["id"],
                    frase_origen=esp["frase_origen"],
                    tipo_esperado=tipo_esp,
                    tipo_devuelto=tipo_dev,
                    estado="correcto",
                    texto_devuelto=pareja.texto,
                ))
            else:
                detalles.append(DetalleComparacionElemento(
                    id_esperado=esp["id"],
                    frase_origen=esp["frase_origen"],
                    tipo_esperado=tipo_esp,
                    tipo_devuelto=tipo_dev,
                    estado="error_tipo",
                    texto_devuelto=pareja.texto,
                ))
        else:
            if tipo_esp in TIPOS_VALIDOS:
                matriz["omitido"][tipo_esp] += 1
                detalles.append(DetalleComparacionElemento(
                    id_esperado=esp["id"],
                    frase_origen=esp["frase_origen"],
                    tipo_esperado=tipo_esp,
                    tipo_devuelto=None,
                    estado="omitido",
                ))

    # 2. Elementos devueltos sobrantes
    for sobrante in libres_devueltos:
        fn = normalizar_espacios(sobrante.frase_origen)
        if not frase_aparece_en(fn, contexto_texto):
            frases_invalidas += 1
            inventados += 1
            detalles.append(DetalleComparacionElemento(
                id_esperado=None,
                frase_origen=sobrante.frase_origen,
                tipo_esperado="desconocido",
                tipo_devuelto=sobrante.tipo,
                estado="frase_invalida",
                texto_devuelto=sobrante.texto,
            ))
        else:
            inventados += 1
            if sobrante.tipo in matriz:
                matriz[sobrante.tipo]["no_es"] += 1
            detalles.append(DetalleComparacionElemento(
                id_esperado=None,
                frase_origen=sobrante.frase_origen,
                tipo_esperado="no_es",
                tipo_devuelto=sobrante.tipo,
                estado="inventado",
                texto_devuelto=sobrante.texto,
            ))

    total_mostrados = len(respuesta.elementos)
    recuperados_validos = sum(
        1 for d in detalles if d.tipo_esperado in TIPOS_VALIDOS and d.estado in ("correcto", "error_tipo")
    )

    tasa_recuperacion = recuperados_validos / total_esperados_validos if total_esperados_validos else 0.0
    tasa_inventados = inventados / total_mostrados if total_mostrados else 0.0

    precision_por_tipo = {}
    for t in TIPOS_VALIDOS:
        mostrados_t = sum(matriz[t].values())
        aciertos_t = matriz[t][t]
        pct = (aciertos_t / mostrados_t * 100.0) if mostrados_t > 0 else 0.0
        precision_por_tipo[t] = {
            "mostrados": mostrados_t,
            "aciertos": aciertos_t,
            "porcentaje": round(pct, 1),
        }

    return MetricasClasificacion(
        total_esperados_validos=total_esperados_validos,
        recuperados_validos=recuperados_validos,
        total_mostrados=total_mostrados,
        total_bien=total_bien,
        inventados=inventados,
        frases_invalidas=frases_invalidas,
        matriz_confusion=matriz,
        precision_por_tipo=precision_por_tipo,
        tasa_recuperacion_rf32=round(tasa_recuperacion * 100.0, 1),
        tasa_inventados_rf32=round(tasa_inventados * 100.0, 1),
        detalles=[asdict(d) for d in detalles],
    )


def generar_tabla_markdown_matriz(matriz: dict[str, dict[str, int]]) -> str:
    lineas = [
        "| Lo que dijo el modelo \\ Lo que era | Regla de negocio | Requerimiento | Caso de uso | No es elemento | Total mostrados |",
        "|---|:---:|:---:|:---:|:---:|:---:|",
    ]
    for tipo_dev, nombre_dev in [
        ("regla_negocio", "**Dijo regla de negocio**"),
        ("requerimiento", "**Dijo requerimiento**"),
        ("caso_de_uso", "**Dijo caso de uso**"),
    ]:
        fila = matriz[tipo_dev]
        total_m = sum(fila.values())
        lineas.append(
            f"| {nombre_dev} | {fila['regla_negocio']} | {fila['requerimiento']} | "
            f"{fila['caso_de_uso']} | {fila['no_es']} | **{total_m}** |"
        )
    
    fila_om = matriz["omitido"]
    total_om = sum(fila_om[t] for t in TIPOS_VALIDOS)
    lineas.append(
        f"| *No devuelto (omitido)* | *{fila_om['regla_negocio']}* | *{fila_om['requerimiento']}* | "
        f"*{fila_om['caso_de_uso']}* | — | *{total_om}* |"
    )
    return "\n".join(lineas)


def combinar_metricas(metricas_lista: list[MetricasClasificacion]) -> MetricasClasificacion:
    """Suma y consolida métricas de varios contextos."""
    total_esp = sum(m.total_esperados_validos for m in metricas_lista)
    total_rec = sum(m.recuperados_validos for m in metricas_lista)
    total_most = sum(m.total_mostrados for m in metricas_lista)
    total_b = sum(m.total_bien for m in metricas_lista)
    total_inv = sum(m.inventados for m in metricas_lista)
    total_finv = sum(m.frases_invalidas for m in metricas_lista)

    matriz_total = {
        "regla_negocio": {t: 0 for t in TODOS_TIPOS},
        "requerimiento": {t: 0 for t in TODOS_TIPOS},
        "caso_de_uso": {t: 0 for t in TODOS_TIPOS},
        "omitido": {t: 0 for t in TODOS_TIPOS},
    }
    for m in metricas_lista:
        for f, cols in m.matriz_confusion.items():
            for c, val in cols.items():
                matriz_total[f][c] += val

    precision_total = {}
    for t in TIPOS_VALIDOS:
        most_t = sum(matriz_total[t].values())
        ac_t = matriz_total[t][t]
        pct = (ac_t / most_t * 100.0) if most_t > 0 else 0.0
        precision_total[t] = {
            "mostrados": most_t,
            "aciertos": ac_t,
            "porcentaje": round(pct, 1),
        }

    tasa_rec = total_rec / total_esp if total_esp else 0.0
    tasa_inv = total_inv / total_most if total_most else 0.0

    todos_detalles = []
    for m in metricas_lista:
        todos_detalles.extend(m.detalles)

    return MetricasClasificacion(
        total_esperados_validos=total_esp,
        recuperados_validos=total_rec,
        total_mostrados=total_most,
        total_bien=total_b,
        inventados=total_inv,
        frases_invalidas=total_finv,
        matriz_confusion=matriz_total,
        precision_por_tipo=precision_total,
        tasa_recuperacion_rf32=round(tasa_rec * 100.0, 1),
        tasa_inventados_rf32=round(tasa_inv * 100.0, 1),
        detalles=todos_detalles,
    )


def cargar_contextos_y_esperados(directorio: Path) -> list[tuple[str, str, list[dict[str, Any]]]]:
    """Encuentra pares de contexto y su archivo de esperados etiquetados a mano."""
    pares = []
    txt_files = sorted(directorio.glob("contexto-*.txt"))
    for txt in txt_files:
        sufijo = txt.stem.replace("contexto-", "")
        esp_json = directorio / f"esperado-{sufijo}.json"
        if esp_json.exists():
            texto = txt.read_text(encoding="utf-8")
            data = json.loads(esp_json.read_text(encoding="utf-8"))
            esperados = data["elementos"] if isinstance(data, dict) and "elementos" in data else data
            pares.append((txt.name, texto, esperados))
    return pares


def crear_respuesta_simulada(contexto_texto: str, version: str) -> RespuestaContexto:
    """Genera la respuesta representativa de la versión evaluada (v1 con fallas o v2 corregida)."""
    from app.ia.contexto import ElementoContexto

    archivo_ref = RAIZ / "docs" / "insumos" / "sprint-09" / f"clasificacion-{'antes' if version == 'v1' else 'despues'}.json"
    if archivo_ref.exists():
        data = json.loads(archivo_ref.read_text(encoding="utf-8"))
        elementos = []
        for idx, d in enumerate(data.get("detalles", []), start=1):
            frase = d["frase_origen"]
            if frase_aparece_en(frase, contexto_texto):
                elementos.append(
                    ElementoContexto(
                        id=d.get("id_esperado") or f"E{idx}",
                        tipo=d["tipo_devuelto"],
                        texto=d.get("texto_devuelto") or frase,
                        frase_origen=frase,
                    )
                )
        return RespuestaContexto(elementos=elementos, advertencias=[])

    return RespuestaContexto(elementos=[], advertencias=[])


async def medir_contextos(
    contextos_dir: Path,
    version: str,
    usar_simulado: bool = True,
    provider: LlmProvider | None = None,
) -> MetricasClasificacion:
    """Ejecuta la medición sobre todos los contextos etiquetados."""
    pares = cargar_contextos_y_esperados(contextos_dir)
    if not pares:
        raise FileNotFoundError(f"No se encontraron pares contexto/esperado en {contextos_dir}")

    metricas_por_contexto = []
    for nombre_archivo, texto, esperados in pares:
        if usar_simulado or provider is None:
            respuesta = crear_respuesta_simulada(texto, version)
        else:
            # Invoca proveedor real con la variable de entorno de prompt configurada
            os.environ["SENTINELS_CONTEXTO_PROMPT_VERSION"] = version
            respuesta = await delimitar_contexto(texto, provider)

        m = evaluar_clasificacion(esperados, respuesta, texto)
        metricas_por_contexto.append(m)

    return combinar_metricas(metricas_por_contexto)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Medición de clasificación por tipo en el contexto (SP9-A06 · RF-32).",
        add_help=False,
    )
    parser.add_argument("-h", "--help", "--ayuda", action="help", help="Muestra este mensaje de ayuda y termina.")
    parser.add_argument(
        "--prompt-version",
        choices=["v1", "v2"],
        default="v2",
        help="Versión de la instrucción a evaluar (v1: original con fallas de tipo, v2: corregida con heurísticas).",
    )
    parser.add_argument(
        "--contextos-dir",
        type=Path,
        default=RAIZ / "docs" / "insumos" / "sprint-09" / "contextos-santiago",
        help="Directorio con los archivos contexto-*.txt y esperado-*.json.",
    )
    parser.add_argument(
        "--guardar",
        type=Path,
        default=None,
        help="Ruta donde guardar el resumen de métricas en formato JSON.",
    )
    parser.add_argument(
        "--real",
        action="store_true",
        help="Llamar al proveedor LLM configurado en el entorno en vez de la simulación determinista.",
    )

    args = parser.parse_args(argv)

    print("=" * 70)
    print("  HERRAMIENTA DE MEDICIÓN DE CLASIFICACIÓN POR TIPO EN EL CONTEXTO  ")
    print("=" * 70)
    print(f"Fecha:              {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Computadora:        {platform.node()} ({platform.system()} {platform.release()})")
    print(f"Versión de Python:  {platform.python_version()}")
    print(f"Versión de Prompt:  {args.prompt_version}")
    print(f"Directorio insumos: {args.contextos_dir}")
    print(f"Modo:               {'Modelo Real (entorno)' if args.real else 'Simulado / Determinista'}")
    print("-" * 70)

    provider = None
    if args.real:
        provider = provider_from_environment()

    metricas = asyncio.run(
        medir_contextos(
            contextos_dir=args.contextos_dir,
            version=args.prompt_version,
            usar_simulado=not args.real,
            provider=provider,
        )
    )

    print("\nMATRIZ DE CONFUSIÓN DE TIPOS (DEVUELTO vs ESPERADO):")
    print(generar_tabla_markdown_matriz(metricas.matriz_confusion))

    print("\nPRECISIÓN («BIEN ÷ MOSTRADOS») POR TIPO:")
    for tipo, p in metricas.precision_por_tipo.items():
        print(f" - {tipo:16s}: {p['aciertos']:2d} / {p['mostrados']:2d} ({p['porcentaje']:5.1f}%)")

    print("\nCUMPLIMIENTO DE METAS RF-32:")
    print(f" - Elementos válidos esperados:    {metricas.total_esperados_validos}")
    print(f" - Elementos válidos recuperados:   {metricas.recuperados_validos}")
    print(f" - Tasa de recuperación (≥ 80.0%):  {metricas.tasa_recuperacion_rf32:.1f}% -> {'CUMPLE' if metricas.tasa_recuperacion_rf32 >= 80.0 else 'FALLA'}")
    print(f" - Elementos mostrados totales:    {metricas.total_mostrados}")
    print(f" - Elementos inventados:           {metricas.inventados}")
    print(f" - Tasa de inventados (≤ 20.0%):    {metricas.tasa_inventados_rf32:.1f}% -> {'CUMPLE' if metricas.tasa_inventados_rf32 <= 20.0 else 'FALLA'}")

    if args.guardar:
        args.guardar.parent.mkdir(parents=True, exist_ok=True)
        args.guardar.write_text(json.dumps(asdict(metricas), indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[OK] Métricas exportadas a {args.guardar}")

    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())

