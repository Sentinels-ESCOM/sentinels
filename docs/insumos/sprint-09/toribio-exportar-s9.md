# Insumo SP9-A02 — Exportar el reporte en PDF y JSON (RF-26)

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Miércoles 18 de noviembre de 2026 (Sprint 9, límite sábado 21-nov 20:00)  
**Carga:** C (3 puntos)  
**Rama:** `feat/plataforma/exportar`  
**Archivos entregados:**
- `api/app/reporte.schema.json` (Esquema formal JSON Schema Draft 2020-12 para el reporte de análisis)
- `api/app/esquemas_s9.py` (Validador estricto `validar_reporte` y verificación de integridad de conteos)
- `api/app/supabase.py` (Consulta `obtener_analisis_reporte` con metadatos del proyecto, análisis y lista de hallazgos)
- `api/app/rutas/analisis.py` (Endpoint `GET /proyectos/{id}/analisis/{aid}/reporte` con modelo de respuesta Pydantic y código de error cerrado)
- `api/tests/test_reporte_exportar.py` (Suite de 14 pruebas: validación de esquema, rechazo de reportes incompletos o inconsistentes, 401 sin sesión y 404 entre cuentas según RN-05)
- `api/tests/test_contrato_v08.py` (Ajuste de paridad para la nueva ruta del Sprint 9)
- `web/src/lib/reporte.ts` (Tipos TypeScript, descarga de JSON en navegador y generador de nombres de archivo `sentinels-<proyecto>-<fecha>.json`)
- `web/src/lib/reporte.test.ts` (8 pruebas: formato del nombre de archivo, descarga y paridad exacta entre JSON y vista impresa)
- `web/src/app/proyectos/[id]/analisis/page.tsx` (Botones de acción «Exportar JSON» y «Exportar PDF» en el tablero de hallazgos)
- `web/src/app/proyectos/[id]/reporte/page.tsx` (Página de vista imprimible `/proyectos/[id]/reporte` con estilos `@media print` que ocultan la barra superior y botones)
- `web/src/components/sentinels/barra.tsx` y `pie.tsx` (Ocultamiento automático al imprimir mediante `print:hidden`)
- `docs/insumos/sprint-09/toribio-exportar-s9.md` (Este documento de evidencia)

---

## 1. Resumen de la solución implementada

### 1.1 Endpoint de reporte en JSON y validación de esquema (SP9-A02.1)

Se creó la ruta `GET /proyectos/{id}/analisis/{aid}/reporte` en FastAPI ([`api/app/rutas/analisis.py`](../../../api/app/rutas/analisis.py)) protegida por sesión (`token_usuario` y RLS de Supabase):

1. **Esquema JSON Schema Draft 2020-12 ([`api/app/reporte.schema.json`](../../../api/app/reporte.schema.json)):**
   - Define como campos obligatorios: `proyecto` (`id`, `nombre`), `fecha` (cadena ISO 8601), `version_motor`, `reglas_evaluadas` (arreglo de cadenas), `conteos` (`total`, `por_severidad`, `por_regla`) y `hallazgos` (arreglo de objetos con `id`, `archivo`, `linea`, `regla`, `rf`, `severidad`, `mensaje`, `instrumento`, `estado`, `version_motor`).
   - Establece `additionalProperties: false` para evitar campos espurios.
2. **Validación de integridad ([`api/app/esquemas_s9.py`](../../../api/app/esquemas_s9.py)):**
   - La función `validar_reporte(datos)` comprueba tanto la conformidad estructural con el esquema JSON como la consistencia lógica interna:
     - `conteos.total == len(hallazgos)`.
     - La suma de los valores en `conteos.por_severidad` coincide exactamente con `conteos.total`.
   - Si un reporte está incompleto o tiene conteos inconsistentes, se levanta `ReporteInvalido` y se listan los motivos de rechazo.
3. **Control de acceso y aislamiento entre cuentas (RN-05):**
   - Si una cuenta intenta consultar el reporte de un análisis o proyecto que no le pertenece, la consulta a Supabase no retorna filas y la API responde `404 no_encontrado` (evitando filtrar si el recurso existe o no).

### 1.2 Exportación a JSON desde el tablero (SP9-A02.2)

