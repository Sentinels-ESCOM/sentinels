# Evidencia de Herramienta de Reportes Individuales (SP3-A33)

**Autor:** Mauricio Santiago de Luis  
**Actividad:** SP3-A33 · Herramienta de reportes individuales, reubicada (coordinación)  
**Rama:** `feat/nucleo/herramienta-reportes`  
**Ubicación del script:** `herramientas/reportes/generar_reportes.py`

---

## 1. Cumplimiento de Criterios de Aceptación (A33.1 a A33.5)

| Criterio | Descripción en LEEME.md | Estado | Implementación / Justificación |
|---|---|:---:|---|
| **A33.1** | Vive en `herramientas/reportes/` del repo y **no toca** `.gitignore` ni `docs/reportes/` (carpeta reservada) | **Cumplido** | El archivo vive exclusivamente en `herramientas/reportes/generar_reportes.py`. No se realizaron modificaciones a `.gitignore` y se respeta `docs/reportes/` como carpeta reservada sin escribir artefactos en ella. |
| **A33.2** | Los % y las actividades **se leen** de `medido-spNN.json` (auditoría dominical); **cero % ni evidencias escritos en el código** | **Cumplido** | La función `cargar_mediciones` resuelve y carga dinámicamente `medido-sp{sprint_num:02d}.json` o la ruta provista en `--json-path`. La función `extraer_integrantes` soporta tanto la clave de auditoría `por_persona` como estructuras planas, omite `_meta` y procesa la jerarquía real `integrante -> actividades[] -> subactividades[]`. El código fuente no contiene porcentajes, actividades ni evidencias codificadas de manera fija. |
| **A33.3** | `--sprint 3` funciona de verdad (sin rutas fijas de la máquina); escribe en una carpeta ignorada por git | **Cumplido** | Se procesan los argumentos `--sprint` y `--json-path` mediante `argparse`. Las rutas de guardado se gestionan mediante `tempfile.gettempdir()`, ubicando los documentos `.docx` en el directorio temporal del sistema operativo, fuera del árbol rastreado por git. |
| **A33.4** | Un recuadro de captura **por subactividad**; sin `SP2-EXTRA`, sin roles inventados; fecha límite = la del LEEME | **Cumplido** | Se crea una tabla con estilo `Table Grid` y celda de captura `[ PEGA TU CAPTURA DE EVIDENCIA AQUÍ ]` por cada subactividad. Se excluyen registros con id `SP2-EXTRA`. Se preserva el rol del JSON sin inventar cargos. Se incluye la fecha límite institucional ("Martes 13 de octubre a las 07:00") y recordatorio de no filtrar secretos/tokens (`LLM_API_KEY`). |
| **A33.5** | Si algo falla, termina con código distinto de 0 y lo dice; corrida que genera los 11 de prueba | **Cumplido** | Todas las ramas de error (falta de argumentos, dependencias no instaladas, JSON ausente o malformado, integrante con 0 subactividades procesadas o fallas de E/S) finalizan con `sys.exit(1)` y mensajes a `stderr`, evitando falsos positivos de éxito. |

---

## 2. Ejecución Oficial en Terminal

A continuación se muestra la corrida oficial en terminal al ejecutar la herramienta con los parámetros `--sprint 3` y `--json-path` apuntando al archivo `medido-sp03.json` de la auditoría dominical (con la estructura anidada `por_persona`), generando los 11 reportes `.docx` correspondientes a cada integrante del equipo registrado en `docs/equipo.md`:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels> python herramientas/reportes/generar_reportes.py --sprint 3 --json-path "$env:TEMP\medido-sp03.json"
Iniciando generación de reportes (.docx) para el Sprint 3...
Los archivos se guardarán temporalmente en: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03

 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Martínez González · Luis Fernando.docx (4 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Santiago Illoldi · Francisco Javier.docx (3 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Santiago de Luis · Mauricio.docx (13 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Mendoza Dominguez · Jorge Samuel.docx (3 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_González Hernández · Diego.docx (4 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Ortiz Santillan · Hannia Maybelline.docx (3 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Valois Dominguez · Juan José.docx (3 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Flores López · Mariana.docx (4 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Olivares Morales · Maria Fernanda.docx (3 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Toribio Segura · Alma Jessica.docx (4 subactividades)
 -> Generado: C:\Users\mauri\AppData\Local\Temp\sentinels_reportes_sp03\Reporte_SP03_Vera Martínez · Sergio Alejandro.docx (4 subactividades)

[OK] Generación de documentos completada con éxito (11 reportes generados).
PS C:\Users\mauri\Desktop\Sentinel\sentinels> echo $LASTEXITCODE
0
```

---

## 3. Verificación de Manejo Robusto de Errores

En caso de invocar la herramienta sin el archivo de mediciones de auditoría, con parámetros erróneos o con integrantes que tengan 0 subactividades válidas, la herramienta interrumpe la ejecución con código de salida `1` sin falsos positivos de éxito:

```powershell
PS C:\Users\mauri\Desktop\Sentinel\sentinels> python herramientas/reportes/generar_reportes.py --sprint 99
Error: No se encontró el archivo de mediciones 'medido-sp99.json' en C:\Users\mauri\Desktop\Sentinel\sentinels\herramientas\reportes\medido-sp99.json
PS C:\Users\mauri\Desktop\Sentinel\sentinels> echo $LASTEXITCODE
1
```
