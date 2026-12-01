# ADR-0010 — GitHub con la cuenta del usuario mediante una GitHub App

- **Estado:** propuesta
- **Fecha:** 2026-10-22 · **Decide:** Juan José Valois Domínguez (SP5-A10.1) · **Consultado:** Luis Fernando Martínez González (registra la app y teclea los secretos) · **Informado:** Diego González Hernández (pantalla, SP5-A11), Alma Jessica Toribio Segura (contrato v0.4, SP5-A36.1), equipo Sentinels

## Contexto y problema
Hoy `POST /proyectos/{id}/github` (SP3-A02, `api/app/ingesta/github.py`) solo descarga repositorios públicos por URL y
rechaza los privados. En la revisión del 20-oct la profesora pidió: *«que yo me pueda loguear con mi usuario y vea mis
proyectos que tengo ahí y cuál es el que quiero analizar… que solo usted le dé acceso a los repositorios»*. Eso exige
tres cosas: entrar con la cuenta de GitHub del usuario, ver también sus repositorios privados y que **el usuario elija
qué repositorios ve el sistema**. RF-04 se reescribe con este alcance. Restricciones: costo $0 (ADR-0002); la API habla
con Supabase solo con la llave anon y el token del usuario, sin `service_role` (`api/app/supabase.py`); cada usuario
solo ve lo suyo (RN-05); el código descargado se lee en memoria y nunca se ejecuta (ADR-0006, RN-01); y un token de
GitHub es un secreto: nunca en la base en claro, nunca en un log, nunca devuelto a la web.

## Opciones consideradas
1. **OAuth App** con el alcance `repo`. Es la única forma de leer privados con una OAuth App, y `repo` da lectura **y
   escritura** sobre **todos** los repositorios del usuario; no se puede limitar a algunos. Además el token no caduca y
   habría que guardarlo cifrado para usarlo después.
2. **Proveedor GitHub de Supabase Auth** (`provider_token`). Por debajo es una OAuth App: mismo alcance `repo` sobre
   todo; Supabase no guarda ni renueva el `provider_token`, y mezcla el inicio de sesión de Sentinels con GitHub.
3. **Token personal (fine-grained PAT) pegado por el usuario.** Sí permite elegir repositorios, pero obliga al usuario
   a crear y renovar tokens a mano, y Sentinels tendría que guardar ese secreto.
4. **GitHub App** con permiso de solo lectura. Al instalarla, el usuario elige en la pantalla de GitHub «Only select
   repositories» y marca uno por uno; puede agregar o quitar repositorios, o desinstalarla, cuando quiera. La API pide a
   GitHub un token de instalación que dura 1 hora y solo alcanza los repositorios elegidos.

## Decisión
Elegimos **una GitHub App (opción 4)**, porque es la única en la que **el usuario elige, en GitHub y repositorio por
repositorio, qué ve Sentinels**, con permiso de solo lectura, y porque no hay que guardar ningún token del usuario.

**Configuración de la app** (la registra Luis con la cuenta del equipo): permisos de repositorio *Contents: Read-only* y
*Metadata: Read-only*, nada más; webhooks desactivados; instalable en cualquier cuenta (la profesora la instala en la
suya); «Request user authorization (OAuth) during installation» activado; «Expire user authorization tokens» activado;
*Callback URL* `https://sentinels-web-phi.vercel.app/github/callback` y `http://localhost:3000/github/callback` (la
ruta exacta se confirma con Diego en SP5-A11).

**Recorrido.** (1) `GET /github/instalar` devuelve la dirección de instalación con un `state` firmado (HMAC con
`GITHUB_ESTADO_SECRETO`, liga el `state` al usuario de la sesión y caduca en 10 minutos). (2) El usuario instala la app
y elige repositorios; GitHub regresa a la web con `code`, `installation_id` y `state`. (3) La web llama
`POST /github/conexion` con esos tres valores y el token de Supabase. La API valida el `state`, cambia el `code` por un
token de usuario, comprueba con `GET /user/installations` que ese `installation_id` es accesible para ese usuario de
GitHub (así nadie puede reclamar la instalación de otro con un id inventado), guarda la conexión y **descarta** el token
de usuario. (4) `GET /github/repos` y `POST /proyectos/{id}/github` con `{repo}` piden en ese momento un token de
instalación, lo usan y lo descartan. `DELETE /github/conexion` borra la fila. La carga por `{url}` pública sigue igual.

**Dónde vive cada secreto:**

| Qué | Dónde vive | Dónde nunca |
|---|---|---|
| Llave privada de la app (`.pem`), *client secret* y secreto del `state` | Variables de entorno de Render, solo ahí | Repositorio, Vercel, base, logs |
| Token de usuario (caduca en 8 h) | Solo en memoria, durante `POST /github/conexion` | Base, logs, respuestas |
| Token de instalación (caduca en 1 h) | Solo en memoria, durante una petición | Base, logs, respuestas |
| `installation_id` y `login` de GitHub (no son secretos: sin la llave privada no sirven) | Tabla `github_conexiones` en Supabase: `owner_id` (PK, `auth.uid()`), `installation_id`, `github_login`, `creado_en`; RLS por dueño | Respuestas a otro usuario |