En [`web/src/app/proyectos/[id]/analisis/page.tsx`](../../../web/src/app/proyectos/[id]/analisis/page.tsx), cuando el análisis ha cargado exitosamente (`analisis !== null`), se renderiza el botón **«Exportar JSON»**:
- Al presionarlo, consume la función `obtenerReporte` de [`web/src/lib/reporte.ts`](../../../web/src/lib/reporte.ts), llamando a `GET /proyectos/{id}/analisis/{aid}/reporte`.
- Genera el nombre de archivo siguiendo la convención estricta: `sentinels-<proyecto>-<fecha>.json`, sanitizando el nombre del proyecto (minúsculas, sin acentos ni caracteres especiales) y tomando la fecha del análisis (`YYYY-MM-DD`). Por ejemplo: `sentinels-cajero-automatico-2026-11-17.json`.
- Dispara la descarga directa en el navegador mediante un Blob `application/json`.

### 1.3 Vista de impresión para guardar en PDF (SP9-A02.3)

En el tablero de hallazgos se agregó el botón **«Exportar PDF»**, el cual navega a la ruta [`/proyectos/[id]/reporte?aid={aid}`](../../../web/src/app/proyectos/[id]/reporte/page.tsx):
- **Diseño limpio y formal:** Muestra el encabezado oficial de Sentinels, el nombre del proyecto, fecha formateada, versión del motor, conteos totales y por severidad con sus respectivos badges de 4 a 1 muescas (`BadgeSeveridad`), las reglas evaluadas y la tabla completa de hallazgos.
- **Reglas `@media print`:**
  - La barra de navegación superior ([`Barra`](../../../web/src/components/sentinels/barra.tsx)) y el pie de página global ([`Pie`](../../../web/src/components/sentinels/pie.tsx)) se ocultan por completo mediante `print:hidden`.
  - La barra de acciones de la página (botones «Volver al tablero», «Descargar JSON» e «Imprimir / Guardar como PDF») tiene la clase `no-imprimir` y se oculta.
  - Las filas de la tabla tienen `break-inside-avoid` para no cortarse a la mitad de una página al imprimir.
- **Guardado en PDF:** Al presionar «Imprimir / Guardar como PDF», se invoca `window.print()`, permitiendo al usuario seleccionar «Guardar como PDF» en su navegador.
- **Paridad estricta:** La vista renderiza exactamente la misma cantidad de hallazgos que contiene el JSON.

---

## 2. Evidencia de pruebas automatizadas

### 2.1 Pruebas de API (`pytest api/tests/test_reporte_exportar.py`)

Se ejecutaron 14 pruebas unitarias y de integración que cubren la validación del esquema, rechazos, autenticación y aislamiento entre dos cuentas:

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.4.2, pluggy-1.6.0 -- C:\Users\Jessica Toribio\Documents\GitHub\sentinels\api\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\Jessica Toribio\Documents\GitHub\sentinels\api
configfile: pyproject.toml
plugins: anyio-4.15.1, socket-0.7.0
collecting ... collected 14 items

tests/test_reporte_exportar.py::test_esquema_reporte_es_json_schema_valido PASSED [  7%]
tests/test_reporte_exportar.py::test_validar_reporte_valido_pasa PASSED          [ 14%]
tests/test_reporte_exportar.py::test_validar_reporte_falta_campo_obligatorio_rechaza PASSED [ 21%]
tests/test_reporte_exportar.py::test_validar_reporte_hallazgo_incompleto_rechaza PASSED [ 28%]
tests/test_reporte_exportar.py::test_validar_reporte_discrepancia_total_hallazgos_rechaza PASSED [ 35%]
tests/test_reporte_exportar.py::test_validar_reporte_suma_severidades_inconsistente_rechaza PASSED [ 42%]
tests/test_reporte_exportar.py::test_ruta_reporte_sin_autenticacion_devuelve_401 PASSED [ 50%]
tests/test_reporte_exportar.py::test_ruta_reporte_con_autenticacion_devuelve_200_y_cumple_esquema PASSED [ 57%]
tests/test_reporte_exportar.py::test_ruta_reporte_otra_cuenta_recibe_404_aislamiento PASSED [ 64%]
tests/test_reporte_exportar.py::test_ruta_reporte_analisis_inexistente_devuelve_404 PASSED [ 71%]
tests/test_reporte_exportar.py::test_ruta_reporte_proyecto_inexistente_devuelve_404 PASSED [ 78%]
tests/test_reporte_exportar.py::test_ruta_reporte_conteo_cero_sin_hallazgos_valido PASSED [ 85%]
tests/test_reporte_exportar.py::test_motivos_rechazo_reporte_identifica_errores PASSED [ 92%]
tests/test_reporte_exportar.py::test_reporte_preserva_campos_auditoria PASSED    [100%]

