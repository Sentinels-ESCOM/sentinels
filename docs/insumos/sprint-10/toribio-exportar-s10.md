# Insumo SP10-A16 · Evidencia real de la exportación y capturas del «Cajero» (RF-26)

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Jueves 26 de noviembre de 2026 (Sprint 10, entrega límite sábado 28-nov 20:00)  
**Carga:** M (2 puntos)  
**Rama:** `docs/proyectos/toribio`  
**Archivos entregados y actualizados:**
- `docs/insumos/sprint-10/toribio-exportar-s10.md` (este documento de comprobación y evidencia)
- `docs/insumos/sprint-10/sentinels-cajero-de-banco-2026-11-24.json` (reporte real descargado en formato JSON)
- `docs/insumos/sprint-10/sentinels-cajero-de-banco-2026-11-24.pdf` (reporte real exportado/impreso en PDF)
- `docs/insumos/sprint-09/proyectos/toribio-cajero/capturas/` (5 capturas tomadas sobre la versión desplegada)
- `docs/insumos/sprint-09/proyectos/toribio-cajero/PRUEBA.md` (bitácora de prueba actualizada y validada)

---

## 1. Análisis real del proyecto en la versión desplegada (SP10-A16.1)

Para comprobar el cumplimiento estricto del criterio de aceptación de **RF-26** (exportación del reporte en PDF y JSON con los mismos hallazgos que la pantalla), se ejecutó el análisis estático completo del proyecto **«Cajero de banco»** directamente en la plataforma desplegada en Vercel:

- **Plataforma web:** `https://sentinels-web-phi.vercel.app`
- **ID del proyecto:** `96624b60-f96c-4fc1-b2ab-686cccb89780`
- **ID del análisis ejecutado:** `a5e8eb65-ec03-45cd-bb15-009651680c6e`
- **Fecha y hora del análisis:** `2026-11-24T03:10:30.880382+00:00`
- **Versión del motor:** `0.1.0`

Desde el tablero de hallazgos (`/proyectos/96624b60-f96c-4fc1-b2ab-686cccb89780/analisis`):
1. Se hizo clic en el botón **«Exportar JSON»**, descargándose automáticamente el archivo formal conforme al esquema [`api/app/reporte.schema.json`](../../../api/app/reporte.schema.json) bajo el nombre normalizado [`sentinels-cajero-de-banco-2026-11-24.json`](sentinels-cajero-de-banco-2026-11-24.json).
2. Se hizo clic en el botón **«Exportar PDF»**, navegando a la vista `/proyectos/96624b60-f96c-4fc1-b2ab-686cccb89780/reporte?aid=a5e8eb65-ec03-45cd-bb15-009651680c6e` y guardando el documento mediante el diálogo de impresión del navegador como [`sentinels-cajero-de-banco-2026-11-24.pdf`](sentinels-cajero-de-banco-2026-11-24.pdf).

---

## 2. Comprobación de paridad de hallazgos (RF-26)

Se confrontaron exhaustivamente los valores mostrados en la pantalla web frente a los datos estructurados del JSON y el contenido del PDF generado:

| Atributo | Pantalla (`/analisis`) | Vista de reporte (`/reporte`) | Archivo exportado JSON (`.json`) | Archivo exportado PDF (`.pdf`) | ¿Coincide? |
|---|---|---|---|---|---|
| **Total de hallazgos** | 54 | 54 | 54 | 54 | **Sí** |
| **Severidad: Crítica** | 0 | 0 | 0 | 0 | **Sí** |
| **Severidad: Alta** | 0 | 0 | 0 | 0 | **Sí** |
| **Severidad: Media** | 22 | 22 | 22 | 22 | **Sí** |
| **Severidad: Baja** | 32 | 32 | 32 | 32 | **Sí** |
| **Suma de severidades** | 54 (`0+0+22+32`) | 54 (`0+0+22+32`) | 54 (`0+0+22+32`) | 54 (`0+0+22+32`) | **Sí** |
| **Reglas evaluadas** | 23 reglas activas | 23 reglas activas | 23 reglas activas | 23 reglas activas | **Sí** |
| **UUIDs de hallazgos** | Supabase (`92ce163d-...`) | Supabase (`92ce163d-...`) | Supabase (`92ce163d-...`) | Supabase (`92ce163d-...`) | **Sí** |
| **Versión del motor** | 0.1.0 | 0.1.0 | 0.1.0 | 0.1.0 | **Sí** |

### Desglose por reglas evaluadas (54 hallazgos en total):
- `ruff D101` (Docstring faltante en clase pública): 3 hallazgos
- `ruff D103` (Docstring faltante en función/método público): 21 hallazgos
- `ruff E501` (Línea demasiado larga > 99 caracteres): 6 hallazgos
- `ruff F401` (Módulo importado pero no utilizado): 2 hallazgos
- `regla propia codigo-muerto`: 20 hallazgos
- `regla propia funcion-larga`: 2 hallazgos
- **Suma por reglas:** `3 + 21 + 6 + 2 + 20 + 2 = 54` hallazgos (100 % de integridad y consistencia).

### Extracto del JSON real validado:

