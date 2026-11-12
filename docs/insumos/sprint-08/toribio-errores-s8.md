# Insumo SP8-A14 — Los errores de la API dicen qué pasó, con un código que la web entiende

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Jueves 12 de noviembre de 2026 (entrega Sprint 8, límite sáb 14-nov 20:00)  
**Carga:** C (3 puntos)  
**Rama:** `feat/plataforma/errores-con-codigo` *(integrada sobre `feat/plataforma/contrato-v08`)*  
**Archivos entregados:**
- `api/app/errores.py` (Manejador común de errores, conversión `{codigo, mensaje}`, excepciones de entorno/tiempo y auditoría de rutas)
- `api/app/main.py` (Registro de `registrar_manejadores_error(app)`)
- `api/app/guarda_esquemas.py` (Respuesta `500` con `{"codigo": "error_interno", "mensaje": ...}`)
- `api/app/auth.py`, `api/app/deps.py` (Emisión de `error_http` con código cerrado)
- `api/app/rutas/`: `analisis.py`, `aceptacion_ia.py`, `cuota.py`, `contexto_ia.py`, `explicacion.py`, `correccion.py`, `alternativas.py`, `resumen.py`, `reglas.py` (Uso explícito de `error_http` / `error_del_candado`)
- `api/tests/test_errores_con_codigo.py` (Suite de 38 pruebas para A14.1, A14.2 y A14.3)
- Actualización de aserciones contractuales `{codigo, mensaje}` en pruebas heredadas de `api/tests/`
- `docs/insumos/sprint-08/toribio-errores-s8.md` (Este informe de evidencia)

---

## 1. Resumen de la solución implementada

### 1.1 Formato uniforme `{codigo, mensaje}` y preservación de estados HTTP (SP8-A14.1)

A partir del contrato **v0.8** (`docs/insumos/sprint-08/toribio-api-v0-8.yaml`) y su esquema formal `api/app/ia/error.schema.json`, se centralizó el manejo de errores de la API en [`api/app/errores.py`](../../../api/app/errores.py):

1. **Manejador común en FastAPI (`registrar_manejadores_error(app)`):**
   - Toda excepción HTTP (`StarletteHTTPException` / `HTTPException` / `ErrorApiHttp`), error de validación de entrada (`RequestValidationError` → `422`), fallo del proveedor de IA (`ProviderUnavailableError` → `503` `ia_no_responde`), tope diario de intentos fallidos (`IntentosFallidosAgotados` → `429` `ia_intentos_agotados`), fallo del motor (`MotorNoDisponible` → `503` `error_interno`), fallo de base de datos (`ErrorSupabase` → `503` `error_interno`), fallo del entorno aislado/Docker (`EntornoNoDisponibleError`, `subprocess.CalledProcessError` → `503` `entorno_no_disponible`), agotamiento de tiempo (`TiempoAgotadoError`, `subprocess.TimeoutExpired`, `TimeoutError` no capturado → `504` `tiempo_agotado`) y error inesperado (`Exception` → `500` `error_interno`) se transforma en un cuerpo JSON `{"codigo": ..., "mensaje": ...}` validado con `validar_error`.
   - Ninguna ruta devuelve el formato anterior `{"detail": ...}`.
   - Se preservan los códigos HTTP existentes en todas las rutas ya integradas (`400`, `401`, `403`, `404`, `409`, `422`, `429`, `500`, `503`, `504`).

2. **Códigos cerrados en rutas de análisis y de IA:**
   - Las rutas incluidas en `MODULOS_RUTAS_ANALISIS_E_IA` (`analisis.py`, `aceptacion_ia.py`, `contexto_ia.py`, `explicacion.py`, `correccion.py`, `alternativas.py`, `resumen.py`, `reglas.py`, `cuota.py`) utilizan explícitamente `error_http(status_code, codigo, mensaje)` y `error_del_candado(...)`, distinguiendo casos con el mismo estado HTTP como `403 sin_aceptacion` vs. `403 sin_permiso`, y `429 sin_cuota` vs. `429 ia_intentos_agotados`.
   - `auditar_errores_rutas(app)` verifica en tiempo de prueba tanto el registro de todos los manejadores requeridos en FastAPI como el AST de los módulos de análisis e IA para asegurar que no quede ningún `HTTPException` sin código explícito.

3. **Recorrido automatizado de rutas (`tests/test_errores_con_codigo.py`):**
   - Parametriza peticiones contra `/cuota`, `/inicio`, `/proyectos/{id}/aceptacion-ia` (`GET`, `POST`, `DELETE`), `/proyectos/{id}/analisis`, `/proyectos/{id}/analisis/ultimo`, `/proyectos/{id}/contexto/procesar`, `/proyectos/{id}/hallazgos/{hid}/explicacion`, `/proyectos/{id}/hallazgos/{hid}/correccion`, `/proyectos/{id}/hallazgos/{hid}/alternativas`, `/proyectos/{id}/analisis/{aid}/resumen` y `/proyectos/{id}/reglas/probar`, además de `PUT /proyectos/{id}/archivos/contenido` (`409 entrada_invalida`) y validaciones `422`/`503`.
   - Todas las respuestas cumplen `error.schema.json` y pertenecen a `CODIGOS_ERROR_API`.

