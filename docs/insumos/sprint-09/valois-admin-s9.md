# SP9-A04 · Administración: cuota de consultas, reglas activas y modelo (RF-28)

Juan José Valois Domínguez · Plataforma · rama `feat/plataforma/administracion` (sale de `develop`
en `be54a76`) · 21-nov-2026

RF-28: un administrador cambia desde la web la cuota de consultas de IA, enciende o apaga reglas y
elige el modelo, sin tocar las variables de entorno de Render. **Lo que decide quién es
administrador es la base (RLS)**, no solo la API: la API usa siempre el token del usuario (llave
anon), nunca `service_role`.

## Qué se entregó

| Sub | Qué | Dónde | Estado |
|---|---|---|---|
| A04.1 | Migración con `administradores` y `configuracion` (RLS) + función `configuracion_vigente()`; prueba SQL de dos cuentas contando filas | `supabase/migrations/20261121120000_sp9_a04_administracion.sql`, `supabase/tests/sp9_a04_administracion.sql` | Hecho; **no aplicada** (la aplica Luis tras auditarla) |
| A04.2 | `GET /admin/sesion`, `GET` y `PUT /admin/configuracion` (403 `sin_permiso`); regla apagada fuera del análisis; cuota M → la consulta M + 1 no llega al proveedor | `api/app/rutas/admin.py`, `api/app/configuracion.py`, `api/tests/test_admin.py` | Hecho, 16 pruebas en verde |
| A04.3 | Página `/admin` (cuota, reglas, modelo Gemini o Claude Haiku), confirmación antes de guardar, estados del Sprint 8; enlace en la barra solo para administradores | `web/src/app/admin/page.tsx`, `web/src/components/sentinels/panel-administracion.tsx`, `web/src/lib/administracion.ts` | Código y pruebas hechos; **faltan las capturas** |
| A04.4 | Este archivo, con capturas | `docs/insumos/sprint-09/valois-admin-s9.md` | **Faltan las capturas** (ver «Capturas») |

## Cómo funciona

1. **Base (A04.1).** `administradores` tiene una fila por cuenta administradora. Cada usuario solo
   puede leer **su propia** fila (así la API sabe si responder 403) y nadie la escribe por la API.
   `configuracion` tiene **una sola fila** (`id = 1`): `consultas_ia_por_dia` (0 a 1000),
   `reglas_apagadas` y `proveedor` (`gemini` o `claude`; `simulado` lo prohíbe un `check`). Solo un
   administrador la lee y la escribe. Para cualquier otra cuenta, `select count(*)` da **0** y su
   `update` afecta **0 filas** (RLS no da error, da cero).
2. **Lo que necesitan las demás cuentas.** Un usuario normal también necesita saber su cuota y qué
   reglas y proveedor aplican. Para eso está `configuracion_vigente()` (security definer): devuelve
   **solo esos tres valores**, que no son secretos (la cuota ya se ve en `GET /cuota`). Ninguna llave
   pasa por la base ni por `/admin`.
3. **API (A04.2).** La configuración es la misma para todos, así que la API la guarda en una caché
   del proceso por 30 s. La refresca `sesion_actual` antes de cada ruta. La leen:
   - **El análisis:** quita las reglas apagadas de los hallazgos **y** de `reglas_evaluadas` (RN-06:
     lo que no está ahí no se evaluó).
   - **La cuota:** el candado de consultas y `GET /cuota` usan `consultas_ia_por_dia`.
   - **El proveedor:** `provider_from_environment`, `proveedor_configurado()` y `/health` usan el
     elegido. Por eso la aceptación de IA pide aceptar el proveedor nuevo (RN-09, CU-09 C).

   **Sin fila de configuración, o si la migración no está aplicada, todo funciona como hoy:** con
   `LLM_CUOTA_DIARIA_POR_USUARIO`, `LLM_PROVEEDOR` y todas las reglas.
