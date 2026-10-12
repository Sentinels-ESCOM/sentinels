# CU-02 · Gestionar proyectos (crear, borrar) (ficha v2)

| Campo | Detalle |
|---|---|
| **Autor** | Diego González Hernández |
| **Actividad** | SP3-A20 |
| **Fecha** | 10 de octubre de 2026 |
| **Objetivo** | Permitir al desarrollador registrar nuevos proyectos con nombre y descripción, consultar sus proyectos existentes y eliminar proyectos de su propiedad con borrado en cascada. |
| **Actor principal** | Desarrollador (ACT-1) |
| **Actores de apoyo** | Ninguno (autenticación y RLS aplicados por base de datos) |
| **Precondiciones** | El desarrollador ha iniciado sesión y cuenta con un token de sesión de Supabase Auth. |
| **Postcondiciones** | Al crear: el proyecto queda persistido en base de datos asociado al usuario (RN-05). Al borrar: el proyecto y sus archivos asociados se eliminan permanentemente (RN-07). |
| **Requerimientos** | RF-02, RF-29, RN-05, RN-07 |
| **Pantallas** | `/proyectos` (lista y modal de creación), modal de confirmación de borrado |

### Flujo principal

1. El desarrollador navega a la pantalla `/proyectos`.
2. El sistema (Pantalla: `/proyectos`) consulta la API con el token de sesión y despliega la lista de proyectos pertenecientes al usuario.
3. El desarrollador hace clic en «+ Nuevo proyecto».
4. El sistema (Pantalla: `/proyectos`) muestra el modal de captura solicitando nombre (obligatorio) y descripción (opcional).
5. El desarrollador ingresa los datos y hace clic en «Crear proyecto».
6. El sistema (Pantalla: `/proyectos`) envía la petición `POST /proyectos` a la API.
7. El sistema (Pantalla: `/proyectos`) valida, guarda el registro, cierra el modal y recarga la lista mostrando el nuevo proyecto.

### Flujos alternos

- **A1. Cancelación de creación:** En el paso 5, el desarrollador hace clic en «Cancelar». El sistema cierra el modal sin enviar peticiones.
- **A2. Eliminación de proyecto (RF-29, RN-07):** En el paso 2, el desarrollador pulsa «Borrar» en la tarjeta del proyecto. El sistema abre un diálogo de confirmación. El usuario confirma, el sistema envía `DELETE /proyectos/{id}`, la API ejecuta el borrado en cascada y la interfaz remueve el elemento.

### Excepciones

- **E1. Validación de nombre obligatorio:** En el paso 5, si el campo de nombre está vacío, el sistema bloquea el envío y muestra el mensaje: «El nombre del proyecto es obligatorio».
- **E2. Sesión no válida o expirada:** En el paso 2 o 6, si la API responde con 401, el sistema redirige a `/entrar` con el mensaje: «Tu sesión ha expirado; por favor inicia sesión nuevamente».
- **E3. Proyecto no encontrado o sin permisos:** En el flujo A2, si la API responde con 404, el sistema muestra: «No encontramos ese proyecto».
- **E4. Error de red o servicio no disponible:** Si la API no responde, el sistema despliega: «El servicio no respondió; por favor intenta más tarde».