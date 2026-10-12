# CU-01 — Registrarse, iniciar sesión y recuperar contraseña (v2)

**Autor del caso de uso:** Jorge Samuel Mendoza Domínguez

**Objetivo del caso de uso:** Permitir que el usuario cree una cuenta en Sentinels, acceda con correo y contraseña y recupere su contraseña si la olvida.

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador, Administrador. |
| **Precondiciones** | Para registrarse, el usuario tiene acceso a un correo electrónico. Para iniciar sesión, ya cuenta con una cuenta registrada y confirmada. |
| **Flujos alternos** | **[A1] Registro con sesión inmediata:** si el registro devuelve una sesión, el sistema la establece y redirige directamente a `/proyectos`, sin pedir confirmación por correo.<br><br>**[A2] Iniciar sesión:** en la **Pantalla de inicio de sesión (`/entrar`)**, el usuario captura su correo y contraseña. Si son correctos, el sistema establece la sesión y lo lleva a `/proyectos`.<br><br>**[A3] Recuperar contraseña:** 1. En `/entrar`, el usuario selecciona "¿Olvidaste tu contraseña?". 2. En la **Pantalla de recuperar contraseña (`/recuperar`)** captura su correo y el sistema muestra: "Si el correo está registrado, recibirás un enlace para restablecer tu contraseña." 3. El usuario abre el correo y sigue el enlace, que es de un solo uso. 4. En la **Pantalla de nueva contraseña** captura la nueva contraseña y el sistema muestra: "Tu contraseña se actualizó. Ya puedes iniciar sesión." |
| **Excepciones** | **[E1] Credenciales incorrectas:** el sistema rechaza el acceso y muestra: "Correo o contraseña incorrectos, intenta de nuevo."<br><br>**[E2] Contraseña que no cumple los requisitos:** al registrarse o al fijar una nueva contraseña, el sistema muestra: "La contraseña no cumple los requisitos mínimos de seguridad."<br><br>**[E3] Enlace de confirmación inválido o vencido:** el sistema redirige a `/entrar` y muestra: "El enlace de confirmación no es válido o ya venció. Solicita uno nuevo."<br><br>**[E4] Enlace de recuperación vencido o ya utilizado:** el sistema muestra: "El enlace para restablecer la contraseña no es válido, ya venció o ya fue utilizado. Solicita uno nuevo."<br><br>**[E5] Error inesperado:** el sistema muestra: "No se pudo completar la solicitud." |
| **Postcondición** | El usuario tiene una sesión autenticada y llega a `/proyectos`. La lista que visualiza depende de SP3-A16. En la recuperación, la contraseña queda actualizada y el enlace usado deja de ser válido. |
| **RF/RN que cubre** | RF-01: registro e inicio de sesión con correo y contraseña. RF-30: recuperación de contraseña por correo. |
| **Pantalla o mockup** | Pantalla de registro (`/registro`), pantalla de inicio de sesión (`/entrar`), pantalla de recuperar contraseña (`/recuperar`), pantalla de nueva contraseña, ruta de confirmación (`/auth/callback`) y Pantalla 1: Lista de proyectos (mockup de Hannia). No hay mockup de autenticación; se usan las pantallas implementadas. |

### Flujo Principal

1. El usuario solicita `/proyectos` sin sesión activa. El sistema lo redirige a la **Pantalla de inicio de sesión (`/entrar`)**.
2. En la **Pantalla de inicio de sesión (`/entrar`)**, selecciona el enlace "Regístrate".
3. En la **Pantalla de registro (`/registro`)**, captura correo y contraseña y selecciona "Crear cuenta".
4. La **Pantalla de registro (`/registro`)** muestra: "Registro recibido. Revisa tu correo para confirmar la cuenta; después podrás iniciar sesión." El usuario abre el correo y sigue el enlace de confirmación.
5. En la **Ruta de confirmación (`/auth/callback`)**, el sistema intercambia el código por una sesión y redirige a `/proyectos`.
6. En la **Pantalla 1: Lista de proyectos (`/proyectos`)**, el usuario autenticado consulta su lista de proyectos.
