# CU-02 · Gestionar proyectos (crear, listar y borrar) (ficha v2 - Sprint 4)

- **Autor:** González Hernández Diego
- **Actividad:** SP4-A13 (seguimiento de SP3-A20)
- **Fecha:** 17 de octubre de 2026
- **Subequipo:** Plataforma
- **Objetivo:** Permitir al desarrollador registrar nuevos proyectos asignándoles nombre y descripción, consultar su lista de proyectos existentes y eliminar proyectos de su propiedad junto con todos sus insumos asociados de forma persistente.

---

### Información general
- **Actor principal:** Desarrollador (ACT-1)
- **Actores de apoyo:** Ninguno (el motor de base de datos aplica RLS de forma interna)
- **Precondiciones:** El desarrollador tiene una sesión activa autenticada con Supabase Auth (CU-01) y cuenta con cookies de sesión válidas en el navegador.
- **Postcondiciones:** 
  - Al crear: El proyecto queda registrado en la base de datos con su identificador, fecha de creación y asignado exclusivamente al usuario activo (RN-05).
  - Al borrar: El proyecto y todos sus archivos vinculados, contextos y reportes son eliminados permanentemente (RN-07).
- **Requerimientos asociados:** RF-02, RF-29, RN-05, RN-07
- **Pantallas asociadas:** 
  - `/proyectos` (Lista de proyectos y modal/formulario de creación)
  - Diálogo modal de confirmación de borrado en `/proyectos`

---

### Flujo principal

1. **El desarrollador** accede a la ruta `/proyectos` en la aplicación web.
2. **El sistema (Pantalla: `/proyectos`)** verifica la sesión en cookies, ejecuta `GET /proyectos` hacia la API y despliega la lista con el nombre, descripción y fecha de creación de los proyectos pertenecientes únicamente a ese usuario (`web/src/app/proyectos/page.tsx:32-49`) (RN-05).
3. **El desarrollador** hace clic en el botón «+ Nuevo proyecto» (`web/src/app/proyectos/page.tsx:75-84`).
4. **El sistema (Pantalla: `/proyectos`)** despliega el diálogo modal de captura solicitando nombre (obligatorio) y descripción (opcional) (`web/src/app/proyectos/page.tsx:165-235`).
5. **El desarrollador** ingresa los datos del proyecto y pulsa el botón «Crear proyecto».
6. **El sistema (Pantalla: `/proyectos`)** envía la petición `POST /proyectos` a la API con los datos en formato JSON mediante `apiFetch` (`web/src/app/proyectos/page.tsx:55-73`).
7. **El sistema (Pantalla: `/proyectos`)** valida los datos, inserta el registro, cierra el modal (`setModalAbierto(false)`), actualiza la lista en pantalla mostrando el nuevo proyecto (`cargarProyectos()`) y deja el formulario limpio (`web/src/app/proyectos/page.tsx:64-67`).

---

### Flujos alternos

- **A1. Cancelación de creación de proyecto:**
  - En el paso 4 o 5, el desarrollador decide no continuar y presiona el botón «Cancelar» o el botón de cierre «✕» del modal.
  - El sistema ejecuta `setModalAbierto(false)` (`web/src/app/proyectos/page.tsx:173, 212-219`), limpiando los campos temporales y cerrando el diálogo sin emitir peticiones `POST` al servidor ni alterar la lista existente.
  - *Trazabilidad de código:* `web/src/app/proyectos/page.tsx` (líneas 173 y 212–219).

- **A2. Eliminación de un proyecto existente (RF-29, RN-07):**
  - En la lista de proyectos desplegada en `/proyectos`, el desarrollador solicita eliminar un proyecto presionando el botón de borrado (`boton-borrar-proyecto.tsx`).
  - El componente abre un diálogo modal de confirmación advirtiendo que la eliminación es irreversible y borrará los archivos asociados en cascada (RN-07).
  - Al pulsar confirmar, el componente emite una petición `DELETE /proyectos/{id}` mediante `apiFetch`.
  - Al recibir una respuesta exitosa (`200 OK` o `204 No Content`), el proyecto se remueve del estado local y se refresca la vista del usuario.
  - *Trazabilidad de código:* `web/src/app/proyectos/page.tsx` y `web/src/components/boton-borrar-proyecto.tsx`.