4. **Web (A04.3).** `/admin` tiene la cuota, una casilla por regla y la elección de modelo. Al
   guardar muestra un diálogo con lo que cambia; si cambia el modelo, avisa que cada persona tendrá
   que volver a aceptar el envío. La página tiene los estados «Cargando la configuración…», «Sin
   permiso» (403) y error con «Reintentar». El enlace «Administración» de la barra (también en el
   menú del teléfono) solo sale si `GET /admin/sesion` dice `administrador: true`.

**Cómo se nombra a un administrador:** no hay pantalla para eso (RF-31 no entra). Luis Fernando
agrega la fila como postgres; el SQL está comentado al final de la migración.

## Evidencia

Corrido el 21-nov-2026 en la laptop de Juan José (Windows 11).

### A04.1 · Prueba SQL de dos cuentas (Postgres 16.2 local, embebido con `pgserver`)

La prueba incluye la migración dos veces seguidas (idempotencia) y todo va dentro de
`begin … rollback`. Para correrla en local se agregó un preámbulo mínimo con lo que pone Supabase
(roles `anon`, `authenticated` y `service_role`, `auth.users` y `auth.uid()`); ese preámbulo no está
en el repo. Salida resumida:

```
                     prueba                     | filas
------------------------------------------------+-------
 Ana (administradora) ve filas de configuracion |     1

                      prueba                       | filas
---------------------------------------------------+-------
 Beto (no administrador) ve filas de configuracion |     0

NOTICE:  update de Beto sobre configuracion: 0 filas

                prueba                | consultas_ia_por_dia | reglas_apagadas | proveedor
--------------------------------------+----------------------+-----------------+-----------
 Beto lee por configuracion_vigente() |                    6 | {"ruff E501"}   | claude

ROLLBACK
```

Además, cada afirmación de la prueba pasó (`assert`): RLS activa en las dos tablas; `anon` no
ejecuta la función ni lee la tabla; nadie se nombra administrador por la API; Beto no ve la fila de
Ana en `administradores`; su `insert` falla; `simulado` lo rechaza el `check`; y el sello
`actualizado_por` lo pone la base (es de Ana).

### A04.2 · `pytest` (Python 3.13.1, `api/`)

`api/tests/test_admin.py`: **16 passed**. Entre ellas:

- `test_una_cuenta_que_no_es_administradora_recibe_403_sin_permiso`: GET y PUT de Beto → 403
  `sin_permiso`; no cambia nada.
- `test_lo_que_guarda_la_administradora_no_lo_lee_otra_cuenta`: 1 fila para Ana, 0 para Beto.
- `test_apagar_una_regla_la_quita_del_siguiente_analisis_y_encenderla_la_regresa`: con un archivo de
  2 defectos escritos a mano (D100 en la línea 1, E501 en la línea 2), apagar `ruff E501` lo quita
  de la lista y de `reglas_evaluadas` (total − 1). Al encenderla, regresa.
- `test_con_cuota_2_la_tercera_consulta_no_llega_al_proveedor`: cuota 2 → respuestas
  `[200, 200, 429]`; el proveedor recibió **2** llamadas; `GET /cuota` = `{usadas 2, limite 2, restantes 0}`.
- `test_cambiar_el_proveedor_cambia_el_que_se_usa_y_el_que_se_acepta`: con Claude, `/health` dice
  `claude-haiku-5-5` y a Beto se le pide aceptar Claude.
- `test_valores_invalidos_dan_422_y_no_se_guardan`: cuota 1001 o −1, una regla que no existe y
  `simulado` → 422.

Suite completa de la API: antes **1157 passed, 5 skipped**; después **1173 passed, 5 skipped**.
Los 5 *skipped* son los mismos de antes de este cambio.

Para que pase la prueba del contrato (`test_paridad_completa_entre_rutas_fastapi_y_contrato_v08`),
las tres rutas `/admin` y sus esquemas se **agregaron** a
`docs/insumos/sprint-08/toribio-api-v0-8.yaml` (121 líneas nuevas, ninguna cambiada; hay que
avisar a Jessica, que es la dueña del contrato, y a Luis).

### A04.3 · Web

