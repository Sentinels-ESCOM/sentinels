# SP3-A06 — Cuentas en la web: registro, inicio de sesión, recuperación y borrar proyecto

**Responsable:** Jorge Samuel Mendoza Domínguez (Plataforma)
**Rama:** `feat/plataforma/cuentas-web`
**Solicitud de integración (PR):** https://github.com/luisfernandomtzg/sentinels/pull/66

---

## Resumen

La web permite crear una cuenta, iniciar sesión y recuperar la contraseña con Supabase Auth, protege la ruta `/proyectos` para usuarios sin sesión y ofrece un cliente común (`web/src/lib/api.ts`) que envía el token de sesión a la API. Para borrar proyectos se entrega un componente reutilizable con confirmación previa.

| Subactividad | Entregable | Estado |
|---|---|---|
| SP3-A06.1 | Registro y entrada con Supabase Auth, redirecciones y protección de `/proyectos` | Hecha |
| SP3-A06.2 | `web/src/lib/api.ts` con token de sesión y URL por variable de entorno | Hecha |
| SP3-A06.3 | Recuperación de contraseña (enlace de un solo uso) | Hecha |
| SP3-A06.4 | Borrar proyecto con confirmación (`DELETE /proyectos/{id}`) | Componente entregado; **integración y validación de extremo a extremo pendientes** de SP3-A16 (pantalla `/proyectos`, Diego) y del endpoint `DELETE /proyectos/{id}` (Jess) |
| SP3-A06.5 | Validación (`npm run lint`, `npm run build`) y capturas | Validación y capturas de A06.1 a A06.3 entregadas; la captura de proyectos y borrado queda pendiente por la dependencia de A06.4 |

---

## SP3-A06.1 — Registro, entrada y protección de `/proyectos`

- Rutas `/registro` y `/entrar` con correo y contraseña mediante Supabase Auth.
- Callback `/auth/callback` para establecer la sesión al confirmar el registro. El parámetro de redirección `next` solo acepta rutas internas.
- Middleware que valida la sesión con `supabase.auth.getUser()` y redirige a `/entrar` cuando no existe sesión en `/proyectos` y sus subrutas.
- La vista de `/proyectos` corresponde a SP3-A16; mientras no se integre, un usuario con sesión llega a una ruta sin página (404).

**Mensajes que ve la persona usuaria:**

| Situación | Mensaje |
|---|---|
| Registro recibido | "Registro recibido. Revisa tu correo para confirmar la cuenta; después podrás iniciar sesión." |
| Credenciales incorrectas | "Correo o contraseña incorrectos, intenta de nuevo." |
| Contraseña que no cumple los requisitos | "La contraseña no cumple los requisitos mínimos de seguridad." |
| Enlace de confirmación inválido o vencido | "El enlace de confirmación no es válido o ya venció. Solicita uno nuevo." |
| Error inesperado | "No se pudo completar la solicitud." |

Los errores se traducen por el código que devuelve Supabase (`invalid_credentials`, `weak_password`), no por su texto en inglés.

---

## SP3-A06.2 — Cliente de API con token de sesión

- Archivo: `web/src/lib/api.ts`. La función `apiFetch` toma el token de la sesión activa y lo envía en el encabezado `Authorization: Bearer`.
- La URL base de la API se obtiene de la variable de entorno `NEXT_PUBLIC_API_URL`; no se escribe en el código.
- Variables públicas documentadas en `.env.example` y `docs/entornos.md`:
  - `NEXT_PUBLIC_SUPABASE_URL`
  - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
  - `NEXT_PUBLIC_API_URL`
- La web usa solo la clave pública (anon) de Supabase; la clave `service_role` no se utiliza en la web ni se incluye en el repositorio.

---

## SP3-A06.3 — Recuperación de contraseña

- Enlace "¿Olvidaste tu contraseña?" en `/entrar`, que lleva a `/recuperar`.
- `/recuperar`: la persona captura su correo y el sistema envía el enlace de recuperación. El mensaje es el mismo exista o no el correo, para no revelar qué cuentas están registradas.
- El enlace del correo pasa por `/auth/callback`, que distingue la recuperación de la confirmación de registro y lleva a `/nueva-contrasena`.
- `/nueva-contrasena`: la persona fija la nueva contraseña. Si entra sin un enlace de recuperación válido, ve el mensaje de enlace no válido.
- El enlace es de un solo uso: al abrirlo por segunda vez se muestra el mensaje de enlace no válido, vencido o ya utilizado (ver captura de enlace de un solo uso).