Las respuestas a la web llevan solo `{conectado, cuenta}` o `[{nombre, privado, actualizado}]`. El logger `httpx` queda
en `WARNING`, porque en `INFO` imprime la dirección de descarga del zip y GitHub la redirige con un token temporal en la
dirección.

**Qué teclea Luis.** En **Render**: `GITHUB_APP_ID`, `GITHUB_APP_SLUG`, `GITHUB_APP_CLIENT_ID`,
`GITHUB_APP_CLIENT_SECRET` (secreto), `GITHUB_APP_PRIVATE_KEY` (secreto, el `.pem` completo) y `GITHUB_ESTADO_SECRETO`
(secreto, 32 bytes al azar). En **Supabase**: ningún secreto; aplica la migración de `github_conexiones` con su RLS
después de auditarla. En **Vercel**: nada nuevo. `.env.example` lleva los nombres sin valores. Repositorio privado de
prueba: `sentinels-privado-prueba`, en la cuenta del equipo, con código Python sin nada personal (lo crea Luis al
registrar la app).

## Consecuencias
- Bueno: el usuario decide qué repositorios ve Sentinels y lo cambia o lo revoca desde GitHub sin pasar por nosotros;
  solo lectura; no se guarda ningún token, así que una fuga de la base no da acceso a ningún repositorio; costo $0.
- Malo: más piezas que una OAuth App (firmar un JWT RS256 con la llave privada, nueva dependencia `PyJWT[crypto]`, tabla
  nueva y tres rutas que no estaban en el contrato provisional: `GET /github/instalar`, `POST /github/conexion`,
  `DELETE /github/conexion`; se avisan a Jessica para el OpenAPI v0.4). Si se filtra la llave privada, alguien podría
  leer los repositorios de todas las instalaciones: se revoca en GitHub, se genera otra y Luis la teclea de nuevo.
- Neutro: si el usuario desinstala la app o quita un repositorio, GitHub deja de entregarlo; la API responde 401
  «Conecta GitHub de nuevo» y borra la fila, o 404 para ese repositorio. El repositorio sigue pasando por los límites de
  ADR-0006 (5 MB, 200 archivos, en memoria).

## Comprobación
Pendiente al 22-oct; se cumple cuando estas pruebas, con GitHub simulado, pasen en la rama (SP5-A10.2 a A10.4):
`GET /github/repos` devuelve solo los repositorios de la instalación y 401 en español sin conexión; `POST
/proyectos/{id}/github` con `{repo}` carga un privado autorizado y aplica ADR-0006; la cuenta B no puede cargar en el
proyecto de A ni usar la conexión de A (404 y 0 archivos); un `state` alterado, caducado o de otro usuario, y un
`installation_id` que `GET /user/installations` no devuelve, se rechazan; y una búsqueda del valor de cada token
simulado en las respuestas, en las filas guardadas y en los logs capturados (`caplog`) encuentra **0**. Captura en
Render (`/docs`) de la lista con `sentinels-privado-prueba`, sin tokens (SP5-A10.5).

## Evidencia
Se decidió sin medir, con la documentación oficial de GitHub: diferencias entre GitHub Apps y OAuth Apps
(docs.github.com/en/apps/oauth-apps/building-oauth-apps/differences-between-github-apps-and-oauth-apps), alcances de
OAuth y el alcance `repo` (…/scopes-for-oauth-apps), token de instalación de 1 hora
(…/authenticating-as-a-github-app-installation) y token de usuario de 8 horas
(…/generating-a-user-access-token-for-a-github-app). Lo que existe hoy se leyó en `api/app/ingesta/github.py`
(rechaza privados) y `api/app/supabase.py` (sin `service_role`) el 2026-10-22.

## Errata · 2026-10-24 (S020, auditoría de S020-P1)

Lo de arriba no cambia. Al implementarlo se corrigieron tres puntos:

1. **La tabla `github_conexiones` lleva una columna más, `firma`.** Con RLS por dueño y escritura para
   `authenticated`, un usuario puede escribir su propia fila directo en la Data API de Supabase con el
   `installation_id` de otra persona (no es secreto: viaja en la dirección de regreso de GitHub). La
   comprobación con `GET /user/installations` protege `POST /github/conexion`, no la tabla. La API guarda
   `firma` = HMAC-SHA256 con `GITHUB_ESTADO_SECRETO` de `owner_id`, `installation_id` y `github_login`, y no
   usa ninguna fila cuya firma no coincida: la borra y responde 401 «Conecta GitHub de nuevo.». Sigue sin
   `service_role` y sin ningún token en la tabla. Cambiar `GITHUB_ESTADO_SECRETO` obliga a todos a conectar
   de nuevo.
   Evidencia: migración `supabase/migrations/20261024142528_sp5_a10_github_conexiones.sql`; prueba
   `test_fila_escrita_a_mano_con_la_instalacion_de_a_no_sirve`; en el Postgres del auditor la cuenta B sí
   pudo escribir su fila con la instalación de A, y quitar la comprobación de la firma pone 3 pruebas en rojo.
2. **`github_login` es el login del usuario que autorizó** (`GET /user`), no el de la cuenta donde quedó
   instalada la app; en una organización son distintos.
3. **Un 401 de GitHub al pedir el token de instalación se trata como instalación revocada** y se borra la
   fila. Ese 401 también puede venir de una llave o un `GITHUB_APP_ID` mal tecleados; se revisa con la app
   real (pendiente del Sprint 5).
