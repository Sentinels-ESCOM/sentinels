# Consulta final con la configuración predeterminada

29-sep-2026, desde `api/`, con `LLM_PROVEEDOR=gemini` y llave temporal. No se asignó un modelo en
el comando: la fábrica seleccionó `gemini-3.5-flash-lite`. Código ejecutado:

```powershell
py -3.12 -m app.ia.manual_check
```

Salida real, código de proceso **0**:

```json
{
  "estado": "sin_validar",
  "proveedor": "gemini",
  "modelo": "gemini-3.5-flash-lite",
  "advertencia": null,
  "respuesta": {
    "hallazgo_id": "CORPUS-03-L20",
    "archivo": "03_eval_inseguro.py",
    "linea": 20,
    "regla": "RF-13",
    "explicacion": "Se detectó el uso de la función eval() con una entrada proporcionada por el usuario. Esta práctica es peligrosa porque evalúa y ejecuta código arbitrario en el sistema, lo que puede permitir a un atacante ejecutar comandos maliciosos, comprometer la integridad de la aplicación y exponer datos sensibles. Se recomienda evitar el uso de eval() para datos de entrada no confiables y utilizar alternativas seguras de análisis sintáctico.",
    "contexto_usado": [],
    "advertencias": []
  }
}
```

En el mismo proceso de PowerShell se estableció `LLM_MAX_TOKENS_POR_ANALISIS=0` y se repitió el
comando. Resultado, código **1** esperado (no hay explicación):

```json
{
  "estado": "sin_presupuesto",
  "proveedor": "gemini",
  "modelo": "gemini-3.5-flash-lite",
  "advertencia": "La explicación de IA no se generó: tope de tokens por análisis agotado o en 0.",
  "respuesta": null
}
```

La prueba automatizada del presupuesto confirma que en ese estado no se invoca al proveedor.
Ambas salidas provienen del mismo comando de demostración que puede usar Mauricio. La variable de
la llave se eliminó al finalizar; ningún secreto forma parte de esta evidencia.
