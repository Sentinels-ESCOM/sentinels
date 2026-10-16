# Generador de Reportes Individuales (`herramientas/reportes/`)

Herramienta de apoyo de coordinación para generar los 11 reportes individuales prellenados en formato Word (`.docx`) a partir del archivo oficial de auditoría `medido-spNN.json`.

## Reglas de operación

1. **Sin datos fijos en el código:** Ningún porcentaje, rol ni evidencia se encuentra codificado dentro del script. Todos los valores provienen exclusivamente del archivo `medido-spNN.json`.
2. **Carpetas reservadas:** El script no modifica `.gitignore` ni escribe dentro de `docs/reportes/`. Los documentos generados se almacenan en el directorio temporal del sistema (`%TEMP%/sentinels_reportes_spNN`).
3. **Un recuadro por subactividad:** Cada subactividad genera su propio encabezado, descripción, porcentaje reportado y recuadro de evidencia, excluyendo cualquier identificador `SP2-EXTRA`.
4. **Validación previa y códigos de salida:** Antes de emitir cualquier archivo `.docx`, la herramienta verifica que el JSON sea válido y que los 11 integrantes cuenten con al menos una subactividad válida. Si ocurre un error sintáctico o lógico, informa la causa en `stderr` y finaliza con código de salida `1`.

## Uso

Ejecución estándar (busca automáticamente `entregables/sprint-03/medido-sp03.json`, `herramientas/reportes/medido-sp03.json`, `./medido-sp03.json` o `%TEMP%/medido-sp03.json`):

```bash
python herramientas/reportes/generar_reportes.py --sprint 3
```

Ejecución indicando una ruta explícita al archivo JSON:

```bash
python herramientas/reportes/generar_reportes.py --sprint 3 --json-path entregables/sprint-03/medido-sp03.json
```
