# SP5-A11 · GitHub con tu cuenta: pantalla

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `feat/plataforma/github-pantalla` · **Padre:** `c36959a` (develop, 23-oct)
- **Depende de:** SP5-A10 (Juan José, API y ADR-0010), mockup de SP5-A32 (Hannia) y el registro de la GitHub App con sus
  secretos en Render (Luis Fernando)

| Sub | Estado al 24-oct | Por qué |
|---|---|---|
| A11.1 | Pantalla hecha; **no demostrable** en Vercel | Falta la API de A10 (sección 4) |
| A11.2 | Hecha en código, con 10 pruebas nuevas; capturas pendientes | Sin A10 solo se puede capturar «API apagada» y «servidor sin GitHub» |
| A11.3 | **No se pudo** | El recorrido completo con `sentinels-privado-prueba` necesita A10.2, A10.3 y la app registrada |

## 1. Qué hay en esta rama

### 1.1 Pestaña GitHub de la carga (A11.1)

- **Archivo nuevo:** `web/src/components/sentinels/panel-github.tsx`. Se monta en la pestaña GitHub de
  `web/src/app/proyectos/[id]/page.tsx:337`, arriba del formulario de URL pública.
- **Recorrido:**
  1. Al abrir la pestaña se consulta `GET /github/repos` (`leerRepos`, `web/src/lib/github.ts:52`).
  2. Sin conexión aparece «GitHub no está conectado» con el botón **«Conectar GitHub»** (`panel-github.tsx:128`).
  3. «Conectar GitHub» (`irAGithub`, `panel-github.tsx:58`) pide a la API la dirección de instalación
     (`pedirInstalacion`, `github.ts:61`). Guarda en `sessionStorage` a qué proyecto volver y abre GitHub.
  4. En GitHub el usuario elige «Only select repositories» y marca los que Sentinels puede leer. Así lo pidió la
     profesora: solo el usuario da acceso a los repositorios.
  5. GitHub regresa a **`/github/callback`** (`web/src/app/github/callback/page.tsx`). La página lee `code`,
     `installation_id` y `state` (`leerParametrosRegreso`, `github.ts:79`) y los manda tal cual a
     `POST /github/conexion` (`conectarGithub`, `github.ts:87`). Después vuelve al proyecto con `router.replace`
     (`callback/page.tsx:51`), para que el `code` no quede en el historial. El envío ocurre una sola vez
     (`callback/page.tsx:40-41`), porque el `code` de GitHub solo sirve una vez.
  6. Ya conectado, la lista muestra cada repositorio autorizado con su nombre, «Privado» o «Público» y su fecha de
     actualización (`panel-github.tsx:162`), y un botón **«Cargar»** que manda `POST /proyectos/{id}/github` con
     `{repo}` (`cargar`, `panel-github.tsx:86`). Los archivos aceptados aparecen en la tabla del proyecto.
  7. «Elegir repositorios en GitHub» vuelve a la instalación para agregar o quitar repositorios, y «Desconectar
     GitHub» llama `DELETE /github/conexion`.
- **La URL pública sigue funcionando.** El formulario «URL del repositorio público de GitHub» no cambió y sigue
  mandando `{url}`.
- **Seguridad:**
  - La web nunca recibe ni guarda un token de GitHub; solo manda los tres parámetros de regreso, como fija el
    ADR-0010.
  - `rutaRetorno` (`github.ts:96`) solo acepta `/proyectos/<id>`, así que una dirección externa guardada no puede
    redirigir fuera de Sentinels.
  - `/github/callback` exige sesión: se agregó al `matcher` de `web/src/middleware.ts:41`.

### 1.2 Mensajes en español en lugar de la lista vieja (A11.2)

`estadoDesdeError` (`github.ts:37`) decide qué se ve, y en todos los casos de error la lista se reemplaza:

| Situación | Respuesta de la API | Lo que se ve |
|---|---|---|
| Nunca conectó GitHub | 401 | El `detail` de la API («Conecta tu cuenta de GitHub para continuar.») y «Conectar GitHub» |
| Retiró el permiso o desinstaló la app en GitHub | 401 («Conecta GitHub de nuevo», ADR-0010 § Neutro) | El mismo bloque con ese mensaje; si pasa mientras la lista está abierta, «Cargar» cambia a ese estado (`panel-github.tsx:96`) |
| Quitó un repositorio de la instalación | 404 al cargarlo | «‹repo› ya no está autorizado o no existe. Se actualizó la lista.» y se vuelve a pedir la lista (`panel-github.tsx:99`) |
| API apagada | Sin respuesta | «No se pudo consultar GitHub: No se pudo conectar con la API…» con «Reintentar» (`panel-github.tsx:151`) |
| GitHub no responde | 503 | El mensaje de la API con «Reintentar» |
| Servidor sin la ruta (A10 no integrada) | 404 en `/github/repos` | «La conexión con GitHub todavía no está disponible en el servidor. Mientras tanto usa la URL pública.» (`panel-github.tsx:145`) |

