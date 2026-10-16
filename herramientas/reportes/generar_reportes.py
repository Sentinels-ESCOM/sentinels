from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from typing import Any

try:
    from docx import Document
    from docx.shared import RGBColor
except ImportError:
    print("Error: La librería 'python-docx' no está instalada.", file=sys.stderr)
    print("Instálala ejecutando: pip install python-docx", file=sys.stderr)
    sys.exit(1)

CLAVES_METADATOS = {
    "_meta",
    "meta",
    "sprint",
    "fecha",
    "fecha_corte",
    "auditor",
    "resumen",
    "totales",
    "promedio",
    "promedio_sprint",
    "actividades",
    "asistencia",
}


def resolver_ruta_mediciones(sprint_num: int | None, json_path: str | None = None) -> tuple[str, str]:
    """Resuelve la ruta al archivo medido-spNN.json buscando en las ubicaciones estándar."""
    if json_path:
        ruta_archivo = os.path.abspath(json_path)
        nombre_archivo = os.path.basename(json_path)
        return ruta_archivo, nombre_archivo

    if sprint_num is None:
        print(
            "Error: Se debe especificar el número de sprint (--sprint) o la ruta del archivo (--json-path).",
            file=sys.stderr,
        )
        sys.exit(1)

    nombre_archivo = f"medido-sp{sprint_num:02d}.json"
    dir_script = os.path.dirname(os.path.abspath(__file__))
    raiz_repo = os.path.abspath(os.path.join(dir_script, "..", ".."))

    candidatos = [
        os.path.abspath(os.path.join("entregables", f"sprint-{sprint_num:02d}", nombre_archivo)),
        os.path.join(raiz_repo, "entregables", f"sprint-{sprint_num:02d}", nombre_archivo),
        os.path.join(dir_script, nombre_archivo),
        os.path.abspath(nombre_archivo),
        os.path.join(tempfile.gettempdir(), nombre_archivo),
    ]

    for candidato in candidatos:
        if os.path.exists(candidato):
            return candidato, nombre_archivo

    return candidatos[0], nombre_archivo


