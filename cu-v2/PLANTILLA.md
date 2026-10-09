# Plantilla de Fichas de Casos de Uso v2

**Autor del caso de uso:** [Nombre de quien redacta la ficha]
**Objetivo del caso de uso:** [Qué se busca lograr específicamente con este caso de uso]

## Campos de la Ficha
| Campo | Descripción |
|---|---|
| **Actor(es)** | Quiénes interactúan con el sistema en este caso. |
| **Precondiciones** | Qué debe cumplirse en el sistema antes de iniciar. |
| **Flujos alternos** | Caminos secundarios, opciones adicionales o tareas derivadas válidas. |
| **Excepciones** | Errores o bloqueos, incluyendo obligatoriamente el **mensaje exacto que ve el usuario**. |
| **Postcondición** | Estado en el que queda el sistema tras finalizar el flujo. |
| **RF/RN que cubre** | Identificadores de Requerimientos Funcionales y Reglas de Negocio asociados. |
| **Pantalla o mockup** | Referencia a las pantallas o mockups involucrados. |

### Flujo Principal
*(Pasos secuenciales del escenario de éxito, indicando qué pantallas se ejecutan)*
1. [Paso 1...]
2. [Paso 2...]

---

## Ejemplo Llenado: CU-01 (Registrarse, iniciar sesión y recuperar contraseña)

**Autor del caso de uso:** María Fernanda Olivares Morales
**Objetivo del caso de uso:** Permitir a los usuarios crear una cuenta, acceder de forma segura a la plataforma Sentinels y recuperar sus credenciales en caso de olvido.

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador, Administrador. |
| **Precondiciones** | El usuario cuenta con una dirección de correo electrónico válida. |
| **Flujos alternos** | **[A] Recuperar contraseña:** El usuario selecciona "Olvidé mi contraseña", ingresa su correo, y el sistema envía un correo con el enlace de recuperación. |
| **Excepciones** | **[E1] Credenciales inválidas:** El sistema no encuentra el correo o la contraseña no coincide. Se detiene el acceso y muestra el mensaje: *"Correo o contraseña incorrectos, intenta de nuevo"*. |
| **Postcondición** | El usuario ha iniciado sesión, obtiene acceso autorizado y visualiza su lista de proyectos. |
| **RF/RN que cubre** | RF-01, RF-30. |
| **Pantalla o mockup** | Pantalla de inicio de sesión y Pantalla 1: Lista de proyectos. |

### Flujo Principal
1. El usuario accede a la **Pantalla de inicio de sesión**.
2. Selecciona la opción de registro o inicio de sesión en la interfaz.
3. Ingresa sus credenciales (correo y contraseña).
4. El sistema valida las credenciales de forma interna.
5. El sistema permite el acceso y redirige a la **Pantalla 1: Lista de proyectos**.