**Mensajes que ve la persona usuaria:**

| Situación | Mensaje |
|---|---|
| Solicitud de recuperación enviada | "Si el correo está registrado, recibirás un enlace para restablecer tu contraseña." |
| Contraseña actualizada | "Tu contraseña se actualizó. Ya puedes iniciar sesión." |
| Contraseña que no cumple los requisitos | "La contraseña no cumple los requisitos mínimos de seguridad." |
| Enlace vencido, ya utilizado o sin sesión de recuperación | "El enlace para restablecer la contraseña no es válido, ya venció o ya fue utilizado. Solicita uno nuevo." |

---

## SP3-A06.4 — Borrar proyecto

- Componente reutilizable `web/src/components/boton-borrar-proyecto.tsx`.
- Pide confirmación antes de borrar, con las opciones Cancelar y Borrar.
- Llama a `DELETE /proyectos/{id}` mediante `apiFetch`, revisa que la respuesta sea satisfactoria y avisa a la lista (`onDeleted`) para que retire el proyecto.
- Si la llamada falla, muestra: "No se pudo borrar el proyecto."

**Estado y dependencias de SP3-A06.4:**

- **Entregado:** el componente `boton-borrar-proyecto.tsx`, listo para usarse en cada elemento de la lista de proyectos. Se espera que la lista le pase un `onDeleted` que retire el proyecto de su estado.
- **Pendiente de integración:** el recorrido completo (botón de borrar, confirmación, llamada a la API y retiro del proyecto de la lista) depende de dos piezas que a la fecha de esta entrega no están en `develop`:
  - la pantalla `/proyectos` con la lista de proyectos (SP3-A16, Diego);
  - el endpoint `DELETE /proyectos/{id}` (Jess).
- **Evidencia pendiente:** la captura de proyectos y borrado (`capturas/a06-proyectos-borrar.png`) se toma cuando ambas piezas estén integradas. Hasta entonces, la integración y la validación de extremo a extremo de SP3-A06.4 quedan abiertas.

---

## SP3-A06.5 — Validación y evidencias

**Comandos ejecutados en `web/`:**

- `npm run lint`: sin errores.
- `npm run build`: sin errores.
- Verificación de colores (convenciones §8): `grep -rnE "(zinc|slate|cyan|indigo|violet|emerald|amber)-[0-9]{2,3}|dark:" web/src` no devuelve líneas.

Las pantallas de cuenta usan los tokens de color de ADR-0007, en modo claro.

**Capturas** (sin correos reales, contraseñas ni llaves a la vista):

| # | Pantalla | Archivo |
|---|---|---|
| 1 | Registro (`/registro`) | `capturas/a06-registro.png` |
| 2 | Entrar (`/entrar`) | `capturas/a06-entrar.png` |
| 3 | Recuperar (`/recuperar`) | `capturas/a06-recuperar.png` |
| 4 | Proyectos y borrado (`/proyectos`) | `capturas/a06-proyectos-borrar.png` (pendiente: depende de SP3-A16 y del endpoint `DELETE /proyectos/{id}`) |
| + | Correo de recuperación, sin la dirección del destinatario | `capturas/a06-correo-recuperacion.png` |
| + | Enlace de un solo uso (segundo intento con el mismo enlace) | `capturas/a06-enlace-solo-uso.png` |

![Registro](capturas/a06-registro.png)

![Entrar](capturas/a06-entrar.png)

![Recuperar](capturas/a06-recuperar.png)

![Correo de recuperación](capturas/a06-correo-recuperacion.png)

![Enlace de un solo uso](capturas/a06-enlace-solo-uso.png)

---

## Dependencias y notas

- SP3-A16 (Diego): vista de `/proyectos`.
- Endpoint `DELETE /proyectos/{id}` (Jess): contrato provisional hasta fijar OpenAPI v0.2.
- `npm install` reporta 7 vulnerabilidades en dependencias (1 moderada, 6 altas); el arreglo sugerido requiere Next 16 y queda fuera del alcance de SP3-A06.
- La rama `feat/plataforma/pantallas-carga` define su propio `@theme` con valores distintos a convenciones §8; debe alinearse con los tokens de este PR.
