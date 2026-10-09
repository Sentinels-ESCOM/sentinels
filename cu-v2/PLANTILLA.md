# Plantilla de Fichas de Casos de Uso v2

## Campos de la Ficha
| Campo | Descripción |
|---|---|
| **Actor(es)** | Quiénes interactúan con el sistema en este caso. |
| **Precondiciones** | Qué debe cumplirse en el sistema antes de iniciar. |
| **Disparador** | El evento o acción específica que inicia el caso de uso. |
| **Flujo principal numerado** | Pasos secuenciales del escenario de éxito (1, 2, 3...). |
| **Flujos alternos** | Caminos secundarios, opciones adicionales o tareas derivadas válidas. |
| **Excepciones** | Errores o bloqueos, incluyendo obligatoriamente el **mensaje exacto que ve el usuario**. |
| **Postcondición** | Estado en el que queda el sistema tras finalizar el flujo. |
| **RF/RN que cubre** | Identificadores de Requerimientos Funcionales y Reglas de Negocio asociados. |
| **Pantalla o mockup** | Referencia a la pantalla diseñada o al wireframe. |
| **Qué implementa el Sprint 3 y qué queda para después** | Alcance técnico programado para el sprint actual frente a lo que queda pendiente. |
| **Cambios respecto a la v1** | Qué mejoró, se corrigió o se detalló frente a la versión del Sprint 2. |

---

## Ejemplo Llenado (A18.2): CU-01 (Registrarse, iniciar sesión y recuperar contraseña)

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador, Administrador. |
| **Precondiciones** | El usuario cuenta con una dirección de correo electrónico válida. |
| **Disparador** | El usuario no autenticado ingresa a la ruta principal de la plataforma web. |
| **Flujo principal numerado** | 1. El usuario accede a la pantalla de inicio.<br>2. Selecciona la opción de registro o inicio de sesión.<br>3. Ingresa sus credenciales (correo y contraseña).<br>4. El sistema valida las credenciales en la base de datos.<br>5. El sistema permite el acceso a la plataforma. |
| **Flujos alternos** | **[A] Recuperar contraseña:** El usuario selecciona "Olvidé mi contraseña", ingresa su correo, y el sistema envía un correo con el enlace de recuperación. |
| **Excepciones** | **[E1] Credenciales inválidas:** El sistema no encuentra el correo o la contraseña no coincide. Se detiene el acceso y muestra el mensaje: *"Correo o contraseña incorrectos, intenta de nuevo"*. |
| **Postcondición** | El usuario ha iniciado sesión, obtiene acceso autorizado y visualiza su lista de proyectos. |
| **RF/RN que cubre** | RF-01, RF-30. |
| **Pantalla o mockup** | Pantalla de inicio de sesión (Mockup pendiente). |
| **Qué implementa el Sprint 3 y qué queda para después** | **Sprint 3:** Se implementa completo (registro, inicio de sesión y recuperación) utilizando Supabase Auth. **Para después:** Nada, se cubre al 100%. |
| **Cambios respecto a la v1** | Se extrajo el camino de credenciales inválidas hacia las excepciones (agregando el mensaje exacto para el usuario). Se añadió el disparador y el estado de desarrollo del Sprint 3. |