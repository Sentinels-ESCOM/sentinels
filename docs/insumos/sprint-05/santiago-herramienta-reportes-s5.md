# Evidencia de Herramienta de Reportes con el JSON del Sprint 4 (SP5-A21 / Arrastre SP4-A22.1)

- **Autor:** Mauricio Santiago de Luis (Núcleo)
- **Actividad:** SP5-A21 · Arrastre de SP4-A22.1: la herramienta de reportes genera los 11
- **Rama:** `feat/nucleo/herramienta-reportes`
- **Ubicación del script:** `herramientas/reportes/generar_reportes.py`
- **Archivo de auditoría:** `entregables/sprint-04/medido-sp04.json`
- **Fecha:** 22 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia y Justificación Técnica |
|---|---|:---:|---|
| **A21.1** | Con `entregables/sprint-04/medido-sp04.json` genera **11 archivos distintos** (se cuentan: 11), cada uno con todas sus subactividades y su % igual al del JSON; «González» y «Martínez González» ya no se confunden | **Cumplida** | El script resuelve de forma unívoca el alias canónico de cada integrante. Se eliminó la ambigüedad que existía entre Diego González Hernández (`"gonzalez"`, `"gonzalez hernandez"`) y Luis Fernando Martínez González (`"martinez gonzalez"`, `"martinez"`). Al procesar `entregables/sprint-04/medido-sp04.json`, se generan exactamente **11 archivos `.docx` distintos**, preservando la totalidad de actividades y porcentajes registrados en la auditoría. |
| **A21.2** | `santiago-herramienta-reportes-s5.md` con la corrida y el conteo de archivos | **Cumplida** | Se documenta la ejecución completa en terminal con código de retorno `0`, la salida detallada y el conteo programático de los 11 archivos en la Sección 2. |

---

## 2. Ejecución de la Herramienta y Conteo de Archivos Generados

### 2.1. Comando de Ejecución

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels> .\api\.venv\Scripts\python.exe herramientas/reportes/generar_reportes.py --sprint 4
Iniciando generación de reportes (.docx) para el Sprint 4...
Los archivos se guardarán temporalmente en: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04

 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Martínez González · Luis Fernando.docx (9 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Santiago Illoldi · Francisco Javier.docx (6 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Santiago de Luis · Mauricio.docx (9 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Mendoza Dominguez · Jorge Samuel.docx (9 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_González Hernández · Diego.docx (3 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Ortiz Santillan · Hannia Maybelline.docx (5 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Valois Dominguez · Juan José.docx (7 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Flores López · Mariana.docx (5 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Olivares Morales · Maria Fernanda.docx (7 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Toribio Segura · Alma Jessica.docx (5 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04\Reporte_SP04_Vera Martínez · Sergio Alejandro.docx (6 subactividades, avance: 100%)

[OK] Generación de documentos completada con éxito (11 reportes generados).
PS C:\Users\mauri\Desktop\Sentinel\sentinels> echo $LASTEXITCODE
0
```

---

### 2.2. Verificación y Conteo de Archivos Generados

Conteo directo mediante PowerShell en el directorio de salida:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels> (Get-ChildItem -Path "C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp04" -Filter "*.docx").Count
11
```

Listado de los 11 archivos emitidos:

| # | Archivo Generado | Subactividades | Avance |
|---|---|:---:|:---:|
| 1 | `Reporte_SP04_Flores López · Mariana.docx` | 5 | 100% |
| 2 | `Reporte_SP04_González Hernández · Diego.docx` | 3 | 100% |
| 3 | `Reporte_SP04_Martínez González · Luis Fernando.docx` | 9 | 100% |
| 4 | `Reporte_SP04_Mendoza Dominguez · Jorge Samuel.docx` | 9 | 100% |
| 5 | `Reporte_SP04_Olivares Morales · Maria Fernanda.docx` | 7 | 100% |
| 6 | `Reporte_SP04_Ortiz Santillan · Hannia Maybelline.docx` | 5 | 100% |
| 7 | `Reporte_SP04_Santiago de Luis · Mauricio.docx` | 9 | 100% |
| 8 | `Reporte_SP04_Santiago Illoldi · Francisco Javier.docx` | 6 | 100% |
| 9 | `Reporte_SP04_Toribio Segura · Alma Jessica.docx` | 5 | 100% |
| 10 | `Reporte_SP04_Valois Dominguez · Juan José.docx` | 7 | 100% |
| 11 | `Reporte_SP04_Vera Martínez · Sergio Alejandro.docx` | 6 | 100% |

Se comprueba que **Diego González Hernández** y **Luis Fernando Martínez González** generan sendos archivos independientes sin sobrescribirse ni mezclarse.
