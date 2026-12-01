# Evidencia de Herramienta de Reportes con el JSON Real (SP4-A22)

**Autor:** Mauricio Santiago de Luis  
**Actividad:** SP4-A22 · Arrastre de SP3-A33.2 y .5: la herramienta de reportes lee el JSON real  
**Subequipo:** Núcleo (voluntario)  
**Rama:** `feat/nucleo/herramienta-reportes`  
**Ubicación del script:** `herramientas/reportes/generar_reportes.py`  
**Documentación de la herramienta:** `herramientas/reportes/LEEME.md`  
**Fecha:** 15 de octubre de 2026  

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia / Implementación |
|---|---|:---:|---|
| **A22.1** | Con `entregables/sprint-03/medido-sp03.json` genera **11 reportes**, cada uno con **todas** sus subactividades y su % igual al del JSON | **Cumplida** | La función `resolver_ruta_mediciones` localiza automáticamente `entregables/sprint-03/medido-sp03.json` (o recibe `--json-path`), procesa la clave de auditoría `por_persona` e implementa resolución canónica de integrantes y alias (mapeando identificadores como `toribio` o `jessica` directamente a `Toribio Segura · Alma Jessica` y asociando actividades tanto locales como del catálogo global). Genera los 11 archivos individuales en formato `.docx` en el directorio temporal del sistema (`sentinels_reportes_sp03/`). Cada documento incluye el porcentaje global del integrante, el porcentaje por actividad, todas sus subactividades con su porcentaje exacto y un recuadro de evidencia por subactividad. |
| **A22.2** | Con un JSON roto o una persona sin actividades termina con código distinto de 0 (`ExitCode != 0`) y lo dice; `santiago-herramienta-reportes.md` con las dos corridas | **Cumplida** | Antes de escribir ningún documento `.docx`, el script valida el esquema sintáctico del JSON y comprueba que todos los integrantes tengan al menos una subactividad válida (excluyendo `SP2-EXTRA`). Ante un JSON malformado o un integrante con `0` subactividades, informa la causa exacta en `stderr` y termina con `sys.exit(1)`. |

---

## 2. Corrida Exitosa con el JSON Real (`entregables/sprint-03/medido-sp03.json`)

Se ejecutó la herramienta invocando `--sprint 3` con el archivo de auditoría del Sprint 3 en `entregables/sprint-03/medido-sp03.json`. A continuación se presenta la salida en terminal donde se comprueba la generación de los 11 reportes individuales con sus subactividades y porcentajes exactos, finalizando con código `0`:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels> python herramientas/reportes/generar_reportes.py --sprint 3
Iniciando generación de reportes (.docx) para el Sprint 3...
Los archivos se guardarán temporalmente en: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03

 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Martínez González · Luis Fernando.docx (4 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Santiago Illoldi · Francisco Javier.docx (3 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Santiago de Luis · Mauricio.docx (13 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Mendoza Dominguez · Jorge Samuel.docx (3 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_González Hernández · Diego.docx (4 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Ortiz Santillan · Hannia Maybelline.docx (3 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Valois Dominguez · Juan José.docx (3 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Flores López · Mariana.docx (4 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Olivares Morales · Maria Fernanda.docx (3 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Toribio Segura · Alma Jessica.docx (4 subactividades, avance: 100%)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Vera Martínez · Sergio Alejandro.docx (4 subactividades, avance: 100%)

[OK] Generación de documentos completada con éxito (11 reportes generados).
PS C:\Users\mauri\Desktop\Sentinel\sentinels> echo $LASTEXITCODE
0
```

---

## 3. Corridas con Errores Controlados (Código Distinto de 0)

### 3.1. Caso 1: Archivo JSON Roto / Malformado
Al procesar un archivo con errores sintácticos de JSON (`json_malformado.json`), la herramienta detecta la anomalía, informa el detalle del error en `stderr` y termina con código de salida `1`:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels> python herramientas/reportes/generar_reportes.py --sprint 3 --json-path "$env:TEMP\json_malformado.json"
Error: El archivo 'json_malformado.json' no tiene un formato JSON válido. Detalle: Expecting property name enclosed in double quotes: line 1 column 20 (char 19)
PS C:\Users\mauri\Desktop\Sentinel\sentinels> echo $LASTEXITCODE
1
```

### 3.2. Caso 2: Persona sin Actividades (0 Subactividades Válidas)
Si el archivo contiene un integrante sin actividades o con una lista vacía de subactividades (`persona_sin_act.json`), la validación previa aborta antes de emitir archivos parciales e indica en `stderr` qué integrante incumple la estructura, finalizando con código de salida `1`:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels> python herramientas/reportes/generar_reportes.py --sprint 3 --json-path "$env:TEMP\persona_sin_act.json"
Error: El integrante 'Persona Vacia' tiene 0 subactividades procesadas.
PS C:\Users\mauri\Desktop\Sentinel\sentinels> echo $LASTEXITCODE
1
```