### 1.2 Protección contra fuga de texto crudo (SP8-A14.2)

- **Proveedor de IA (`test_siembra_error_crudo_de_proveedor_ia_no_llega_al_cliente`):** Siembra fallos con trazas, hosts (`generativelanguage.googleapis.com`) y credenciales simuladas en `ProviderUnavailableError` y `RuntimeError` sobre las rutas de explicación, corrección, alternativas, contexto, resumen y probar regla. En todas ellas la API devuelve `503` con `codigo="ia_no_responde"` y mensaje fijo en español, sin filtrar la cadena sembrada.
- **Docker y entorno aislado (`test_siembra_error_crudo_de_docker_y_entorno_aislado_no_sale_al_cliente`):** Siembra `subprocess.CalledProcessError`, `EntornoNoDisponibleError`, `subprocess.TimeoutExpired` y `RuntimeError` con rutas de socket (`/var/run/docker.sock`), banderas y tracebacks simulados. La API responde `503` (`entorno_no_disponible`), `504` (`tiempo_agotado`) y `500` (`error_interno`) registrando el detalle técnico solo en el servidor.
- **Motor y Supabase (`test_errores_analisis_422_y_503_tienen_codigo_cerrado`, `test_siembra_error_crudo_supabase_nunca_sale_al_cliente`):** Verifica que errores crudos de `MotorNoDisponible` (`RAW_MOTOR_TRACE_XYZ`) y PostgREST (`PGRST301`, `permission denied`) nunca lleguen al cuerpo JSON devuelto al cliente.

---

## 2. Evidencia de pruebas automatizadas (`pytest`)

### 2.1 Suite específica SP8-A14 (`tests/test_errores_con_codigo.py` — A14.1 y A14.2)

Ejecución tras finalizar las correcciones (`cd api && .\.venv\Scripts\pytest tests/test_errores_con_codigo.py -v`):

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.4.2, pluggy-1.6.0 -- C:\Users\Jessica Toribio\Documents\GitHub\sentinels\api\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\Jessica Toribio\Documents\GitHub\sentinels\api
configfile: pyproject.toml
plugins: anyio-4.15.1, socket-0.7.0
collecting ... collected 38 items