def cargar_mediciones(sprint_num: int | None, json_path: str | None = None) -> dict[str, Any]:
    """Lee y valida sintácticamente el archivo JSON de mediciones."""
    ruta_archivo, nombre_archivo = resolver_ruta_mediciones(sprint_num, json_path)

    if not os.path.exists(ruta_archivo):
        print(
            f"Error: No se encontró el archivo de mediciones '{nombre_archivo}' en {ruta_archivo}",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        with open(ruta_archivo, "r", encoding="utf-8") as f:
            datos = json.load(f)
    except json.JSONDecodeError as e:
        print(
            f"Error: El archivo '{nombre_archivo}' no tiene un formato JSON válido. Detalle: {e}",
            file=sys.stderr,
        )
        sys.exit(1)
    except Exception as e:
        print(f"Error inesperado al intentar leer '{nombre_archivo}': {e}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(datos, dict):
        print(
            f"Error: La raíz del archivo '{nombre_archivo}' debe ser un objeto JSON (diccionario).",
            file=sys.stderr,
        )
        sys.exit(1)

    return datos


def extraer_porcentaje(elemento: dict[str, Any], predeterminado: int | float | None = 0) -> int | float | None:
    """Obtiene el porcentaje numérico de una persona, actividad o subactividad sin inventar valores."""
    for clave in ("porcentaje", "pct", "avance", "cumplimiento", "%", "porcentaje_global"):
        if clave in elemento and isinstance(elemento[clave], (int, float)) and not isinstance(elemento[clave], bool):
            valor = elemento[clave]
            return int(valor) if isinstance(valor, float) and valor.is_integer() else valor

    for clave_bool in ("hecho", "hecha", "cumplida", "cumple", "completada", "ok"):
        if clave_bool in elemento and isinstance(elemento[clave_bool], bool):
            return 100 if elemento[clave_bool] else 0

    if "estado" in elemento and isinstance(elemento["estado"], str):
        estado_limpio = elemento["estado"].strip().lower()
        if estado_limpio in ("hecho", "hecha", "cumplida", "cumple", "100%", "aprobado", "ok", "✓"):
            return 100
        if estado_limpio in ("no hecho", "no hecha", "pendiente", "0%", "✗"):
            return 0

    return predeterminado


def _convertir_lista_personas(lista: list[Any]) -> dict[str, dict[str, Any]]:
    resultado: dict[str, dict[str, Any]] = {}
    for item in lista:
        if not isinstance(item, dict):
            continue
        nombre = (
            item.get("nombre")
            or item.get("integrante")
            or item.get("persona")
            or item.get("quien")
            or item.get("responsable")
        )
        if isinstance(nombre, str) and nombre.strip():
            resultado[nombre.strip()] = item
    return resultado


def extraer_integrantes(mediciones: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Extrae el diccionario de integrantes soportando 'por_persona', 'personas', 'integrantes' o raíz."""
    for clave_contenedor in ("por_persona", "personas", "integrantes"):
        if clave_contenedor in mediciones:
            contenedor = mediciones[clave_contenedor]
            if isinstance(contenedor, dict):
                return {
                    k: v
                    for k, v in contenedor.items()
                    if not k.startswith("_") and isinstance(v, dict)
                }
            if isinstance(contenedor, list):
                return _convertir_lista_personas(contenedor)

    return {
        k: v
        for k, v in mediciones.items()
        if not k.startswith("_") and k not in CLAVES_METADATOS and isinstance(v, dict)
    }


def normalizar_subactividades(raw_subs: Any) -> list[dict[str, Any]]:
    """Normaliza la colección de subactividades (lista o diccionario) omitiendo SP2-EXTRA."""
    lista_normalizada: list[dict[str, Any]] = []

    if isinstance(raw_subs, dict):
        items_iter = []
        for sub_id, sub_val in raw_subs.items():
            if isinstance(sub_val, dict):
                copia = dict(sub_val)
                copia.setdefault("id", str(sub_id))
                items_iter.append(copia)
            elif isinstance(sub_val, bool):
                items_iter.append({"id": str(sub_id), "descripcion": str(sub_id), "porcentaje": 100 if sub_val else 0})
            elif isinstance(sub_val, (int, float)):
                items_iter.append({"id": str(sub_id), "descripcion": str(sub_id), "porcentaje": sub_val})
    elif isinstance(raw_subs, list):
        items_iter = [item for item in raw_subs if isinstance(item, dict)]
    else:
        items_iter = []

    for sub in items_iter:
        sub_id = str(sub.get("id") or sub.get("codigo") or sub.get("sub") or "ID_DESCONOCIDO").strip()
        if sub_id == "SP2-EXTRA":
            continue
        desc = (
            sub.get("descripcion")
            or sub.get("titulo")
            or sub.get("criterio")
            or sub.get("condicion")
            or "Sin descripción"
        )
        pct = extraer_porcentaje(sub, predeterminado=0)
        lista_normalizada.append(
            {
                "id": sub_id,
                "descripcion": str(desc),
                "porcentaje": pct if pct is not None else 0,
            }
        )

    return lista_normalizada


def normalizar_actividades_integrante(
    integrante: str,
    info: dict[str, Any],
    mediciones_raiz: dict[str, Any],
) -> list[dict[str, Any]]:
    """Normaliza las actividades y subactividades de un integrante desde su nodo o desde el mapa global."""
    raw_acts = info.get("actividades")
    catalogo_global = mediciones_raiz.get("actividades")

    actividades_brutas: list[dict[str, Any]] = []

    if isinstance(raw_acts, dict):
        for act_id, act_val in raw_acts.items():
            if isinstance(act_val, dict):
                copia = dict(act_val)
                copia.setdefault("id", str(act_id))
                actividades_brutas.append(copia)
    elif isinstance(raw_acts, list):
        for item in raw_acts:
            if isinstance(item, dict):
                actividades_brutas.append(item)
            elif isinstance(item, str) and isinstance(catalogo_global, dict) and item in catalogo_global:
                act_global = catalogo_global[item]
                if isinstance(act_global, dict):
                    copia = dict(act_global)
                    copia.setdefault("id", item)
                    actividades_brutas.append(copia)

    if not actividades_brutas and "subactividades" in info:
        actividades_brutas = [{"id": None, "descripcion": None, "subactividades": info.get("subactividades", [])}]

    if not actividades_brutas and isinstance(catalogo_global, (dict, list)):
        iter_global = (
            [dict(v, id=v.get("id", k)) for k, v in catalogo_global.items() if isinstance(v, dict)]
            if isinstance(catalogo_global, dict)
            else [v for v in catalogo_global if isinstance(v, dict)]
        )
        for act_g in iter_global:
            resp = str(act_g.get("responsable") or act_g.get("persona") or act_g.get("quien") or "")
            if resp and (resp == integrante or resp in integrante or integrante in resp):
                actividades_brutas.append(act_g)

    actividades_normalizadas: list[dict[str, Any]] = []
    for act in actividades_brutas:
        act_id = act.get("id") or act.get("codigo")
        if act_id == "SP2-EXTRA":
            continue
        subs = normalizar_subactividades(act.get("subactividades", []))
        if not subs:
            continue

        pct_act = extraer_porcentaje(act, predeterminado=None)
        if pct_act is None:
            promedio_act = sum(s["porcentaje"] for s in subs) / len(subs)
            pct_act = int(promedio_act) if promedio_act.is_integer() else round(promedio_act, 1)

        act_desc = act.get("descripcion") or act.get("titulo") or act.get("nombre")
        actividades_normalizadas.append(
            {
                "id": str(act_id) if act_id else None,
                "descripcion": str(act_desc) if act_desc else None,
                "porcentaje": pct_act,
                "subactividades": subs,
            }
        )

    return actividades_normalizadas


def obtener_fecha_limite(sprint_num: int, mediciones: dict[str, Any]) -> str:
    """Obtiene la fecha límite institucional del sprint."""
    if isinstance(mediciones.get("_meta"), dict) and mediciones["_meta"].get("fecha_limite"):
        return str(mediciones["_meta"]["fecha_limite"])
    fechas_por_sprint = {
        3: "Martes 13 de octubre a las 07:00",
        4: "Martes 20 de octubre a las 07:00",
    }
    return fechas_por_sprint.get(sprint_num, f"Martes del Sprint {sprint_num} a las 07:00")


def generar_reportes(sprint_num: int, mediciones: dict[str, Any]) -> None:
    """Valida íntegramente los datos y genera los reportes .docx para cada integrante."""
    datos_integrantes = extraer_integrantes(mediciones)

    if not datos_integrantes:
        print(
            "Error: No se encontraron datos de integrantes válidos en el archivo de mediciones.",
            file=sys.stderr,
        )
        sys.exit(1)

    plan_generacion: list[tuple[str, dict[str, Any], list[dict[str, Any]], int | float]] = []

    for integrante, info in datos_integrantes.items():
        actividades = normalizar_actividades_integrante(integrante, info, mediciones)
        total_subs_persona = sum(len(a["subactividades"]) for a in actividades)
        if total_subs_persona == 0:
            print(
                f"Error: El integrante '{integrante}' tiene 0 subactividades procesadas.",
                file=sys.stderr,
            )
            sys.exit(1)

        pct_persona = extraer_porcentaje(info, predeterminado=None)
        if pct_persona is None:
            todos_pct = [s["porcentaje"] for a in actividades for s in a["subactividades"]]
            prom = sum(todos_pct) / len(todos_pct)
            pct_persona = int(prom) if prom.is_integer() else round(prom, 1)

        plan_generacion.append((integrante, info, actividades, pct_persona))

    directorio_salida = os.path.join(tempfile.gettempdir(), f"sentinels_reportes_sp{sprint_num:02d}")
    os.makedirs(directorio_salida, exist_ok=True)

    print(f"Iniciando generación de reportes (.docx) para el Sprint {sprint_num}...")
    print(f"Los archivos se guardarán temporalmente en: {directorio_salida}\n")

    fecha_limite = obtener_fecha_limite(sprint_num, mediciones)
    total_documentos = 0
    total_subactividades = 0

    for integrante, info, actividades, pct_persona in plan_generacion:
        doc = Document()

        doc.add_heading(f"Reporte Individual - Sprint {sprint_num}", 0)
        doc.add_paragraph(f"Integrante: {integrante}")

        if "rol" in info and info["rol"]:
            doc.add_paragraph(f"Rol: {info['rol']}")

        doc.add_paragraph(f"Porcentaje global en el sprint: {pct_persona}%")

        asistencia = info.get("asistencia", info.get("porcentaje_asistencia"))
        if isinstance(asistencia, (int, float)) and not isinstance(asistencia, bool):
            doc.add_paragraph(f"Porcentaje de asistencia: {asistencia}%")

        p_fecha = doc.add_paragraph()
        run_fecha = p_fecha.add_run(f"Fecha límite de entrega institucional: {fecha_limite}")
        run_fecha.bold = True

        actividades_procesadas = 0

        for act in actividades:
            act_id = act["id"]
            act_desc = act["descripcion"]
            act_pct = act["porcentaje"]

            if act_id:
                titulo_act = (
                    f"Actividad: {act_id} - {act_desc} ({act_pct}%)"
                    if act_desc
                    else f"Actividad: {act_id} ({act_pct}%)"
                )
                doc.add_heading(titulo_act, level=1)

            for sub in act["subactividades"]:
                sub_id = sub["id"]
                desc = sub["descripcion"]
                pct = sub["porcentaje"]

                doc.add_heading(f"Subactividad: {sub_id}", level=2)
                doc.add_paragraph(f"Descripción: {desc}")
                doc.add_paragraph(f"Porcentaje reportado: {pct}%")

                p_rec = doc.add_paragraph()
                r_rec = p_rec.add_run(
                    "Recomendaciones de evidencia: Toma una captura de tu terminal mostrando el comando "
                    "ejecutado y su salida en verde (ej. pytest o npm run build), una captura de tu Pull "
                    "Request en GitHub abierto, o tu código en VS Code mostrando el commit. IMPORTANTE: "
                    "Revisa que no haya contraseñas, correos, ni tokens (como LLM_API_KEY) visibles en la imagen."
                )
                r_rec.italic = True
                r_rec.font.color.rgb = RGBColor(128, 128, 128)

                table = doc.add_table(rows=1, cols=1)
                table.style = "Table Grid"
                cell = table.cell(0, 0)
                p_cell = cell.paragraphs[0]
                r_cell = p_cell.add_run("\n\n[ PEGA TU CAPTURA DE EVIDENCIA AQUÍ ]\n\n")
                r_cell.font.color.rgb = RGBColor(180, 180, 180)
                p_cell.alignment = 1

                doc.add_paragraph("\n")
                actividades_procesadas += 1

        ruta_docx = os.path.join(directorio_salida, f"Reporte_SP{sprint_num:02d}_{integrante}.docx")
        try:
            doc.save(ruta_docx)
            print(
                f" -> Generado: {ruta_docx} ({actividades_procesadas} subactividades, avance: {pct_persona}%)"
            )
            total_documentos += 1
            total_subactividades += actividades_procesadas
        except Exception as e:
            print(f"Error crítico al guardar el reporte de {integrante}: {e}", file=sys.stderr)
            sys.exit(1)

    if total_documentos == 0 or total_subactividades == 0:
        print("Error: No se procesó ninguna subactividad válida en los reportes.", file=sys.stderr)
        sys.exit(1)

    print(f"\n[OK] Generación de documentos completada con éxito ({total_documentos} reportes generados).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generador de reportes individuales (.docx) para Sentinels."
    )
    parser.add_argument("--sprint", type=int, default=None, help="Número del sprint (ej. 3 o 4)")
    parser.add_argument(
        "--json-path",
        "--json",
        dest="json_path",
        type=str,
        default=None,
        help="Ruta explícita al archivo JSON de mediciones (opcional)",
    )
    parser.add_argument(
        "archivo_posicional",
        nargs="?",
        default=None,
        help="Ruta opcional al archivo JSON de mediciones pasada como argumento posicional",
    )

    args = parser.parse_args()
    ruta_json = args.json_path or args.archivo_posicional

    if args.sprint is not None and args.sprint <= 0:
        print("Error lógico: El número de sprint debe ser mayor a 0.", file=sys.stderr)
        sys.exit(1)

    mediciones = cargar_mediciones(args.sprint, ruta_json)

    sprint_num = args.sprint
    if sprint_num is None:
        if isinstance(mediciones.get("_meta"), dict):
            sprint_num = mediciones["_meta"].get("sprint")
        elif isinstance(mediciones.get("sprint"), int):
            sprint_num = mediciones.get("sprint")
        if sprint_num is None:
            print("Error: Debe especificar el número de sprint con --sprint.", file=sys.stderr)
            sys.exit(1)

    generar_reportes(int(sprint_num), mediciones)


if __name__ == "__main__":
    main()