- `npx vitest run`: **446 passed** (44 archivos), de las cuales 15 son nuevas, en
  `src/lib/administracion.test.ts` y `src/components/sentinels/panel-administracion.test.tsx`
  (cargando, sin permiso, error con Reintentar, lista con los tres controles y enlace solo para
  administradores).
- `npm run lint`: sin errores.
- `npx tsc --noEmit`: sin errores.
- `npm run build`: **no se pudo correr en esta laptop**, porque la red bloquea la descarga de las
  fuentes de Google (`Failed to fetch IBM Plex Sans`). Es el mismo error en `develop`, sin relación
  con el cambio. Lo corre la CI del PR.

## Capturas (A04.3 y A04.4)

> **Pendiente de Juan José.** Para que `/admin` muestre datos reales en localhost, la migración tiene
> que estar en la base de PRUEBAS, y **solo Luis la aplica** (regla 9). Si no está aplicada a la hora
> de la captura, `/admin` muestra el error con «Reintentar»; capturarlo así también vale como estado
> de error, y se dice aquí.

Pasos (API y web locales, sección 6.6 de la guía):

1. Luis aplica la migración en PRUEBAS y agrega la cuenta A a `administradores`.
2. `uvicorn app.main:app --reload` en `api/` y `npm run dev` en `web/`.
3. Cuenta A (administradora): abre `http://localhost:3000/admin`. Debe salir el enlace
   «Administración» en la barra. Captura en claro y en oscuro.
4. Cuenta B (otro navegador o ventana privada): la barra **no** tiene el enlace. Abre `/admin` a mano
   y captura «Sin permiso» (403).
5. Antes y después de apagar una regla: con la cuenta A analiza un proyecto con líneas largas y
   captura el tablero con `ruff E501`. Apaga «ruff E501» en `/admin`, confirma, analiza otra vez y
   captura el tablero sin esa regla (ni en la lista ni en «reglas evaluadas»).

| Captura | Archivo |
|---|---|
| `/admin` con la administradora, claro | `capturas-admin/admin-claro.png` |
| `/admin` con la administradora, oscuro | `capturas-admin/admin-oscuro.png` |
| `/admin` con la cuenta B (Sin permiso, 403) | `capturas-admin/admin-sin-permiso.png` |
| Diálogo de confirmación antes de guardar | `capturas-admin/admin-confirmacion.png` |
| Tablero antes de apagar `ruff E501` | `capturas-admin/regla-antes.png` |
| Tablero después de apagar `ruff E501` | `capturas-admin/regla-despues.png` |

### Capturas tomadas (21-nov-2026, 19:55, localhost)

La migración **no estaba aplicada** a la hora de la captura y no había `api/.env` para levantar la
API en local. Por eso la web local (`npm run dev`, `http://localhost:3000/admin`) usó la API de
Render, que todavía no tiene las rutas `/admin` (esta rama no está desplegada). Lo que se ve:

- `/admin` muestra el **estado de error con «Reintentar»** en claro y en oscuro, con el título y la
  descripción de la página y solo tokens del sistema.
- El mensaje es «Not Found», el 404 de la API desplegada. No es un mensaje del diseño: sale así
  porque la ruta no existe en Render.
- La barra **no** tiene el enlace «Administración»: `GET /admin/sesion` falla y, como está
  programado, ante un error el enlace no aparece.
- Las capturas de la tabla de arriba (administradora, «Sin permiso» y regla antes y después)
  **no se pudieron tomar** hasta que Luis aplique la migración y la API con `/admin` esté
  desplegada o corra en local.

![/admin con error y Reintentar, claro](capturas-admin/admin-error-claro.png)

![/admin con error y Reintentar, oscuro](capturas-admin/admin-error-oscuro.png)

## Lo que no incluye

Bloquear o eliminar cuentas (RF-31), la cuota de análisis por día, y escribir o ver llaves desde la
web (nunca). Tampoco hay pantalla para nombrar administradores.

## Qué hice, con mis palabras

<!-- 3 a 5 líneas escritas por Juan José, sin IA -->