tests/test_errores_con_codigo.py::test_auditoria_errores_encuentra_manejadores_y_rutas_con_codigo PASSED [  2%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[GET-/cuota-None] PASSED [  5%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[GET-/inicio-None] PASSED [  7%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[GET-/proyectos/00000000-0000-0000-0000-000000000001/aceptacion-ia-None] PASSED [ 10%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/aceptacion-ia-None] PASSED [ 13%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[DELETE-/proyectos/00000000-0000-0000-0000-000000000001/aceptacion-ia-None] PASSED [ 15%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/analisis-None] PASSED [ 18%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[GET-/proyectos/00000000-0000-0000-0000-000000000001/analisis/ultimo-None] PASSED [ 21%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/contexto/procesar-None] PASSED [ 23%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/explicacion-None] PASSED [ 26%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/correccion-None] PASSED [ 28%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/alternativas-None] PASSED [ 31%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/analisis/00000000-0000-0000-0000-000000000010/resumen-None] PASSED [ 34%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_sin_sesion_devuelve_401_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/reglas/probar-cuerpo12] PASSED [ 36%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[GET-/proyectos/00000000-0000-0000-0000-000000000001/aceptacion-ia-None] PASSED [ 39%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/aceptacion-ia-None] PASSED [ 42%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[DELETE-/proyectos/00000000-0000-0000-0000-000000000001/aceptacion-ia-None] PASSED [ 44%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/analisis-None] PASSED [ 47%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[GET-/proyectos/00000000-0000-0000-0000-000000000001/analisis/ultimo-None] PASSED [ 50%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/contexto/procesar-None] PASSED [ 52%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/explicacion-None] PASSED [ 55%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/correccion-None] PASSED [ 57%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/alternativas-None] PASSED [ 60%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/analisis/00000000-0000-0000-0000-000000000010/resumen-None] PASSED [ 63%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_inexistentes_devuelve_404_con_codigo[POST-/proyectos/00000000-0000-0000-0000-000000000001/reglas/probar-cuerpo10] PASSED [ 65%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_ia_sin_aceptacion_y_cuota_y_fallidas[/proyectos/00000000-0000-0000-0000-000000000001/contexto/procesar-None] PASSED [ 68%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_ia_sin_aceptacion_y_cuota_y_fallidas[/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/explicacion-None] PASSED [ 71%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_ia_sin_aceptacion_y_cuota_y_fallidas[/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/correccion-None] PASSED [ 73%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_ia_sin_aceptacion_y_cuota_y_fallidas[/proyectos/00000000-0000-0000-0000-000000000001/hallazgos/h-01/alternativas-None] PASSED [ 76%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_ia_sin_aceptacion_y_cuota_y_fallidas[/proyectos/00000000-0000-0000-0000-000000000001/analisis/00000000-0000-0000-0000-000000000010/resumen-None] PASSED [ 78%]
tests/test_errores_con_codigo.py::test_recorrido_rutas_ia_sin_aceptacion_y_cuota_y_fallidas[/proyectos/00000000-0000-0000-0000-000000000001/reglas/probar-cuerpo5] PASSED [ 81%]
tests/test_errores_con_codigo.py::test_errores_analisis_422_y_503_tienen_codigo_cerrado PASSED [ 84%]
tests/test_errores_con_codigo.py::test_errores_422_en_ia_y_rutas_generales_tienen_codigo_cerrado PASSED [ 86%]
tests/test_errores_con_codigo.py::test_siembra_error_crudo_de_proveedor_ia_no_llega_al_cliente PASSED [ 89%]
tests/test_errores_con_codigo.py::test_siembra_error_crudo_de_docker_y_entorno_aislado_no_sale_al_cliente PASSED [ 92%]
tests/test_errores_con_codigo.py::test_siembra_error_crudo_supabase_nunca_sale_al_cliente PASSED [ 94%]
tests/test_errores_con_codigo.py::test_control_rojo_falla_si_falta_manejador_o_error_sale_sin_codigo PASSED [ 97%]
tests/test_errores_con_codigo.py::test_codigos_emitidos_pertenecen_siempre_a_lista_cerrada PASSED [100%]

======================== 38 passed, 1 warning in 0.94s ========================
```

### 2.2 Regresión completa de la API (A14.1 — sin cambios en estados HTTP existentes)

Ejecución completa sin corpus (`cd api && .\.venv\Scripts\pytest --ignore-glob='*/tests/corpus*' -q`):

```text
1132 passed, 3 skipped, 1 warning in 82.79s (0:01:22)
```

---

## 3. Control Rojo — Código quitado de una ruta (SP8-A14.3)

Para demostrar el criterio **A14.3**, se retiró temporalmente el uso de `error_http` con código cerrado en `api/app/rutas/analisis.py` línea 115 (`ultimo_analisis`), reemplazando `raise error_http(404, "no_encontrado", MENSAJE_SIN_ANALISIS)` por `raise HTTPException(status_code=404, detail=MENSAJE_SIN_ANALISIS)`.

### 3.1 Ejecución en Control Rojo (Falla provocada)

Al ejecutar `.\.venv\Scripts\pytest tests/test_errores_con_codigo.py -v` con esa ruta sin código explícito, la prueba de auditoría se puso en rojo de inmediato señalando el archivo y la línea exacta:

```text
tests/test_errores_con_codigo.py::test_auditoria_errores_encuentra_manejadores_y_rutas_con_codigo FAILED [  2%]
...
================================== FAILURES ===================================
_______ test_auditoria_errores_encuentra_manejadores_y_rutas_con_codigo _______

    def test_auditoria_errores_encuentra_manejadores_y_rutas_con_codigo():
        """A14.1: Todos los manejadores comunes y módulos de análisis/IA asignan códigos cerrados."""
>       resultado = auditar_errores_rutas(app)
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_errores_con_codigo.py:120: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

app = <fastapi.applications.FastAPI object at 0x000001AC3AD302C0>

    def auditar_errores_rutas(app: FastAPI) -> dict[str, Any]:
...
        if sin_codigo:
>           raise RutaSinCodigoError(
                "Se detectaron excepciones HTTPException sin código cerrado del contrato v0.8 en "
                f"rutas de análisis/IA: {', '.join(sin_codigo)}. Usa `error_http(status, codigo, mensaje)`."
            )
E           app.errores.RutaSinCodigoError: Se detectaron excepciones HTTPException sin código cerrado del contrato v0.8 en rutas de análisis/IA: analisis.py:115. Usa `error_http(status, codigo, mensaje)`.

app\errores.py:354: RutaSinCodigoError
=========================== short test summary info ===========================
FAILED tests/test_errores_con_codigo.py::test_auditoria_errores_encuentra_manejadores_y_rutas_con_codigo
=================== 1 failed, 37 passed, 1 warning in 1.24s ===================
```

Tras restaurar `raise error_http(404, "no_encontrado", MENSAJE_SIN_ANALISIS)` en `api/app/rutas/analisis.py`, las **38 pruebas** de `tests/test_errores_con_codigo.py` y las **1132 pruebas** de la suite regresaron a verde.

---

## 4. Criterios de aceptación cubiertos

| Subactividad | Criterio | Estado |
|---|---|---|
| **SP8-A14.1** | Todo error de las rutas de análisis e IA responde `{codigo, mensaje}` con un código de la lista cerrada; auditoría y recorrido fallan si alguna ruta emite error sin `codigo` | Cumplido (`38 passed` en `test_errores_con_codigo.py`, `1132 passed` en regresión completa) |
| **SP8-A14.2** | El texto crudo del proveedor de IA, de Docker / entorno aislado, del motor o de Supabase nunca llega al cliente | Cumplido (siembra verificada en `test_errores_con_codigo.py`) |
| **SP8-A14.3** | Control rojo con el código quitado de una ruta (`analisis.py:115`) falla en `pytest` y se documenta en `toribio-errores-s8.md` | Cumplido (sección 3) |
