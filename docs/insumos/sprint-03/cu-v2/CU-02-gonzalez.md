# CU-02 · Gestionar proyectos (crear, borrar) (ficha v2)

- **Autor:** González Hernández Diego
- **Actividad:** SP3-A20
- **Fecha:** 10 de octubre de 2026
- **Subequipo:** Plataforma
- **Objetivo:** Permitir al desarrollador registrar nuevos proyectos asignándoles nombre y descripción, consultar su lista de proyectos existentes y eliminar proyectos de su propiedad junto con todos sus insumos asociados.

---

### Información general
- **Actor principal:** Desarrollador (ACT-1)
- **Actores de apoyo:** Ninguno (el motor de base de datos aplica RLS de forma interna)
- **Precondiciones:** El desarrollador tiene una sesión activa autenticada con Supabase Auth (CU-01) y cuenta con un token de sesión válido en el navegador.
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
2. **El sistema (Pantalla: `/proyectos`)** verifica el token de sesión, ejecuta `GET /proyectos` hacia la API y despliega la lista con el nombre, descripción y fecha de creación de los proyectos pertenecientes únicamente a ese usuario (RN-05).
3. **El desarrollador** hace clic en el botón «+ Nuevo proyecto».
4. **El sistema (Pantalla: `/proyectos`)** despliega el formulario modal de captura solicitando nombre (obligatorio) y descripción (opcional).
5. **El desarrollador** ingresa los datos del proyecto y pulsa el botón «Crear proyecto».
6. **El sistema (Pantalla: `/proyectos`)** envía la petición `POST /proyectos` a la API con los datos en formato JSON y el encabezado `Authorization: Bearer <token>`.
7. **El sistema (Pantalla: `/proyectos`)** valida los datos, inserta el registro, cierra el modal, actualiza la lista en pantalla mostrando el nuevo proyecto y notifica la confirmación con el mensaje: «Proyecto creado exitosamente».

---

### Flujos alternos

- **A1. Cancelación de creación de proyecto:**
  - En el paso 5, el desarrollador decide no continuar y presiona el botón «Cancelar» o la tecla Esc.
  - El sistema cierra el modal sin enviar peticiones a la API y conserva la vista actual de `/proyectos`.

- **A2. Eliminación de un proyecto existente (RF-29, RN-07):**
  - En el paso 2, el desarrollador pulsa el botón «Borrar» en la tarjeta del proyecto que desea descartar.
  - El sistema muestra un cuadro de diálogo modal de confirmación con el texto: «¿Estás seguro de que deseas eliminar este proyecto? Esta acción no se puede deshacer y borrará permanentemente sus archivos y análisis».
  - El desarrollador confirma la acción haciendo clic en «Eliminar definitivamente».
  - El sistema envía `DELETE /proyectos/{id}` a la API con el token de sesión.
  - La API elimina el proyecto en cascada junto con sus archivos y contextos (RN-07).
  - La interfaz web remueve la tarjeta del proyecto de la lista y muestra el mensaje: «Proyecto eliminado correctamente».

- **A3. Cancelación de borrado:**
  - En el flujo A2, el desarrollador selecciona «Cancelar» en el cuadro de diálogo.
  - El sistema cierra la advertencia sin enviar la petición de borrado y conserva el proyecto intacto.

---

### Excepciones

- **E1. Nombre de proyecto vacío o solo espacios en blanco:**
  - En el paso 5, el desarrollador intenta guardar dejando el campo de nombre vacío.
  - El sistema bloquea el envío y muestra bajo el campo el mensaje exacto: «El nombre del proyecto es obligatorio».

- **E2. Sesión expirada o token inválido durante la operación:**
  - En el paso 6 o en el flujo A2, la API responde con código `401 Unauthorized`.
  - El sistema redirige al usuario a la pantalla `/entrar` y muestra el mensaje exacto: «Tu sesión ha expirado; por favor inicia sesión nuevamente».

- **E3. Intento de eliminar un proyecto inexistente o ajeno:**
  - En el flujo A2, si el identificador del proyecto no existe o pertenece a otro usuario, la API responde con código `404 Not Found`.
  - El sistema muestra el mensaje exacto: «No encontramos ese proyecto».

- **E4. Falla de conexión con el servicio de API:**
  - En el paso 6 o en el flujo A2, el backend no responde o se produce un timeout.
  - El sistema mantiene los datos en el formulario y muestra la notificación: «El servicio no respondió; por favor intenta más tarde».

---

### Cambios respecto a la v1

- **Incorporación del borrado:** Se integró formalmente el flujo alterno de eliminación de proyectos (RF-29) y el borrado en cascada (RN-07), que en la v1 no estaba detallado a nivel de interacción de usuario ni de mensajes de confirmación.
- **Especificación de pantallas por paso:** Se asoció cada interacción explícitamente a la vista `/proyectos` y a los modales de la interfaz gráfica web en lugar de describir acciones genéricas del sistema.
- **Mensajes exactos de excepción:** Se definieron las cadenas literales exactas que el frontend muestra al usuario ante errores de validación local y códigos `401` y `404` devueltos por la API.