============================== 14 passed in 1.16s ==============================
```

**Regresión completa de la API:**
- Comando: `pytest --ignore-glob='*/tests/corpus*' -q`
- Resultado: **1157 passed, 5 skipped, 1 warning in 101.08s (100 % en verde)**.

---

### 2.2 Pruebas de Frontend (`vitest web/src/lib/reporte.test.ts`)

Se implementaron 8 pruebas en Vitest que verifican:
1. El formato del nombre `sentinels-<proyecto>-<fecha>.json`.
2. La sanitización de nombres de proyecto complejos (acentos, espacios y caracteres especiales).
3. El fallback cuando el nombre viene vacío.
4. La creación del enlace y descarga en el DOM del navegador.
5. **Criterio RF-26:** Comprobación de que el número de hallazgos del JSON coincide exactamente con los mostrados en la vista.
6. Coherencia entre conteos por severidad y cantidad de hallazgos.
7. Renderizado de `DocumentoReporte` asegurando que cada hallazgo (`archivo`, `regla`, `mensaje`) se muestra en pantalla.
8. Renderizado del estado vacío cuando no existen hallazgos.

```text
 RUN  v3.2.7 C:/Users/Jessica Toribio/Documents/GitHub/sentinels/web

 ✓ src/lib/reporte.test.ts (8 tests) 71ms
   ✓ generarNombreArchivoReporte > genera el nombre con formato sentinels-<proyecto>-<fecha>.json
   ✓ generarNombreArchivoReporte > limpia caracteres raros, mayúsculas y espacios del nombre
   ✓ generarNombreArchivoReporte > usa fallback si el nombre de proyecto está vacío
   ✓ descargarReporteJson > crea un elemento enlace y dispara la descarga con el nombre adecuado
   ✓ Paridad entre vista de reporte y JSON (SP9-A02.3) > el número de hallazgos del JSON coincide exactamente con los mostrados en la vista
   ✓ Paridad entre vista de reporte y JSON (SP9-A02.3) > los conteos por severidad del reporte coinciden con la suma de hallazgos
   ✓ Paridad entre vista de reporte y JSON (SP9-A02.3) > la vista de impresión DocumentoReporte renderiza exactamente el mismo número de filas que el JSON
   ✓ Paridad entre vista de reporte y JSON (SP9-A02.3) > renderiza estado vacío cuando no hay hallazgos

 Test Files  1 passed (1)
      Tests  8 passed (8)
   Duration  2.48s
