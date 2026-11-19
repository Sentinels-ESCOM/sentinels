# SP9-A03 · Historial y comparación de dos análisis (RF-27)

**Autor:** Sergio Vera · **Rama:** feat/nucleo/historial

## Estado por subactividad

- **A03.1 ✓** `GET /proyectos/{id}/analisis` lista los análisis del proyecto, del más nuevo al más viejo, con `creado_en`. Otra cuenta recibe 404 (prueba con dos cuentas). Commits 65f45d0 y 00efe36.
- **A03.2 ✓ (API)** `GET /proyectos/{id}/analisis/comparar?a=&b=` devuelve nuevos, resueltos y persistentes por la clave del hallazgo. Comparar un análisis consigo mismo da 0 y 0. Un análisis de otro proyecto da 404. Commit 3e279f5 y 9cf748b (la consulta de hallazgos ahora trae la clave).
- **A03.3 ✗ parcial** Componente `PresentacionHistorial` y sus pruebas (4 pasan), commit d6afb2c. **Falta**: conectarlo a la página del proyecto, porque la comparación depende de que el contrato v0.8 esté actualizado.
- **A03.4 ✗ parcial** Capturas en claro y oscuro en `docs/insumos/sprint-09/capturas-a03/` (commit 40f7b0d). Este documento queda como registro del estado.

## Pendiente y motivo

- **Contrato v0.8:** la prueba `test_paridad_completa_entre_rutas_fastapi_y_contrato_v08` falla porque las dos rutas nuevas no están en `toribio-api-v0-8.yaml`. La propuesta está en `docs/insumos/sprint-09/vera-historial-rutas-v08.yaml` y se le pidió a Jessica (A13) integrarla. No se hizo una excepción en la prueba para que pase.
- **Página del proyecto:** una línea (`<HistorialAnalisis proyectoId={proyectoId} />`) pendiente de la integración del contrato.

## Pruebas

- Backend: `tests/test_historial_ruta.py` y `tests/test_historial.py`: **5 passed**.
- Web: `historial-analisis.test.tsx`: **4 passed**.
- Suite completa de la API: **1 failed** (la paridad del contrato, ver arriba), 1152 passed, 1 skipped.

## Verificación en la computadora

- API con uvicorn en `http://127.0.0.1:8000`: arrancó sin errores.
- Web con Next.js en `http://localhost:3000`: `Ready` sin errores.

## Capturas

- `a03-4-claro.png` y `a03-4-oscuro.png` en `docs/insumos/sprint-09/capturas-a03/`.
