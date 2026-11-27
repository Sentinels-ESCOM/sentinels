# SP10-A19 · Barrido de autorización con dos cuentas (RN-05)

Juan José Valois Domínguez · Plataforma · rama `test/plataforma/autorizacion` (sale de `develop` en
`3d4facc`) · 26-nov-2026

RN-05: cada usuario solo ve y cambia lo suyo. Hasta el Sprint 9 cada ruta tenía su propia prueba de dos
cuentas, escrita a mano y por separado. Este barrido prueba **todas** las rutas de la API con una sola
lista, sacada del propio `/openapi.json`. Si alguien agrega una ruta y no la clasifica, la prueba se pone
roja.

## Qué se entregó

| Sub | Qué | Dónde | Estado |
|---|---|---|---|
| A19.1 | Tabla de las 38 rutas, **generada por un comando** que lee `/openapi.json`, con lo que debe pasar con la cuenta dueña, con otra cuenta y sin sesión | `herramientas/sp10/tabla_autorizacion.py` · tabla en «A19.1» de este archivo | Hecho |
| A19.2 | Pruebas pytest por ruta: otra cuenta da 404 en las 26 rutas de proyecto; sin sesión da 401 en todas; las de `/admin` dan 403 a quien no es administrador | `api/tests/test_autorizacion_barrido.py` | Hecho: 135 pruebas en verde en local y la CI en verde en el [PR #373](https://github.com/luisfernandomtzg/sentinels/pull/373/checks) |
| A19.3 | Ruta que deje ver o cambiar algo ajeno | Este archivo | **Ninguna** |

## Cómo funciona

1. **Clases de rutas, escritas a mano.** En `test_autorizacion_barrido.py` cada ruta (método y ruta) está
   escrita a mano en una de cuatro clases, con lo que debe pasar en cada caso:
   - **De proyecto (26):** reciben `{id}` o `{proyecto_id}`.
   - **De administración (2):** `GET` y `PUT /admin/configuracion`.
   - **De la propia cuenta (9):** no reciben proyecto, como `/proyectos`, `/inicio`, `/cuota` o
     `/github/*`.
   - **Pública (1):** `/health`.

   Los esperados se escribieron antes de correr, no se derivan del código que se prueba.
2. **La lista sale del OpenAPI.** `test_cada_ruta_del_openapi_esta_clasificada` compara las rutas de
   `app.openapi()` (lo mismo que sirve `/openapi.json`) con las cuatro clases. Si sobra o falta una, la
   prueba falla. Otra prueba comprueba que las «de proyecto» son exactamente las que llevan `{id}` o
   `{proyecto_id}` en la ruta.
3. **Dos cuentas con datos reales.** Ana es dueña del proyecto y administradora; Beto no es ninguna de
   las dos. Antes de cada prueba, Ana tiene:
   - un zip subido;
   - una versión guardada en el editor;
   - un análisis con hallazgos;
   - su contexto;
   - la aceptación de IA.

   Así `{hid}`, `{aid}` y `{version}` existen de verdad, y el 404 de Beto no puede venir de «el dato no
   existe».
4. **Cuerpos válidos.** Cada petición lleva un cuerpo válido (zip, JSON, parámetro `ruta`). Así el 404 o
   el 403 no puede venir de un cuerpo mal formado.
5. **«No cambió nada».** Antes y después de cada petición de Beto, o de cada petición sin sesión, se
   copia el estado completo de la base simulada y se comparan: debe quedar idéntico. Así se comprueba
   «ver» (la respuesta trae solo `{codigo, mensaje}` y no menciona el id del proyecto de Ana) y también
   «cambiar».
6. **Control con la dueña.** La misma petición, con Ana, no da 401, 403, 404 ni 5xx. Sin este control, un
   404 que la ruta le diera a todos pasaría por «autorización correcta».
7. **Sin red.** La IA es el proveedor simulado y GitHub es el simulado de `tests/github_falso.py`. La
   descarga pública de GitHub y `contexto_guardado` se reemplazan igual que en `test_github_ruta.py` y
   `test_contexto_ia.py`, y pytest-socket bloquea cualquier conexión.

## A19.1 · Tabla de rutas

Comando (desde la raíz, con la API local corriendo en el puerto 8765 y el entorno de `api/` activo):

```
python -m uvicorn app.main:app --port 8765          # en api/
python herramientas/sp10/tabla_autorizacion.py --origen http://127.0.0.1:8765/openapi.json
```

Salida, tal cual (código de salida 0):

Generada por `python herramientas/sp10/tabla_autorizacion.py --origen http://127.0.0.1:8765/openapi.json`
el 2026-11-26T18:28-06:00 sobre el commit 3d4facc (API Sentinels API 0.2.0).

Total: 38 rutas · de proyecto: 26 · de administración: 2 · de la cuenta: 9 · pública: 1 · sin clasificar: 0

| # | Método | Ruta | Clase | Cuenta dueña | Otra cuenta | Sin sesión |
|---|---|---|---|---|---|---|
| 1 | DELETE | `/proyectos/{id}` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 2 | GET | `/proyectos/{id}` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 3 | POST | `/proyectos/{id}/analisis` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 4 | GET | `/proyectos/{id}/analisis/ultimo` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 5 | GET | `/proyectos/{id}/analisis/{aid}/reporte` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 6 | POST | `/proyectos/{id}/analisis/{aid}/resumen` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 7 | GET | `/proyectos/{id}/archivos` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 8 | GET | `/proyectos/{id}/archivos/contenido` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 9 | PUT | `/proyectos/{id}/archivos/contenido` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 10 | GET | `/proyectos/{id}/contexto` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 11 | PUT | `/proyectos/{id}/contexto` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 12 | GET | `/proyectos/{id}/contexto/elementos` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 13 | PUT | `/proyectos/{id}/contexto/elementos` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 14 | POST | `/proyectos/{id}/github` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 15 | POST | `/proyectos/{id}/hallazgos/{hid}/explicacion` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 16 | POST | `/proyectos/{id}/pegado` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 17 | POST | `/proyectos/{id}/reglas/probar` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 18 | GET | `/proyectos/{id}/versiones` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 19 | GET | `/proyectos/{id}/versiones/{version}/contenido` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 20 | POST | `/proyectos/{id}/zip` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 21 | DELETE | `/proyectos/{proyecto_id}/aceptacion-ia` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 22 | GET | `/proyectos/{proyecto_id}/aceptacion-ia` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 23 | POST | `/proyectos/{proyecto_id}/aceptacion-ia` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 24 | POST | `/proyectos/{proyecto_id}/contexto/procesar` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 25 | POST | `/proyectos/{proyecto_id}/hallazgos/{hid}/alternativas` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 26 | POST | `/proyectos/{proyecto_id}/hallazgos/{hid}/correccion` | de proyecto | pasa: ni 401/403/404 ni 5xx | 404, sin cambiar nada | 401 |
| 27 | GET | `/admin/configuracion` | de administración | la administradora pasa | 403 si no es administradora, sin cambiar nada | 401 |
| 28 | PUT | `/admin/configuracion` | de administración | la administradora pasa | 403 si no es administradora, sin cambiar nada | 401 |
| 29 | GET | `/admin/sesion` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 30 | GET | `/cuota` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 31 | DELETE | `/github/conexion` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 32 | POST | `/github/conexion` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 33 | GET | `/github/instalar` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 34 | GET | `/github/repos` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 35 | GET | `/inicio` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 36 | GET | `/proyectos` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 37 | POST | `/proyectos` | de la cuenta | pasa con lo suyo | solo ve lo suyo (no hay proyecto ajeno en la ruta) | 401 |
| 38 | GET | `/health` | pública | 200 | 200 | 200 |

Notas sobre la tabla:

- `GET /admin/sesion` es **de la cuenta**, no de administración: a quien no es administrador le responde
  `200 {"administrador": false}`, a propósito, porque la web lo usa para decidir si muestra el enlace a
  `/admin`. Lo prueba `test_admin_sesion_dice_quien_es_administrador_sin_403`.
- En las rutas de la cuenta, «otra cuenta» no aplica como ruta ajena, porque la ruta no recibe el id de
  nadie. Lo que se prueba es que cada quien ve solo lo suyo: Beto no ve el proyecto de Ana en
  `GET /proyectos` ni en `GET /inicio`, y Ana sí (`test_beto_no_ve_el_proyecto_de_ana_en_sus_listas`).

## A19.2 · Pruebas

`api/tests/test_autorizacion_barrido.py`, 135 pruebas (casos parametrizados):

| Prueba | Casos | Qué comprueba |
|---|---|---|
| `test_cada_ruta_del_openapi_esta_clasificada` | 1 | Las 38 rutas del OpenAPI están en exactamente una clase (26 / 2 / 9 / 1) |
| `test_las_rutas_de_proyecto_son_las_que_reciben_un_proyecto` | 1 | Las 26 «de proyecto» son las que llevan `{id}` o `{proyecto_id}` |
| `test_otra_cuenta_recibe_404_y_no_cambia_nada` | 26 | Beto, con el proyecto de Ana: 404 con solo `{codigo, mensaje}`, sin el id de Ana y sin cambiar nada |
| `test_ruta_de_proyecto_sin_sesion_da_401` | 52 | Rutas de proyecto, sin token y con token falso: 401 `sin_sesion`, sin cambiar nada |
| `test_control_la_duena_pasa_la_autorizacion` | 26 | Ana, con la misma petición: ni 401, 403, 404 ni 5xx |
| `test_quien_no_es_administrador_recibe_403_y_no_cambia_nada` | 2 | Beto en `/admin/configuracion`: 403 `sin_permiso`, sin cambiar nada |
| `test_administracion_sin_sesion_da_401` | 4 | `/admin/configuracion` sin token y con token falso: 401 |
| `test_control_la_administradora_pasa` | 2 | Ana en `/admin/configuracion`: 200 |
| `test_ruta_de_la_cuenta_sin_sesion_da_401` | 18 | Las 9 rutas de la cuenta, sin token y con token falso: 401, sin cambiar nada |
| `test_beto_no_ve_el_proyecto_de_ana_en_sus_listas` | 1 | `GET /proyectos` y `GET /inicio` con Beto no traen el proyecto de Ana; con Ana sí |
| `test_admin_sesion_dice_quien_es_administrador_sin_403` | 1 | `/admin/sesion`: Ana `true`, Beto `false` (200) |
| `test_health_es_publica` | 1 | `/health` sin sesión: 200 |

Corrida del 26-nov-2026, 18:28 (hora de la Ciudad de México), sobre `3d4facc` más los dos archivos
nuevos, en una laptop con Windows 11 (10.0.26300) y Python 3.13.1. La CI corre con Python 3.12.

```
> cd api; python -m pytest -v -p no:cacheprovider tests/test_autorizacion_barrido.py
======================= 135 passed, 1 warning in 33.20s =======================
```

Suite completa de la API, para comprobar que no se rompió nada (misma máquina, 18:18):

```
> cd api; python -m pytest -q -p no:cacheprovider
1323 passed, 5 skipped, 1 warning in 117.38s (0:01:57)
```

El único aviso (`warning`) es el de Starlette sobre `httpx` en `TestClient`, que ya salía antes de este
cambio.

### ¿Las pruebas detectan una falla de verdad?

Para comprobarlo, quité **temporalmente** la revisión de dueño de `proyecto_propio` en `api/app/deps.py`
(cambié `if supabase.obtener_proyecto(sesion.token, id) is None:` por `if False:`) y corrí el barrido.
Después regresé el archivo a como estaba con `git checkout -- api/app/deps.py`: no forma parte de esta
entrega.

```
11 failed, 124 passed, 1 warning in 35.46s
```

Las 11 que se pusieron rojas son las rutas donde `proyecto_propio` es la **única** barrera de la API.
Sin ella, Beto vería o cambiaría el proyecto de Ana:

`GET /proyectos/{id}/archivos` · `GET /proyectos/{id}/contexto` · `GET /proyectos/{id}/contexto/elementos` ·
`GET /proyectos/{id}/versiones` · `POST /proyectos/{id}/analisis` · `POST /proyectos/{id}/github` ·
`POST /proyectos/{id}/pegado` · `POST /proyectos/{id}/zip` · `PUT /proyectos/{id}/archivos/contenido` ·
`PUT /proyectos/{id}/contexto` · `PUT /proyectos/{id}/contexto/elementos`

Las otras 15 rutas de proyecto siguieron dando 404, porque tienen una segunda revisión: la propia ruta
vuelve a buscar el proyecto o el hallazgo filtrando por dueño. Es defensa en profundidad, y conviene no
quitarla.

### CI

PR [#373](https://github.com/luisfernandomtzg/sentinels/pull/373) a `develop`, sobre el commit
`7031cc2`. La CI de GitHub Actions pasó con las dos revisiones en verde
([checks](https://github.com/luisfernandomtzg/sentinels/pull/373/checks)), el 26-nov-2026 antes del
cierre de las 20:00:

| Revisión | Resultado |
|---|---|
| CI / API (pytest) (pull_request) | Pasó, en 1 min |
| CI / Web (lint, build y test) (pull_request) | Pasó, en 3 min |

GitHub también indica que no hay conflictos con `develop`.

## A19.3 · Rutas que dejan ver o cambiar algo ajeno

**Ninguna.** Ninguna de las 38 rutas dejó ver ni cambiar algo de otra cuenta. No hubo nada que avisarle a
Luis Fernando en privado.

Observación, que **no** es fuga: `DELETE /github/conexion` declara `cliente_github` en el decorador
(`dependencies=[...]`), y esa dependencia corre antes que la sesión. Por eso, en un servidor **sin** las
variables de la app de GitHub, una petición sin sesión recibe `503 "La conexión con GitHub no está
configurada en el servidor."` en vez de 401. No borra nada ni deja ver nada. Con GitHub configurado,
como está en Render, responde 401, y así lo prueba el barrido. Si se quiere el 401 en todos los casos, el
cambio le toca a quien es dueño de `github_cuenta.py`: poner la sesión antes. No es parte de esta
actividad.

## Lo que no incluye y sus límites

- **Las reglas de acceso (RLS) de la base real no se prueban aquí.** El Supabase de estas pruebas es el
  falso de `api/tests/conftest.py`, que filtra por dueño como lo hace la RLS. El barrido demuestra que
  **la API** revisa al dueño; las políticas de Supabase tienen sus propias pruebas SQL
  (`supabase/tests/`) y las aplica Luis tras auditarlas. Cambiar políticas no entra en A19.
- No se probó contra la API desplegada en Render. Todo corre en local con la base simulada, igual que
  la CI.
- No se cambió ningún archivo de `api/app/`: solo se agregaron la prueba y la herramienta.

## Qué hice, con mis palabras

Un archivo que describe las rutas y sus comandos generados en cada una segun si pertemecen a administracion, proyectos, propia cuenta y pública, Además se revisaron 135 pruebas con un resumen, y no se tocan las reglas de acceso de la Supabase real ni la API desplegada.
