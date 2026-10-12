# SP3-A01 y SP3-A03 — Carga de código y contexto en la API

- **Actividades:** SP3-A01 «Crear proyecto y subir zip en la API» · SP3-A03 «Pegar código y guardar contexto»
- **Responsable:** Alma Jessica Toribio Segura (Plataforma)
- **Fecha:** sábado 10 de octubre de 2026
- **Rama y PR:** `feat/plataforma/api-carga-contexto` → `develop` (A01.1 se integró antes, en `feat/plataforma/api-proyectos`)

## Subactividades

| Id | Estado | Dónde está la evidencia |
|---|---|---|
| A01.1 OpenAPI v0.2 y POST/GET /proyectos | ✓ | `docs/insumos/sprint-03/toribio-api-v0-2.yaml`; `api/app/rutas/proyectos.py`; `api/tests/test_proyectos.py` |
| A01.2 La API identifica al usuario con su token y consulta con ese token | ✓ | `api/app/auth.py` y `api/app/supabase.py` (llave anon + token del usuario, sin `service_role`); prueba de 401 en cada ruta |
| A01.3 Migración de `archivos` con RLS y borrado en cascada | ✓ | `supabase/migrations/20261010120000_sp3_a01_archivos_rls.sql` |
| A01.4 POST …/zip, GET …/archivos, DELETE /proyectos/{id} | ✓ | `api/app/rutas/carga.py`, `api/app/rutas/proyectos.py`; salida de pytest (abajo) |
| A01.5 pytest: dos cuentas, zip limpio aceptado, zip con `../` → 422 | ✓ | `api/tests/test_carga.py`; salida de pytest (abajo) |
| A03.1 POST /proyectos/{id}/pegado | ✓ | `api/app/rutas/carga.py`; `api/tests/test_carga.py` |
| A03.2 Tabla `contextos` con RLS y PUT/GET /proyectos/{id}/contexto | ✓ | `supabase/migrations/20261010120100_sp3_a03_contextos_rls.sql`; `api/app/rutas/contexto.py`; `api/tests/test_contexto.py` |
| A03.3 pytest de las dos rutas y este archivo con la salida | ✓ | sección «Salida de pytest» |
| Prueba manual con dos cuentas reales en Supabase | ✗ | Pendiente; no se alcanzó a hacer. Ver «Lo que falta» |

## Qué se hizo

| Ruta | Qué hace | Errores |
|---|---|---|
| `POST /proyectos/{id}/zip` | Valida el zip con `validar_zip` (A04.1) y, si pasa, guarda los archivos como texto | 401, 404, 422 (con el motivo), 503 |
| `POST /proyectos/{id}/pegado` | Guarda un archivo `.py` pegado, con su conteo de líneas | 401, 404, 422, 503 |
| `GET /proyectos/{id}/archivos` | Lista ruta, líneas y si es analizable (no devuelve el contenido) | 401, 404, 503 |
| `DELETE /proyectos/{id}` | Borra el proyecto; la base borra en cascada sus archivos y su contexto (RN-07) | 401, 404, 503 |
| `PUT /proyectos/{id}/contexto` | Guarda el contexto en lenguaje natural (hasta 20 000 caracteres) | 401, 404, 422, 503 |
| `GET /proyectos/{id}/contexto` | Lee el contexto; sin contexto devuelve texto vacío y el proyecto funciona igual (RN-08) | 401, 404, 503 |

Además se agregó CORS para que la web pueda llamar a la API: por defecto permite `http://localhost:3000` y la web de Vercel, y se cambia con la variable `CORS_ORIGENES`.

## Decisiones

