"""SP8-A06.2 y A06.3 · Revalida con el entorno aislado ENCENDIDO lo que ya respondió el modelo.

No llama al modelo: toma las alternativas guardadas por A06.1 (`--corrida`, JSON de
medir_recomendaciones.py), las valida con Docker (validar_alternativa, el mismo camino que la API)
y recalcula la recomendada con ADR-0011. Además corre la correcta y la saboteada de cada función
del conjunto (AC-S7-04). Sin Docker se niega a correr (nunca reporta números del entorno apagado).

Uso: SANDBOX_ENABLED=true python herramientas/sp08/revalidar_a06.py --corrida <a06.1.json> [<parte2.json> ...] [--salida-json r.json]
"""
import argparse
import json
import os
import platform
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "api"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_recomendaciones as mr  # noqa: E402
from app.ia.service_alternativas import elegir_recomendada, validar_alternativa  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corrida", required=True, nargs="+", help="una o varias corridas (se fusionan como en --combinar)")
    ap.add_argument("--salida-json")
    a = ap.parse_args()
    if os.environ.get("SANDBOX_ENABLED", "").lower() != "true":
        print("SANDBOX_ENABLED no es true: no se revalida nada.")
        return 2
    corridas = [json.loads(Path(c).read_text(encoding="utf-8")) for c in a.corrida]
    corrida = mr.fusionar(corridas) if len(corridas) > 1 else corridas[0]
    ejes = mr.leer_ejes(mr.CORPUS / "LEEME.md")
    carpetas = {c.name: c for c in mr.localizar_conjunto()}
    inicio = datetime.now().isoformat(timespec="seconds")
    resultados, ac = [], []
    for f in corrida["funciones"]:
        prep = mr.preparar(carpetas[f["id"]], ejes)
        nueva = {k: v for k, v in f.items() if k != "alternativas"}
        if "alternativas" in f:
            alts = []
            for alt in f["alternativas"]:
                v = validar_alternativa(prep["archivos"], prep["hallazgo"], alt["diff"])
                alts.append({**alt, "validacion": v,
                             "veredicto": alt.get("revisiones") or alt.get("veredicto")})
            i = elegir_recomendada([{**x, "recomendada": False} for x in alts])
            for x in alts:
                x["recomendada"] = False
            if i is not None:
                alts[i]["recomendada"] = True
            nueva["alternativas"] = alts
            nueva["recomendada"] = alts[i]["id"] if i is not None else mr.NINGUNA
        resultados.append(nueva)
        carpeta = carpetas[f["id"]]
        fila = {"id": f["id"], "esperado": prep["esperado"]}
        for cual in ("correcta", "saboteada"):
            d = carpeta / f"{cual}.diff"
            if d.is_file():
                v = validar_alternativa(prep["archivos"], prep["hallazgo"], d.read_text(encoding="utf-8"))
                fila[cual] = {"estado": v.get("estado"), "rotas": v.get("rotas") or v.get("nombres_fallidos")}
        ac.append(fila)
        print(f["id"], [(x["id"], x["validacion"].get("estado")) for x in nueva.get("alternativas", [])],
              "| correcta:", fila.get("correcta", {}).get("estado"), "| saboteada:", fila.get("saboteada", {}).get("estado"),
              flush=True)
    resumen = mr.resumen_por_eje(resultados)
    salida = {"marca": "SP8-A06.2/A06.3 revalidación con entorno aislado encendido", "de_la_corrida": corrida.get("etiqueta"),
              "modelo": corrida.get("modelo"), "inicio": inicio, "fin": datetime.now().isoformat(timespec="seconds"),
              "maquina": f"{platform.system()} {platform.release()} {platform.machine()} · Python {platform.python_version()}",
              "entorno_aislado": "Docker, python:3.12-slim / sentinels-pytest, --network none, 0.5 CPU, 256 MB",
              "funciones": resultados, "resumen_por_eje": resumen, "ac_s7_04": ac}
    if a.salida_json:
        Path(a.salida_json).write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    print()
    print("| Eje | Funciones | Con respuesta | Alternativas | Cumplen 3 rev. | Conservan | Rompen | No validadas | Con recomendada |")
    print("|---|---|---|---|---|---|---|---|---|")
    for eje, s in resumen.items():
        print(f"| {eje} | {s['funciones']} | {s['con_respuesta']} | {s['alternativas']} | {s['cumplen_3_revisiones']} | "
              f"{s['conservan']} | {s['rompen']} | {s['no_validadas']} | {s['con_recomendada']} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