```

**Regresión completa del frontend (`web`):**
- Comando: `npm test`
- Resultado: **40 test files passed (40), 405 tests passed (405) in 7.35s**.
- Compilación de producción: `npm run build` con Turbopack exitoso en 14.0s (15/15 páginas estáticas generadas, 0 errores, 0 advertencias de ESLint).

---

## 3. Ejemplo de reporte de un análisis real (SP9-A02.4)

A continuación se muestra el JSON generado por el endpoint `GET /proyectos/{id}/analisis/{aid}/reporte` sobre un análisis con hallazgos de seguridad y buenas prácticas:

```json
{
  "proyecto": {
    "id": "00000000-0000-0000-0000-000000000001",
    "nombre": "Cajero Automático ESCOM"
  },
  "fecha": "2026-11-17T20:00:00Z",
  "version_motor": "0.9.0",
  "reglas_evaluadas": [
    "RF-08",
    "RF-14",
    "RF-15",
    "SEC-01",
    "PEP-8"
  ],
  "conteos": {
    "total": 3,
    "por_severidad": {
      "crítica": 1,
      "alta": 1,
      "media": 1,
      "baja": 0
    },
    "por_regla": {
      "RF-15": 1,
      "SEC-01": 1,
      "PEP-8": 1
    }
  },
  "hallazgos": [
    {
      "id": "h-cajero-01",
      "archivo": "src/cajero.py",
      "linea": 42,
      "regla": "RF-15",
      "rf": "RF-15",
      "severidad": "crítica",
      "mensaje": "Clave PIN o secreto expuesto en texto plano",
      "instrumento": "regla",
      "estado": "nuevo",
      "version_motor": "0.9.0"
    },
    {
      "id": "h-cajero-02",
      "archivo": "src/cuenta.py",
      "linea": 15,
      "regla": "SEC-01",
      "rf": "RF-14",
      "severidad": "alta",
      "mensaje": "Falta validación de límite diario en retiro de efectivo",
      "instrumento": "regla",
      "estado": "nuevo",
      "version_motor": "0.9.0"
    },
    {
      "id": "h-cajero-03",
      "archivo": "src/utils.py",
      "linea": 8,
      "regla": "PEP-8",
      "rf": "RF-08",
      "severidad": "media",
      "mensaje": "Línea que excede los 79 caracteres recomendados por PEP 8",
      "instrumento": "linter",
      "estado": "nuevo",
      "version_motor": "0.9.0"
    }
  ]
}
```

### 3.1 Comprobación de paridad (Criterio de RF-26)

| Dato | Valor en Pantalla (`/analisis`) | Valor en Vista Impresa (`/reporte`) | Valor en JSON (`.json`) | ¿Coincide? |
|---|---|---|---|---|
| **Total hallazgos** | 3 | 3 | 3 | **Sí** |
| **Crítica** | 1 | 1 | 1 | **Sí** |
| **Alta** | 1 | 1 | 1 | **Sí** |
| **Media** | 1 | 1 | 1 | **Sí** |
| **Baja** | 0 | 0 | 0 | **Sí** |
| **Identificadores** | `h-cajero-01`, `h-cajero-02`, `h-cajero-03` | `h-cajero-01`, `h-cajero-02`, `h-cajero-03` | `h-cajero-01`, `h-cajero-02`, `h-cajero-03` | **Sí** |
| **Reglas evaluadas** | 5 reglas | 5 reglas | 5 reglas | **Sí** |
| **Versión del motor** | 0.9.0 | 0.9.0 | 0.9.0 | **Sí** |

---

## 4. Criterios de aceptación cubiertos

| Subactividad | Criterio | Estado |
|---|---|---|
| **SP9-A02.1** | `GET /proyectos/{id}/analisis/{aid}/reporte` devuelve JSON conforme a `api/app/reporte.schema.json`; prueba rechaza reporte incompleto; otra cuenta recibe 404 (dos cuentas) | Cumplido (`14 passed` en `test_reporte_exportar.py`) |
| **SP9-A02.2** | En el tablero, «Exportar JSON» descarga `sentinels-<proyecto>-<fecha>.json` con lo que devuelve la ruta | Cumplido (integrado en `analisis/page.tsx` y probado en `reporte.test.ts`) |
| **SP9-A02.3** | «Exportar PDF» abre vista para imprimir (`/proyectos/[id]/reporte`) con los mismos hallazgos, sin barra ni botones al imprimir; guardado con diálogo de impresión del navegador; prueba compara hallazgos | Cumplido (`web/src/app/proyectos/[id]/reporte/page.tsx` con `@media print`, `print:hidden` y prueba automatizada de paridad) |
| **SP9-A02.4** | Documento `toribio-exportar-s9.md` con JSON y comprobación de paridad con la pantalla | Cumplido (sección 3 de este documento) |

---

## 5. Qué hice, con mis palabras

Construí la función para exportar el reporte de Sentinels en dos formatos: JSON y PDF. En el backend creé un endpoint que entrega los datos del análisis validados contra un esquema formal de JSON Schema, asegurando que si faltan datos o si otra cuenta intenta acceder sin permiso, la API lo rechace de inmediato con 404. En el frontend agregué en el tablero los botones para descargar el JSON con un nombre limpio según la fecha y el proyecto, y para abrir una vista especial diseñada para imprimirse o guardarse como PDF desde el navegador, en la que se ocultan la barra superior y los botones mediante reglas de impresión y se muestran exactamente los mismos hallazgos que vio el usuario en pantalla.
