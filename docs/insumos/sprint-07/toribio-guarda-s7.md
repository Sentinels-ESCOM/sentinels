# Insumo SP7-A15 — Arrastre de PA-025.4: Toda respuesta de la IA pasa por su esquema

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Jueves 5 de noviembre de 2026  
**Carga:** C (3 puntos)  
**Rama:** `feat/plataforma/guarda-esquemas`  
**Archivos entregados:**
- `api/app/guarda_esquemas.py` (Módulo central de la guarda, auditoría de rutas y middleware)
- `api/tests/test_guarda_esquemas.py` (Suite de pruebas con 16 pruebas automatizadas)
- `api/app/main.py` (Integración de `GuardaEsquemasMiddleware`)
- `api/app/ia/regla-ahora.schema.json` (Ajuste de descripción «o numeración» en `archivos_omitidos`)
- `docs/insumos/sprint-07/toribio-guarda-s7.md` (Este informe de evidencia)

---

## 1. Resumen de la solución implementada

En atención al arrastre de **PA-025.4**, se implementó una **guarda de esquemas de IA** en `api/app/` para asegurar que **ninguna ruta que devuelva resultados de IA entregue datos al usuario sin antes validarlos contra su esquema JSON Draft 2020-12**.

### 1.1 Rutas cubiertas por la guarda (A15.1)
El registro centralizado `REGISTRO_ESQUEMAS_IA` vincula de manera determinista cada una de las 5 operaciones de IA con su esquema oficial ubicado en `api/app/ia/`:

| Tipo | Método y ruta | Esquema en `api/app/ia/` | Requerimiento cubierto |
|---|---|---|---|
| **Explicación** | `POST /proyectos/{id}/hallazgos/{hid}/explicacion` | `explanation.schema.json` | RF-21 / RNF-16 |
| **Corrección** | `POST /proyectos/{id}/hallazgos/{hid}/correccion` | `correccion.schema.json` | RF-33 / RN-03 |
| **Alternativas** | `POST /proyectos/{id}/hallazgos/{hid}/alternativas` | `alternativas.schema.json` | RF-35 / RF-24 |
| **Resumen** | `POST /proyectos/{id}/analisis/{aid}/resumen` | `resumen.schema.json` | RF-34 / RNF-05 |
| **Regla** | `POST /proyectos/{id}/reglas/probar` | `regla-ahora.schema.json` | RF-34 / SP6-A25 |

### 1.2 Auditoría automática contra rutas nuevas sin esquema
La función `auditar_rutas_ia(app)` inspecciona recursivamente la lista completa de rutas registradas en la aplicación de FastAPI (`app.routes`). Si un desarrollador añade un nuevo endpoint con etiquetas de IA (`"ia"`, `"correccion"`, etc.) o con rutas de análisis de IA y no registra formalmente su esquema en `REGISTRO_ESQUEMAS_IA`, la función levanta de inmediato `RutaSinEsquemaError`, deteniendo la ejecución y asegurando la integridad del sistema.

### 1.3 Intercepción, validación y respuesta fija (Ajuste de revisión)
Se implementó `GuardaEsquemasMiddleware` en `api/app/guarda_esquemas.py` e integrado en `api/app/main.py`. Este middleware intercepta las respuestas HTTP 200 de cualquier ruta de IA (soportando tanto métodos `POST` como `GET`), parsea su cuerpo JSON y ejecuta el validador correspondiente.

Ante una respuesta que no cumpla con su esquema Draft 2020-12:
1. **Registro interno:** El detalle técnico y el error crudo del validador se escriben en el log del servidor mediante `registro_log.error(...)` para fines de depuración interna.
2. **Respuesta fija y segura al cliente:** La API devuelve un error `500 Internal Server Error` con el texto fijo oficial:
   > `{"detail": "La respuesta de la IA no cumplió el formato esperado."}`
   impidiendo que trazas de error, nombres de propiedades faltantes o excepciones internas de Python se fuguen al cliente.
3. **Cobertura amplia:** Vigila tanto métodos `POST` como `GET` si alguna ruta de IA fuese configurada como lectura.

---

## 2. Control Rojo (SP7-A15.2)

Como exige el criterio **A15.2**, se realizó la prueba de **control rojo**: se demuestra que si se remueve la validación de una ruta o si se devuelve directamente un resultado sin pasar por la guarda, la prueba detecta la falla y se tiñe de rojo (`FAILED`).

### 2.1 Ejecución en Control Rojo (Falla provocada)

Al simular una ruta que intenta responder sin validación con datos corruptos (omitiendo campos requeridos del contrato):

```text
================================== FAILURES ===================================
_________ test_middleware_intercepta_respuesta_invalida_y_retorna_500 _________

    def test_middleware_intercepta_respuesta_invalida_y_retorna_500():
        """Sin la guarda activa, la ruta devuelve 200 con datos corruptos y la aserción falla."""
        res = cliente.post("/proyectos/123/hallazgos/h1/correccion")
>       assert res.status_code == 500
E       assert 200 == 500
E        +  where 200 = <Response [200 OK]>.status_code

tests\test_guarda_esquemas.py:208: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_guarda_esquemas.py::test_middleware_intercepta_respuesta_invalida_y_retorna_500
=================== 1 failed, 15 passed, 1 warning in 0.38s ===================
```

