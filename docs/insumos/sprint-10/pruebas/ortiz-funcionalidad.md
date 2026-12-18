# SP10-A36 · Pruebas de funcionalidad · Hannia Maybelline Ortiz Santillán

Casos de uso: CU-01 (Registrarse, iniciar sesión y recuperar contraseña (RF-01, RF-30)) · **8 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/ortiz/` con el id de la trayectoria en el nombre (`T01.1.png`).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T01.1 | P · Sin sesión, ir a /proyectos y registrarse | 27-11-26 08:34pm |Laptop con Windows 11 / Microsoft Edge | Cambió la ficha | Se ingresó a /proyectos sin iniciar sesión y el sistema redirigió a /entrar. Se realizó el registro y se confirmó el correo. Al finalizar, el sistema redirigió a /inicio en lugar de /proyectos, como indica el resultado esperado. Se adjunta la evidencia T01.1-inicio.png | Plataforma |
| T01.2 | A2 · Iniciar sesión | 27-11-26 08:38pm | Laptop con Windows 11 / Microsoft Edge | Cambió la ficha | Se ingresaron las credenciales de la cuenta registrada. El sistema permitió iniciar sesión y redirigió a /inicio, donde se mostró el panel principal con los proyectos recientes y la cuenta activa. La ruta de destino observada fue diferente a la indicada en el resultado esperado (/proyectos). Se adjunta la evidencia T01.2-iniciar sesión.png | Plataforma |
| T01.3 | A3 · Recuperar contraseña | 27-11-26 08:52pm | Laptop con Windows 11 / Microsoft Edge | Pasa | Se solicitó la recuperación de contraseña para la cuenta registrada y muestra mensaje «Si el correo está registrado, recibirás un enlace para restablecer tu contraseña». El sistema permitió acceder al enlace de recuperación y establecer una nueva contraseña. Se mostró el mensaje «Tu contraseña se actualizó. Ya puedes iniciar sesión». Posteriormente, se comprobó que la nueva contraseña permite iniciar sesión y que la anterior ya no funciona. Se adjunta T01.3-recuperacion.png | - |
| T01.4 | E1 · Credenciales incorrectas | 27-11-26 08:55pm | Laptop con Windows 11 / Microsoft Edge | Cambió la ficha | Se ingresó el correo de una cuenta registrada junto con una contraseña incorrecta. El sistema rechazó las credenciales, no permitió iniciar sesión y mostró el mensaje «El correo o la contraseña no son correctos» en lugar del mensaje esperado. Se adjunta T01.4-credenciales-incorrectas.png | Plataforma |
| T01.5 | E2 · Contraseña débil | 27-11-26 09:05pm | Laptop con Windows 11 / Microsoft Edge | Cambió la ficha | Se intentó registrar una cuenta utilizando la contraseña débil abc. El sistema rechazó el registro y mostró el mensaje «La contraseña es muy débil. Elige una más larga y con letras y números» en lugar del mensaje esperado. Se comprobó que la cuenta no fue creada. Se adjunta T01.5-contrasena-debil.png | Plataforma |
| T01.6 | E4 · Enlace de recuperación ya usado | 27-11-26 09:09pm | Laptop con Windows 11 / Microsoft Edge | Pasa | Después de completar la recuperación de contraseña en T01.3, se volvió a abrir el mismo enlace utilizado. El sistema rechazó el enlace y mostró el mensaje «El enlace para restablecer la contraseña no es válido, ya venció o ya fue utilizado. Solicita uno nuevo». Se adjunta T01.6-enlace-recuperacion-usado.png | - |
| T01.7 | E3 · Enlace de confirmación inválido | 27-11-26 09:14pm | Laptop con Windows 11 / Microsoft Edge | Pasa | Se volvió a abrir el enlace de confirmación utilizado durante el registro de la cuenta en T01.1. El sistema rechazó el enlace, redirigió a /entrar y mostró el mensaje «El enlace de confirmación no es válido o ya venció. Solicita uno nuevo». Se adjunta T01.7-enlace-confirmacion-invalido.png | - |
| T01.8 | Postcondición · Aislamiento (criterio de RF-01) | 27-11-26 09:23pm | Laptop con Windows 11 / Microsoft Edge y Google Chrome | Pasa | Se inició sesión con la cuenta A en Microsft Edge y se creó el proyecto de prueba «Privado A». Posteriormente, se inició sesión con la cuenta B en Google Chrome en una sesión independiente. Se comprobó que el proyecto no aparece en su lista y que, al intentar acceder directamente mediante la URL del proyecto, no se muestra su contenido y mostró el mensaje «Este proyecto no existe o no es tuyo». Se adjuntan las evidencias T01.8-acceso-directo.png | - |

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
|  |  |  |  |

## Qué hice, con mis palabras
En esta primera entrega realicé las ocho trayectorias de prueba del caso de uso CU-01 en la versión candidata de Sentinels. Probé el registro, inicio de sesión y recuperación de contraseña, incluyendo distintos escenarios de error. Registré los resultados obtenidos, anoté las diferencias encontradas respecto a lo esperado y agregué las capturas de evidencia correspondientes. Queda pendiente A36.4 Re-prueba.
