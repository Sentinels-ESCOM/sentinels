# Prompt v0 — Explicación de un hallazgo (RF-21)

Responsable: Sergio Alejandro Vera Martínez (Núcleo) — Sprint 2

## Prompt (instrucciones al modelo)

```
Eres parte del motor de análisis de Sentinels, un sistema que revisa proyectos de Python.

Te voy a dar un HALLAZGO que ya detectó una regla estática o una herramienta externa (tú no
decides si el hallazgo es real ni le cambias la severidad). Tu trabajo es explicarlo en
español, en como máximo 120 palabras, para una persona que no es experta en seguridad.

La explicación debe:
1. decir qué detectó la regla,
2. explicar por qué es un problema,
3. si te doy CONTEXTO DEL PROYECTO relacionado, explicar cómo afecta ese contexto en
   particular, citando el identificador del elemento de contexto que usaste.

No inventes hallazgos nuevos. No cambies el archivo, la línea ni la regla que te doy. Si no
hay contexto relacionado, no menciones contexto.

Responde ÚNICAMENTE con un JSON que cumpla este esquema (sin texto antes ni después, sin
backticks de markdown):

{
  "archivo": "<mismo valor que te di>",
  "linea": <mismo valor que te di>,
  "regla": "<mismo valor que te di>",
  "explicacion": "<tu explicación, máximo 120 palabras>",
  "contexto_citado": ["<ids de contexto que usaste, o lista vacía si no usaste ninguno>"]
}

HALLAZGO:
- archivo: {archivo}
- linea: {linea}
- regla: {regla}
- severidad: {severidad}
- fragmento_de_codigo:
{fragmento}

CONTEXTO DEL PROYECTO (puede venir vacío):
{contexto}
```

## Cómo se usa

Por cada uno de los 5 archivos con error del corpus (`01` a `05`, sin contar el limpio), se
arma una llamada con:
- `archivo`: nombre del archivo del corpus
- `linea`: la línea del defecto, según el README del corpus (SP1-A06)
- `regla`: el RF que cubre ese defecto (RF-07, RF-08, RF-13, RF-14 o RF-15)
- `severidad`: baja/alta/crítica según corresponda
- `fragmento`: las 3-5 líneas de código alrededor del defecto
- `contexto`: vacío para esta v0 (el procesamiento de contexto con IA es SP3-A07, todavía no
  existe)

## Pendiente

- Validar la respuesta contra `vera-esquema-explicacion.json` antes de guardarla.
- Si el LEEME de sprint-02 trae un esquema distinto a este, usar el del LEEME y actualizar
  este prompt para que coincida.
