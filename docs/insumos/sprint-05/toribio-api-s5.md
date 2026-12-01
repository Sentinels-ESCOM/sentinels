# Insumo SP5-A36 · Contrato de la API v0.4

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Viernes 23 de octubre de 2026, 20:00  
**Carga:** M (2 puntos)  

---

## 1. Resumen de lo entregado

En cumplimiento de la actividad **SP5-A36**, se entrega el contrato de API v0.4 y los esquemas JSON correspondientes para dar soporte a los nuevos requerimientos del Sprint 5:

1. **`toribio-api-v0-4.yaml` (SP5-A36.1):**
   - Nuevo endpoint `POST /proyectos/{id}/hallazgos/{hid}/correccion`: propuesta de corrección como diff con IA (RF-33) con su veredicto (SP5-A15).
   - Nuevo endpoint `GET /cuota`: consulta de cuota diaria de IA (usadas, límite, restantes) para el usuario (RF-28).
   - Nuevos endpoints de conexión con GitHub App (ADR-0010):
     - `GET /github/instalar` → `{url}` (200, 401, 503).
     - `POST /github/conexion` con `{code, installation_id, state}` → `{conectado, cuenta}` (200, 400, 401, 403, 422, 503).
     - `DELETE /github/conexion` → 204 (401, 503).
   - Nuevo endpoint `GET /github/repos`: listado de repositorios autorizados de la cuenta de GitHub del usuario (públicos y privados), incluyendo respuestas 401 («Conecta tu cuenta de GitHub para continuar.» / «Conecta GitHub de nuevo.») y 503 (servidor sin configurar o servicio externo caído).
   - Actualización de `POST /proyectos/{id}/github`: acepta tanto `{repo}` (repositorio autorizado) como `{url}` (URL pública), manteniendo los límites del ADR-0006.
   - Especificación completa de códigos de error: 401 (sin autenticación o sin GitHub conectado), 403 (sin aceptación de IA), 404 (no encontrado / proyecto ajeno), 422 (datos no válidos), 429 (cuota diaria agotada), 503 (servicio externo caído).

2. **`hallazgo.schema.json` actualizado (SP5-A36.2):**
   - Incorpora el campo obligatorio `eje` con valores permitidos (`"buenas prácticas"`, `"buenas_prácticas"`, `"seguridad"`).
   - Admite requerimientos funcionales de seguridad (RF-13 a RF-16) además de buenas prácticas (RF-07 a RF-12).
   - Incorpora el instrumento `sentinels` además de `ruff` y `regla propia`.

3. **`correccion.schema.json` nuevo (SP5-A36.3):**
   - Valida la estructura de propuesta de corrección (`diff`, `modelo`, `version`, `tokens`, `estado`, `veredicto`).
   - Exige que el `diff` sea no vacío (`minLength: 1`).
   - Valida los estados de la propuesta (`"sin validar"`, `"validada"`, `"rechazada"`, `"no se pudo proponer una corrección"`).

---

## 2. Evidencia de pruebas unitarias (`pytest`)

### A36.2: Pruebas de `hallazgo.schema.json` y compatibilidad (`test_hallazgo.py`)
```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.4.2, pluggy-1.7.0
rootdir: C:\Users\Jessica Toribio\Downloads\proyecto 2\api\api
configfile: pyproject.toml
collected 67 items

tests/test_hallazgo.py ................................................... [ 76%]
................                                                           [100%]

============================== 67 passed in 0.44s ==============================
```

### A36.3: Pruebas de `correccion.schema.json` (`test_correccion_schema.py`)
```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.4.2, pluggy-1.7.0
rootdir: C:\Users\Jessica Toribio\Downloads\proyecto 2\api\api
configfile: pyproject.toml
collected 25 items

tests/test_correccion_schema.py .........................                  [100%]

============================== 25 passed in 0.22s ==============================
```

### Validación de no-regresión de toda la suite del backend
```text
================= 388 passed, 1 skipped, 1 warning in 17.05s ==================
```

---

## 3. Estado de Subactividades

| Subactividad | Descripción | Estado |
|---|---|---|
| **SP5-A36.1** | OpenAPI v0.4 con `POST …/hallazgos/{hid}/correccion`, `GET /cuota`, `GET /github/repos` y cambio en `POST …/github`, con sus errores | ✓ Hecha |
| **SP5-A36.2** | `hallazgo.schema.json` admite RF-13 a RF-16 y campo `eje`; pruebas de SP4-A03 siguen pasando | ✓ Hecha |
| **SP5-A36.3** | `correccion.schema.json` con prueba que rechaza diff vacío y acepta uno completo | ✓ Hecha |
