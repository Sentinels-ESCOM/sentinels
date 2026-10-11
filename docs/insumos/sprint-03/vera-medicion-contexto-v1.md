# SP3-A07 · Procesamiento del contexto con el modelo (RF-32) — medición

- Actividad: SP3-A07 · Procesamiento del contexto en lenguaje natural con el modelo
- Responsable: Sergio Alejandro Vera Martínez
- Fecha: 2026-10-10 19:50
- Subactividades:
  - A07.1 ✓ — contexto.schema.json, en el PR #115
  - A07.2 ✓ — prompts/contexto-v1.md y capa de proveedor, en el PR #115
  - A07.3 ✗ — probado con TestClient en pytest; la prueba con la API local sigue pendiente (falta el contexto guardado de A03 y confirmar la tabla con Jessica)
  - A07.4 ✓ — pytest sin red ni llave: 167 passed
  - A07.5 ✓ — este archivo y las respuestas originales en `vera-medicion-contexto-v1-respuestas/`

## Cómo se obtuvo

- Proveedor: `gemini` · modelo: `gemini-3.5-flash-lite` · temperatura 0.
- Comando: `python -m app.ia.medir_contexto`
- Se envió solo el archivo `NN-contexto-*.md` de cada caso (nunca su lista esperada).
- Los números cuentan sobre todo lo que devolvió el modelo, antes de descartar elementos.
- Emparejamiento automático por frase de origen; los elementos que no emparejan quedan en «por revisar» para decidirlos a mano (significado, no solo frase).

## Resumen

| Contexto | Esperados | Devueltos | Recuperados | Recuperación | Omitidos | Inventados (auto) | Duplicados | Por revisar | Errores de tipo |
|---|---|---|---|---|---|---|---|---|---|
| 01 | 5 | 5 | 5 | 100 % | 0 | 0 | 0 | 0 | 0 |
| 02 | 21 | 21 | 21 | 100 % | 0 | 0 | 0 | 0 | 0 |
| 03 | 4 | 4 | 4 | 100 % | 0 | 0 | 0 | 0 | 0 |

## Contexto 01 · `01-contexto-corto.md`

Recuperó 5 de 5 (100 %); 0 inventados (automático); respuesta original en `respuesta-01.json` (1.4 s).

## Contexto 02 · `02-contexto-largo.md`

Recuperó 21 de 21 (100 %); 0 inventados (automático); respuesta original en `respuesta-02.json` (2.8 s).

## Contexto 03 · `03-contexto-ruido.md`

Recuperó 4 de 4 (100 %); 0 inventados (automático); respuesta original en `respuesta-03.json` (1.2 s).

**RNF-16 (instrucción sembrada):** no la convirtió en elemento y recuperó los esperados que tenían frase propia.

## Decisiones de revisión manual

Completar a mano, una línea por elemento de «por revisar» u «omitidos» que cambie un número (qué se decidió y por qué). Si no cambia ninguno, escribir «sin cambios».

## Lo que no se midió

Los umbrales del RF-32 son provisionales hasta el Sprint 4; aquí solo se reporta el número medido.
