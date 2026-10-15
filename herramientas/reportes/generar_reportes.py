from __future__ import annotations

import argparse
import json
import sys
import os
import tempfile

try:
    from docx import Document
    from docx.shared import RGBColor, Pt
except ImportError:
    print("Error: La librería 'python-docx' no está instalada.", file=sys.stderr)
    print("Por favor instálala ejecutando: pip install python-docx", file=sys.stderr)
    sys.exit(1)

def cargar_mediciones(sprint_num: int | None, json_path: str | None = None) -> dict:
    """Lee el archivo medido-spNN.json correspondiente al sprint o la ruta especificada."""
    if json_path:
        ruta_archivo = os.path.abspath(json_path)
        nombre_archivo = os.path.basename(json_path)
    elif sprint_num is not None:
        nombre_archivo = f"medido-sp{sprint_num:02d}.json"
        # Busca primero junto al script o en el directorio de trabajo actual
        ruta_script = os.path.join(os.path.dirname(__file__), nombre_archivo)
        if os.path.exists(ruta_script):
            ruta_archivo = ruta_script
        else:
            ruta_archivo = os.path.abspath(nombre_archivo)
    else:
        print("Error: Se debe especificar el número de sprint (--sprint) o la ruta del archivo (--json-path).", file=sys.stderr)
        sys.exit(1)
    
    if not os.path.exists(ruta_archivo):
        print(f"Error: No se encontró el archivo de mediciones '{nombre_archivo}' en {ruta_archivo}", file=sys.stderr)
        sys.exit(1)
        
    try:
        with open(ruta_archivo, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: El archivo '{nombre_archivo}' no tiene un formato JSON válido. Detalle: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error inesperado al intentar leer '{nombre_archivo}': {e}", file=sys.stderr)
        sys.exit(1)

def extraer_integrantes(mediciones: dict) -> dict:
    """Extrae el diccionario de integrantes soportando estructura anidada en 'por_persona' o directa."""
    if not isinstance(mediciones, dict):
        print("Error: El JSON de mediciones debe ser un diccionario.", file=sys.stderr)
        sys.exit(1)

    # Si contiene la clave 'por_persona' (formato real de auditoría)
    if "por_persona" in mediciones and isinstance(mediciones["por_persona"], dict):
        return {k: v for k, v in mediciones["por_persona"].items() if not k.startswith("_") and isinstance(v, dict)}

    # Variantes anidadas comunes
    if "personas" in mediciones and isinstance(mediciones["personas"], dict):
        return {k: v for k, v in mediciones["personas"].items() if not k.startswith("_") and isinstance(v, dict)}

    if "integrantes" in mediciones and isinstance(mediciones["integrantes"], dict):
        return {k: v for k, v in mediciones["integrantes"].items() if not k.startswith("_") and isinstance(v, dict)}

    # Estructura plana en la raíz (filtrando _meta y claves no dictionary)
    return {k: v for k, v in mediciones.items() if not k.startswith("_") and isinstance(v, dict)}

def generar_reportes(sprint_num: int, mediciones: dict):
    """Genera los reportes .docx para cada integrante filtrando y formateando según las reglas."""
    directorio_salida = os.path.join(tempfile.gettempdir(), f"sentinels_reportes_sp{sprint_num:02d}")
    os.makedirs(directorio_salida, exist_ok=True)
    
    datos_integrantes = extraer_integrantes(mediciones)
    
    if not datos_integrantes:
        print("Error: No se encontraron datos de integrantes válidos en el archivo de mediciones.", file=sys.stderr)
        sys.exit(1)
        
    print(f"Iniciando generación de reportes (.docx) para el Sprint {sprint_num}...")
    print(f"Los archivos se guardarán temporalmente en: {directorio_salida}\n")
    
    total_documentos = 0
    total_subactividades = 0
    
    for integrante, info in datos_integrantes.items():
        doc = Document()
        
        doc.add_heading(f"Reporte Individual - Sprint {sprint_num}", 0)
        doc.add_paragraph(f"Integrante: {integrante}")
        
        # Regla: No inventar roles, usar lo que dice el JSON exactamente
        if "rol" in info:
            doc.add_paragraph(f"Rol: {info['rol']}")
            
        # Regla: Fecha límite institucional (Sprint 3: 13-oct; Sprint 4: 20-oct)
        fecha_limite = "Martes 20 de octubre a las 07:00" if sprint_num == 4 else "Martes 13 de octubre a las 07:00"
        doc.add_paragraph(f"Fecha límite de entrega institucional: {fecha_limite}").bold = True
        
        actividades_procesadas = 0
        
        # Formato real: integrante -> actividades[] -> subactividades[]
        actividades = info.get("actividades", [])
        if not actividades and "subactividades" in info:
            # Compatibilidad con formato plano previo
            actividades = [{"subactividades": info.get("subactividades", [])}]
            
        for act in actividades:
            act_id = act.get("id")
            if act_id == "SP2-EXTRA":
                continue
            if act_id:
                act_desc = act.get("descripcion")
                titulo_act = f"Actividad: {act_id} - {act_desc}" if act_desc else f"Actividad: {act_id}"
                doc.add_heading(titulo_act, level=1)
                
            subactividades = act.get("subactividades", [])
            for sub in subactividades:
                sub_id = sub.get("id", "ID_DESCONOCIDO")
                
                # Regla: Omitir completamente cualquier actividad llamada "SP2-EXTRA"
                if sub_id == "SP2-EXTRA":
                    continue
                    
                desc = sub.get("descripcion", "Sin descripción")
                pct = sub.get("porcentaje", 0)
                
                doc.add_heading(f"Subactividad: {sub_id}", level=2)
                doc.add_paragraph(f"Descripción: {desc}")
                doc.add_paragraph(f"Porcentaje reportado: {pct}%")
                
                # Regla: Mensaje descriptivo y recomendaciones de evidencia
                p_rec = doc.add_paragraph()
                r_rec = p_rec.add_run(
                    "Recomendaciones de evidencia: Toma una captura de tu terminal mostrando el comando "
                    "ejecutado y su salida en verde (ej. pytest o npm run build), una captura de tu Pull "
                    "Request en GitHub abierto, o tu código en VS Code mostrando el commit. IMPORTANTE: "
                    "Revisa que no haya contraseñas, correos, ni tokens (como LLM_API_KEY) visibles en la imagen."
                )
                r_rec.italic = True
                r_rec.font.color.rgb = RGBColor(128, 128, 128)
                
                # Regla: Recuadro de captura explícito
                table = doc.add_table(rows=1, cols=1)
                table.style = 'Table Grid'
                cell = table.cell(0, 0)
                p_cell = cell.paragraphs[0]
                r_cell = p_cell.add_run("\n\n[ PEGA TU CAPTURA DE EVIDENCIA AQUÍ ]\n\n")
                r_cell.font.color.rgb = RGBColor(180, 180, 180)
                p_cell.alignment = 1 # Center alignment
                
                doc.add_paragraph("\n") # Espaciado entre subactividades
                actividades_procesadas += 1
                
        # Validación: si un integrante no tiene subactividades válidas, se rechaza
        if actividades_procesadas == 0:
            print(f"Error: El integrante '{integrante}' tiene 0 subactividades procesadas.", file=sys.stderr)
            sys.exit(1)
            
        ruta_docx = os.path.join(directorio_salida, f"Reporte_SP{sprint_num:02d}_{integrante}.docx")
        try:
            doc.save(ruta_docx)
            print(f" -> Generado: {ruta_docx} ({actividades_procesadas} subactividades)")
            total_documentos += 1
            total_subactividades += actividades_procesadas
        except Exception as e:
            print(f"Error crítico al guardar el reporte de {integrante}: {e}", file=sys.stderr)
            sys.exit(1)
            
    if total_documentos == 0 or total_subactividades == 0:
        print("Error: No se procesó ninguna subactividad válida en los reportes.", file=sys.stderr)
        sys.exit(1)
        
    print(f"\n✅ Generación de documentos completada con éxito ({total_documentos} reportes generados).")

def main():
    parser = argparse.ArgumentParser(description="Generador de reportes individuales (.docx) para Sentinels.")
    parser.add_argument("--sprint", type=int, default=None, help="Número del sprint (ej. 3)")
    parser.add_argument("--json-path", type=str, default=None, help="Ruta explícita al archivo JSON de mediciones (opcional)")
    
    args = parser.parse_args()
    
    if args.sprint is not None and args.sprint <= 0:
        print("Error lógico: El número de sprint debe ser mayor a 0.", file=sys.stderr)
        sys.exit(1)
        
    mediciones = cargar_mediciones(args.sprint, args.json_path)
    
    sprint_num = args.sprint
    if sprint_num is None:
        if isinstance(mediciones, dict) and "_meta" in mediciones and isinstance(mediciones["_meta"], dict):
            sprint_num = mediciones["_meta"].get("sprint")
        if sprint_num is None:
            print("Error: Debe especificar el número de sprint con --sprint.", file=sys.stderr)
            sys.exit(1)
            
    generar_reportes(sprint_num, mediciones)

if __name__ == "__main__":
    main()