```json
{
  "analisis_id": "a5e8eb65-ec03-45cd-bb15-009651680c6e",
  "proyecto": {
    "id": "96624b60-f96c-4fc1-b2ab-686cccb89780",
    "nombre": "Cajero de banco",
    "descripcion": ""
  },
  "fecha": "2026-11-24T03:10:30.880382+00:00",
  "version_motor": "0.1.0",
  "reglas_evaluadas": [
    "ruff N801", "ruff N802", "ruff N803", "ruff N806", "ruff N815", "ruff N816",
    "ruff D100", "ruff D101", "ruff D102", "ruff D103", "ruff E501", "ruff F401", "ruff F841",
    "regla propia constante-minuscula", "regla propia complejidad-ciclomatica",
    "regla propia funcion-larga", "regla propia anidamiento-excesivo",
    "regla propia codigo-muerto", "regla propia codigo-duplicado",
    "regla propia except-sin-tipo", "regla propia except-silencioso",
    "regla propia concatenacion-en-bucle", "regla propia append-a-comprension"
  ],
  "conteos": {
    "total": 54,
    "por_severidad": {
      "crítica": 0,
      "alta": 0,
      "media": 22,
      "baja": 32
    },
    "por_regla": {
      "ruff D101": 3,
      "ruff D103": 21,
      "ruff E501": 6,
      "ruff F401": 2,
      "regla propia codigo-muerto": 20,
      "regla propia funcion-larga": 2
    }
  }
}
```

---

## 3. Capturas del proyecto «Cajero» en la versión desplegada (SP10-A16.2)

Se verificaron y resguardaron las 5 capturas del proyecto Cajero en el directorio oficial [`docs/insumos/sprint-09/proyectos/toribio-cajero/capturas/`](../sprint-09/proyectos/toribio-cajero/capturas/):

1. **`0-corre.png`:** Evidencia de la ejecución local del proyecto en consola. Ejecuta el ciclo bancario completo con `python demo.py` y las 19 pruebas en verde con `python -m pytest -v` (19 passed en 0.13 s).
2. **`1-contexto.png`:** Prueba 1 (Clasificación de contexto). Muestra en la web desplegada la extracción de las 10 reglas de negocio especificadas en `DOCUMENTACION.md` con un 90.9 % de precisión (10 bien clasificadas de 11 elementos mostrados, detectando el 100 % de las reglas de negocio reales).
3. **`1-defecto.png`:** Visualización del hallazgo del defecto de código dentro del tablero de análisis en Vercel.
4. **`2-regla.png`:** Prueba 2 (Regla sembrada que no se cumple). Resultado en la herramienta interactiva «Probar una regla» para la restricción de retiros diarios (*«Ninguna cuenta puede realizar más de 3 retiros de efectivo en el mismo día»*), identificando el método `retirar_efectivo` en `cajero/operaciones.py`.
5. **`3-defecto.png`:** Prueba 3 (Defecto sembrado en copia para prueba). Detección del defecto de importación espuria (`import sys` en `cajero/cuenta.py`), mostrando la severidad baja, la categoría de buenas prácticas y la propuesta de solución generada por la IA.

### Verificación de resultados:
- **¿Cambió algún resultado respecto a la prueba original?:** **No**. Todos los resultados se mantienen idénticos: las 19 pruebas continúan pasando al 100 %, la precisión de clasificación del contexto se mantiene en 90.9 % con Gemini 3.5 Flash Lite, y la paridad entre lo visualizado en pantalla, el PDF exportado y el JSON descargado es absoluta (54 hallazgos en cada uno).
- Todas las capturas se encuentran debidamente enlazadas en [`docs/insumos/sprint-09/proyectos/toribio-cajero/PRUEBA.md`](../sprint-09/proyectos/toribio-cajero/PRUEBA.md).

---

## 4. Criterios de aceptación cubiertos

| Subactividad | Criterio | Estado |
|---|---|---|
| **SP10-A16.1** | `toribio-exportar-s10.md` con el PDF y el JSON de un análisis real de la versión desplegada y la comprobación: mismos hallazgos que la pantalla (criterio de RF-26) | **Cumplido** (secciones 1 y 2 de este documento, con archivos JSON y PDF adjuntos). |
| **SP10-A16.2** | Las capturas de las pruebas 1, 2 y 3 del «Cajero» tomadas otra vez en lo desplegado, guardadas en `toribio-cajero/capturas/` y citadas en su `PRUEBA.md`; si un resultado cambió, se dice | **Cumplido** (sección 3 de este documento; 5 capturas en `capturas/`, citadas en `PRUEBA.md` y sin cambios en los resultados). |

---

## 5. Qué hice, con mis palabras

Descargué y verifiqué los archivos reales del reporte de análisis del proyecto del cajero bancario generado en la plataforma desplegada en Vercel, tanto en su versión JSON como en el documento PDF guardado con la función de impresión. Comprobé renglón por renglón que los 54 hallazgos detectados coincidieran exactamente entre la interfaz gráfica del navegador, el JSON exportado y el PDF, validando la suma de severidades y el desglose de reglas evaluadas. Asimismo, aseguré las 5 capturas oficiales de las pruebas del cajero en su carpeta de evidencias y actualicé la bitácora de prueba para confirmar que los resultados no sufrieron variaciones respecto al plan original.