- **A3. Cancelación de borrado:**
  - En el flujo A2, el desarrollador selecciona «Cancelar» en el cuadro de confirmación de borrado.
  - El sistema cierra el modal de advertencia sin enviar la petición `DELETE` a la API y conserva el proyecto intacto.

---

### Excepciones

- **E1. Nombre de proyecto vacío o solo espacios en blanco:**
  - En el paso 5, el desarrollador intenta guardar dejando el campo de nombre vacío o con espacios.
  - El sistema bloquea el envío, asigna el estado de error (`setErrorModal('El nombre del proyecto es obligatorio')`) y despliega en pantalla la alerta: «El nombre del proyecto es obligatorio» (`web/src/app/proyectos/page.tsx:57-60`).
  - *Trazabilidad de código:* `web/src/app/proyectos/page.tsx` (líneas 57–60).

- **E2. Sesión no válida, expirada o no autenticada (HTTP 401 / Redirección):**
  - El usuario intenta acceder a `/proyectos` o realizar una petición sin una sesión activa o con credenciales expiradas.
  - El middleware de Next.js verifica las cookies de sesión con el cliente de autenticación (`web/src/middleware.ts:1-35`). Al no detectar una sesión válida, bloquea el acceso y redirige automáticamente al usuario a la ruta de inicio de sesión (`/entrar`).
  - En peticiones asíncronas vía `apiFetch`, la respuesta con código `401 Unauthorized` es capturada por el manejador de respuestas (`web/src/lib/api.ts`), interrumpiendo el flujo y notificando el estado de sesión inválida sin colgar la interfaz.
  - *Trazabilidad de código:* `web/src/middleware.ts` (líneas 1–35) y `web/src/lib/api.ts`.

- **E3. Intento de eliminar un proyecto inexistente o ajeno:**
  - En el flujo A2, si el identificador del proyecto no existe o pertenece a otro usuario, la API responde con código `404 Not Found`.
  - El sistema muestra el mensaje de error correspondiente capturado por la interfaz impidiendo la alteración de proyectos no autorizados.
  - *Trazabilidad de código:* `web/src/components/boton-borrar-proyecto.tsx` y `web/src/lib/api.ts`.

- **E4. Falla de conexión con el backend o servicio no disponible (Honestidad de interfaz):**
  - Al intentar consultar la lista de proyectos (`GET /proyectos`) o crear un registro (`POST /proyectos`), el backend no responde o devuelve un código de error de red/servidor (5xx).
  - La función `cargarProyectos` captura el error en su bloque `catch` (`web/src/app/proyectos/page.tsx:44-47`).
  - La interfaz actualiza el estado `errorCarga` con el mensaje devuelto o con el texto por defecto *"No se pudieron cargar los proyectos"*, renderizando una alerta con tokens semánticos de error (`<Alert className="bg-error-suave border-error text-error">`) (`web/src/app/proyectos/page.tsx:88-102`).
  - El sistema no inventa proyectos simulados (*mocks*) y ofrece un botón interactivo *"Reintentar"* que invoca nuevamente a `cargarProyectos()` sin recargar la página completa (`web/src/app/proyectos/page.tsx:93-100`).
  - *Trazabilidad de código:* `web/src/app/proyectos/page.tsx` (líneas 44–47 y 88–102).

---

### Cambios respecto a la versión anterior (Sprint 3)

- **Alineación con el código real y trazabilidad (SP4-A13.1):** Se incorporaron citas explícitas de archivos y rangos de líneas de código fuente en cada flujo alterno y excepción (`web/src/app/proyectos/page.tsx`, `web/src/middleware.ts`, `web/src/lib/api.ts`).
- **Comportamiento honesto ante errores (E4):** Se corrigió la descripción de falla de red para reflejar la eliminación de datos simulados (*mocks*), detallando el manejo con `<Alert>` semántico y el botón de reintento.
- **Redirección de sesión en middleware (E2):** Se documentó la redirección automática a `/entrar` gestionada mediante cookies en `middleware.ts` en lugar de la lectura deprecated de tokens en `localStorage`.
- **Limpieza de cancelación en modal (A1):** Se separó la cancelación del modal de creación del flujo de borrado de proyectos (A2).