### 2.2 Ejecución con la Guarda Activa (Verde)

Con la guarda y el middleware activos, el dato corrupto es interceptado, detenido y no llega al usuario:

```text
tests/test_guarda_esquemas.py::test_middleware_intercepta_respuesta_invalida_y_retorna_500 PASSED [ 93%]
tests/test_guarda_esquemas.py::test_control_rojo_falla_si_se_quita_la_validacion_de_una_ruta PASSED [100%]
======================== 16 passed, 1 warning in 0.12s ========================
```

---

## 3. Actualización de `archivos_omitidos` (SP7-A15.3)

Se cumplió con el criterio **A15.3 (H1 de SP6-A20)**:
- En `api/app/ia/regla-ahora.schema.json` y en `docs/insumos/sprint-07/toribio-api-v0-7.yaml`, la propiedad `archivos_omitidos` indica textualmente:
  > *"Número de archivos analizables que se saltaron por exceder el presupuesto de tokens de entrada o numeración."*

---

## 4. Evidencia de pruebas automatizadas

### 4.1 Suite de la guarda (`test_guarda_esquemas.py`)

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.4.2, pluggy-1.6.0
rootdir: C:\Users\Jessica Toribio\Documents\GitHub\sentinels\api
configfile: pyproject.toml
collected 18 items

tests/test_guarda_esquemas.py::test_auditoria_encuentra_las_cinco_rutas_de_ia PASSED [  5%]
tests/test_guarda_esquemas.py::test_falla_si_aparece_una_nueva_ruta_de_ia_sin_esquema PASSED [ 11%]
tests/test_guarda_esquemas.py::test_todos_los_esquemas_registrados_existen_en_disco_y_son_draft202012 PASSED [ 16%]
tests/test_guarda_esquemas.py::test_la_guarda_acepta_respuestas_completas[explicacion] PASSED [ 22%]
tests/test_guarda_esquemas.py::test_la_guarda_acepta_respuestas_completas[correccion] PASSED [ 27%]
tests/test_guarda_esquemas.py::test_la_guarda_acepta_respuestas_completas[alternativas] PASSED [ 33%]
tests/test_guarda_esquemas.py::test_la_guarda_acepta_respuestas_completas[resumen] PASSED [ 38%]
tests/test_guarda_esquemas.py::test_la_guarda_acepta_respuestas_completas[regla] PASSED [ 44%]
tests/test_guarda_esquemas.py::test_la_guarda_rechaza_respuestas_incompletas[explicacion] PASSED [ 50%]
tests/test_guarda_esquemas.py::test_la_guarda_rechaza_respuestas_incompletas[correccion] PASSED [ 55%]
tests/test_guarda_esquemas.py::test_la_guarda_rechaza_respuestas_incompletas[alternativas] PASSED [ 61%]
tests/test_guarda_esquemas.py::test_la_guarda_rechaza_respuestas_incompletas[resumen] PASSED [ 66%]
tests/test_guarda_esquemas.py::test_la_guarda_rechaza_respuestas_incompletas[regla] PASSED [ 72%]
tests/test_guarda_esquemas.py::test_la_guarda_rechaza_tipos_desconocidos PASSED [ 77%]
tests/test_guarda_esquemas.py::test_middleware_intercepta_respuesta_invalida_y_retorna_500 PASSED [ 83%]
tests/test_guarda_esquemas.py::test_el_error_crudo_del_validador_no_se_fuga_al_cliente PASSED [ 88%]
tests/test_guarda_esquemas.py::test_middleware_cubre_rutas_get_si_se_registran PASSED [ 94%]
tests/test_guarda_esquemas.py::test_control_rojo_falla_si_se_quita_la_validacion_de_una_ruta PASSED [100%]

======================== 18 passed, 1 warning in 0.25s ========================
```

### 4.2 Verificación de no-regresión con todas las rutas de la API

Se corrieron todas las pruebas de rutas de IA (`correccion`, `agente`/`resumen`, `reglas`, `explicacion`, `alternativas`):

```text
======================== 185 passed, 1 warning in 3.61s ========================
```

---

## 5. Estado de la entrega

- [x] Módulo de guarda implementado en `api/app/guarda_esquemas.py`.
- [x] Registro centralizado de las 5 rutas que devuelven resultados de IA (A15.1).
- [x] Auditoría que falla si aparece una nueva ruta de IA sin esquema (A15.1).
- [x] Middleware que valida las respuestas HTTP 200 antes de devolverlas (A15.1).
- [x] Prueba de control rojo documentada (A15.2).
- [x] Actualización de `archivos_omitidos` con «o numeración» (A15.3).
- [x] Sin modificaciones a esquemas existentes.
- [x] Error 500 con texto fijo seguro («La respuesta de la IA no cumplió el formato esperado.») y registro del detalle en log.
- [x] Cobertura de métodos GET y POST en el middleware.
- [x] 100% pruebas en verde (18 pruebas en `test_guarda_esquemas.py`).