Las pruebas están en `web/src/lib/github.test.ts`: 10 casos con esperados escritos a mano. Cubren 401, 404, API apagada,
503, parámetros de regreso completos, cancelados e inválidos, y la ruta de retorno con direcciones externas.

## 2. Comprobaciones

| Comando | Resultado |
|---|---|
| `npm run lint` | 0 errores, 0 warnings |
| `npm run build` | Compila. Nueva ruta `/github/callback` de 6.1 kB; `/proyectos/[id]` pasa a 11.5 kB. |
| `vitest run` (Node 20 por `npx -p node@20`) | 5 archivos, **43 pruebas en verde**: 33 de develop más 10 nuevas |
| `grep` de colores crudos (§8.5) | 0 líneas |
| `grep` de `dark:` (§8.5) | 0 líneas |
| Prueba en el navegador | **No se hizo**: sin la API de A10 no hay recorrido que probar, y la sesión requiere cuenta |

## 3. Contrato con la API de A10

El contrato v0.4 (`toribio-api-v0-4.yaml`) trae `GET /github/repos` y `{repo}` en `POST /proyectos/{id}/github`, pero
todavía no trae las tres rutas que agregó el ADR-0010. **Luis Fernando confirmó el 24-oct** que la API se hace con
estos mismos contratos (puntos 1 a 3) y que él la escribe ese día. La pantalla las usa así:

1. **`GET /github/instalar` → `{url}`**, con `url` empezando en `https://github.com/`. Si el campo se llama distinto,
   solo cambia `pedirInstalacion` (`github.ts:61`).
2. **`POST /github/conexion`** con el cuerpo `{code, installation_id, state}` y una respuesta 2xx. Errores con `detail`
   en español: `state` caducado o alterado, instalación ajena.
3. **`DELETE /github/conexion`** con respuesta 2xx.
4. **Callback URL de la app:** `https://sentinels-web-phi.vercel.app/github/callback` y
   `http://localhost:3000/github/callback`. Son las del ADR-0010; con esta rama la ruta queda confirmada.
5. **Configuración de la app** (la hace Luis Fernando): la *Setup URL* también debe apuntar a `/github/callback` con
   «Redirect on update» activado, para que «Elegir repositorios en GitHub» regrese a Sentinels.

## 4. Lo que depende de A10 y no se pudo hacer antes del corte

Al 24-oct, la rama `feat/plataforma/github-cuenta` solo tiene el ADR-0010 (commit `434012b`, 22-oct). No existen todavía
`GET /github/repos`, `GET /github/instalar`, `POST /github/conexion`, `DELETE /github/conexion` ni la carga con `{repo}`.
Tampoco consta el registro de la GitHub App ni sus secretos en Render. Por eso:

- **A11.1** no se puede mostrar en Vercel con una lista real. El código está listo, y la captura de «Conectar GitHub»
  solo se puede tomar cuando la API responda 401 en vez de 404.
- **A11.2** se puede capturar hoy solo en dos de sus casos: «API apagada» y «servidor sin GitHub». «Sin conexión» y
  «permiso retirado» necesitan la API.
- **A11.3** no se pudo: el recorrido con `sentinels-privado-prueba` necesita A10.2, A10.3 y la app registrada.

En cuanto A10 esté desplegada se toman las capturas sin rehacer la pantalla:

1. Conectar.
2. Elegir `sentinels-privado-prueba` en GitHub.
3. Ver la lista con «Privado».
4. Cargarlo y ver sus archivos en la tabla.
5. Quitar el permiso en GitHub y ver el mensaje.
6. Apagar la API y ver el mensaje.

Las capturas no deben mostrar correos, tokens ni la dirección con `code`.

## 5. Integración

- A27 (#213) y A17 (#214) ya están en `develop`. El 24-oct se trajo `develop` a esta rama en la computadora del autor
  (`git merge origin/develop`) y se resolvieron dos conflictos conservando las dos partes:
  - En `web/src/middleware.ts`, el `matcher` queda `["/proyectos/:path*", "/ajustes/:path*", "/github/:path*"]`.
  - En `web/src/app/proyectos/[id]/page.tsx` solo chocaban los `import`. Se conservan los de la comprobación de acceso
    (A17) y el de `PanelGithub` (A11), así que la pestaña GitHub solo aparece cuando el proyecto es de la cuenta.

## 6. No incluye

La API (A10, Juan José).