- **El código del usuario nunca se ejecuta.** Se guarda y se lee como texto. El zip se lee en memoria, sin extraerse al disco. Hay una prueba para el zip y otra para el pegado: el archivo intenta crear un archivo marcador, y la prueba comprueba que no existe.
- **Zip y pegado reemplazan el código anterior del proyecto**, no lo suman. Una función compartida, `guardar_archivos` (`api/app/archivos.py`), lo hace para que la carga por GitHub (A02) guarde igual.
- **Un proyecto ajeno o inexistente responde 404**, nunca 403, para no revelar que existe (RN-05).
- **Todos los errores usan `{"detail": "texto en español"}`**, también los 422 de validación.
- **Límites:** zip de hasta 5 MB, 200 archivos, 20 MB descomprimido y compresión de hasta 100:1 (los fija `validar_zip` y se pueden cambiar con variables); código pegado de hasta 200 KB; contexto de hasta 20 000 caracteres. El nombre del archivo pegado debe terminar en `.py` y no llevar carpetas.
- **Bytes nulos:** `validar_zip` solo revisa los primeros 1 024 bytes de cada archivo. Al guardar se quitan los bytes nulos del resto, porque la base no los admite.
- **Mezcla con A08.** `main.py`, `supabase.py` y `conftest.py` también los edita Luis Fernando (aceptación de IA y cuota diaria). Se conservaron sus rutas, métodos y pruebas, y se agregaron los nuevos al lado.

## Salida de pytest

Comando, desde `api/` con el entorno activado:

```
pytest -q
```

Resultado:

```
177 passed, 1 warning in 1.11s
```

El aviso es una deprecación de `httpx` en el cliente de pruebas de Starlette y no afecta. Las pruebas no usan red ni llaves: Supabase se simula en memoria (`api/tests/conftest.py`) y el cliente real se prueba con `httpx.MockTransport`. Las 177 incluyen las de otras actividades (A04 y A08).

Lo que cubren las pruebas de esta entrega:

- Sin token, o con un token inválido, cada ruta responde 401.
- Dos cuentas: una no ve, no sube ni borra los archivos de la otra (404), y lo de la dueña queda intacto.
- Zip limpio aceptado y guardado como texto; zip con `../` rechazado con 422 y sin guardar nada; archivo que no es zip y zip más grande que el límite, 422.
- Subir otro zip reemplaza el anterior; el listado va ordenado y sin contenido.
- Pegado válido; 422 si está vacío, pesa más de 200 KB, el nombre no es `.py` o lleva carpetas, o trae bytes nulos.
- Contexto: sin contexto devuelve texto vacío; se guarda, se lee y se reemplaza; 20 000 caracteres se aceptan y 20 001 dan 422.
- Borrar un proyecto borra sus archivos y su contexto.
- Si Supabase no responde, 503 con un mensaje en español.
- CORS: la web de Vercel y `localhost:3000` están permitidas; cualquier otro origen, no.

Lint: `ruff check .` no marca errores en los archivos de esta entrega. Marca 8 en `api/app/ingesta/validacion.py` y `api/tests/test_validacion_zip.py` (A04, de Mauricio); ya se les avisó y no se tocaron.

## Lo que falta

- **Prueba manual con dos cuentas reales:** no se hizo. Pasos pendientes: crear un proyecto con la cuenta A, subir un zip limpio (200), un zip con `../` (422), y pedir los archivos con la cuenta B (404). Cuando se haga, se agregan aquí las capturas, sin correos, tokens ni llaves visibles.
- **Migraciones en Supabase PRUEBAS del equipo:** las dos migraciones están en el repo y se aplicaron en un proyecto de Supabase propio; falta aplicarlas en PRUEBAS.
- **Reemplazo no atómico:** zip y pegado primero borran los archivos anteriores y después guardan los nuevos, en llamadas separadas. Si falla la segunda, el proyecto queda sin archivos y hay que volver a cargar.
- **Dirección de Vercel:** la dirección por defecto del CORS debe confirmarse con Juan José (A35).

## Dependencias

- **Usa:** `validar_zip` de Mauricio (A04.1) y la tabla `proyectos` con RLS de Jorge (A05).
- **Lo usan:** Diego (pantallas de proyectos y de carga), Juan José (`guardar_archivos` para la carga por GitHub), Francisco (pruebas de aceptación) y Sergio (el contexto que guarda A03.2 es el que procesa A07).
