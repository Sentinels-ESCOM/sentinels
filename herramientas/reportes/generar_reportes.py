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

def cargar_mediciones(sprint_num: int) -> dict:
    """Lee el archivo medido-spNN.json correspondiente al sprint."""
    nombre_archivo = f"medido-sp{sprint_num:02d}.json"
    ruta_archivo = os.path.join(os.path.dirname(__file__), nombre_archivo)
    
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

def generar_reportes(sprint_num: int, mediciones: dict):
    """Genera los reportes .docx para cada integrante filtrando y formateando según las reglas."""
    directorio_salida = os.path.join(tempfile.gettempdir(), f"sentinels_reportes_sp{sprint_num:02d}")
    os.makedirs(directorio_salida, exist_ok=True)
    
    print(f"Iniciando generación de reportes (.docx) para el Sprint {sprint_num}...")
    print(f"Los archivos se guardarán temporalmente en: {directorio_salida}\n")
    
    for integrante, info in mediciones.items():
        doc = Document()
        
        doc.add_heading(f"Reporte Individual - Sprint {sprint_num}", 0)
        doc.add_paragraph(f"Integrante: {integrante}")
        
        # Regla: No inventar roles, usar lo que dice el JSON exactamente
        if "rol" in info:
            doc.add_paragraph(f"Rol: {info['rol']}")
            
        # Regla: Fecha límite institucional
        doc.add_paragraph("Fecha límite de entrega institucional: Martes 13 de octubre a las 07:00").bold = True
        
        subactividades = info.get("subactividades", [])
        actividades_procesadas = 0
        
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
            
        ruta_docx = os.path.join(directorio_salida, f"Reporte_SP{sprint_num:02d}_{integrante}.docx")
        try:
            doc.save(ruta_docx)
            print(f" -> Generado: {ruta_docx} ({actividades_procesadas} subactividades)")
        except Exception as e:
            print(f"Error crítico al guardar el reporte de {integrante}: {e}", file=sys.stderr)
            sys.exit(1)
            
    print("\n✅ Generación de documentos completada con éxito.")

def main():
    parser = argparse.ArgumentParser(description="Generador de reportes individuales (.docx) para Sentinels.")
    parser.add_argument("--sprint", type=int, required=True, help="Número del sprint (ej. 3)")
    
    args = parser.parse_args()
    sprint_num = args.sprint
    
    if sprint_num <= 0:
        print("Error lógico: El número de sprint debe ser mayor a 0.", file=sys.stderr)
        sys.exit(1)
        
    mediciones = cargar_mediciones(sprint_num)
    generar_reportes(sprint_num, mediciones)

if __name__ == "__main__":
    main()
