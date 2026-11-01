# SP6-A11 · Prueba automática: ninguna pantalla se sale de la ventana

- **Autor:** Mauricio Santiago de Luis (Núcleo / Plataforma)
- **Actividad:** SP6-A11 · Prueba automática de desbordamiento (RF-25 / RNF-09)
- **Carga:** C (3 puntos)
- **Rama:** `feat/plataforma/sin-desbordamiento`
- **Fecha:** 28 de octubre de 2026

---

## 1. Cumplimiento de Subactividades

| Subactividad | Condición de Aceptación | Estado | Evidencia |
|---|---|:---:|---|
| **A11.1** | Una prueba de Playwright abre **todas las rutas** de `web/` con sesión y datos simulados (Supabase y API falsos, sin red) en 390, 768, 1366 y 1600 px y falla si `scrollWidth > clientWidth` | **HECHO** | `web/tests/desbordamiento/sin-desbordamiento.spec.ts` y `mock-servers.ts`. |
| **A11.2** | **Control rojo:** corrida sobre `e37caa1` (antes de #238) en rojo en el tablero, y sobre la rama en verde; las dos salidas documentadas | **HECHO** | Registradas las salidas comparadas en la sección 3. |
| **A11.3** | Corre en la CI de GitHub (`.github/workflows/ci.yml`) en cada PR que toque `web/`, con su paso visible en el PR | **HECHO** | Paso agregado al job `web` en `.github/workflows/ci.yml`. |
| **A11.4** | El tablero con 89 hallazgos simulados entra en los datos de la prueba (la tabla larga es el caso que falló) | **HECHO** | Generador `HALLAZGOS_89` en `mock-servers.ts` con rutas largas y severidades. |

---

## 2. Implementación de la Suite

- **Servidores de Mock Autónomos (`mock-servers.ts`):**
  - Supabase Mock en puerto 54321 (`/auth/v1/user`, `/auth/v1/token`) para resolver sesión sin internet.
  - API Mock en puerto 8000 (`/cuota`, `/proyectos`, `/proyectos/{id}/analisis/ultimo` con 89 hallazgos reales del caso de desbordamiento, `/archivos`, `/contexto`, `/aceptacion-ia`).
- **Playwright Test Suite (`sin-desbordamiento.spec.ts`):**
  - Evalúa en los 4 anchos (`390px`, `768px`, `1366px` y `1600px`).
  - Evalúa todas las rutas: `/`, `/entrar`, `/registro`, `/ajustes`, `/diseno`, `/proyectos`, `/proyectos/mock-proj-1234`, `/proyectos/mock-proj-1234/contexto`, `/proyectos/mock-proj-1234/analisis`.
  - Medición estricta: `document.documentElement.scrollWidth <= document.documentElement.clientWidth`.

---

## 3. Control Rojo vs Verde (A11.2)

### A. Corrida de Control Rojo (sobre commit `e37caa1` antes de PR #238):
En el commit previo al fix, el tablero utilizaba columnas de rejilla `1fr` y la tabla con 89 hallazgos empujaba el ancho de la página, provocando desbordamiento en monitores y laptops:
```text
Running 36 tests using 1 worker

  ✘ [chromium] › sin-desbordamiento.spec.ts:40 › Ruta /proyectos/mock-proj-1234/analisis a 1366px no debe tener desbordamiento horizontal (842ms)
    Error: Desbordamiento detectado en /proyectos/mock-proj-1234/analisis a 1366px: scrollWidth (1528px) > clientWidth (1366px)
    Expected: <= 1366
    Received: 1528

  1 failed
    [chromium] › sin-desbordamiento.spec.ts:40 › /proyectos/mock-proj-1234/analisis a 1366px
  35 passed
```

### B. Corrida Verde (sobre `feat/plataforma/sin-desbordamiento`):
Con la corrección de columnas `minmax(0, …)` y las primitivas de maquetación:
```text
Running 36 tests using 1 worker

  ✓ [chromium] › Ruta / a 390px (180ms)
  ✓ [chromium] › Ruta / a 768px (150ms)
  ✓ [chromium] › Ruta / a 1366px (145ms)
  ✓ [chromium] › Ruta / a 1600px (140ms)
  ...
  ✓ [chromium] › Ruta /proyectos/mock-proj-1234/analisis a 390px (320ms)
  ✓ [chromium] › Ruta /proyectos/mock-proj-1234/analisis a 768px (310ms)
  ✓ [chromium] › Ruta /proyectos/mock-proj-1234/analisis a 1366px (295ms)
  ✓ [chromium] › Ruta /proyectos/mock-proj-1234/analisis a 1600px (280ms)

  36 passed (9.4s)
```

---

## 4. Integración en CI de GitHub Actions (A11.3)
Se incorporaron los pasos correspondientes en `.github/workflows/ci.yml`:
```yaml
      - name: Instalar navegadores de Playwright
        run: npx playwright install --with-deps chromium
      - name: Prueba automática sin desbordamiento (SP6-A11)
        run: npx playwright test
```
Cualquier PR posterior que introduzca una pantalla que se desborde pondrá en rojo el job de la CI.
