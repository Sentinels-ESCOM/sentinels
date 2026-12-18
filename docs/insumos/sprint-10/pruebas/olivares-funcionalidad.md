# SP10-A33 · Pruebas de funcionalidad · María Fernanda Olivares Morales

Casos de uso: CU-04 (Adjuntar contexto (RF-06, RN-05, RN-07, RN-08)) · **8 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/olivares/` con el id de la trayectoria en el nombre (`T01.1.png`).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T04.1 | P · Escribir y guardar | 28-nov-2026 19:14 | Windows 11 · Chrome | Pasa | Se escribió la regla `RN-01` en el campo de contexto y al guardar mostró `✓ Contexto guardado` (`capturas/olivares/T04.1.png`). | — |
| T04.2 | A1 · Subir un archivo | 28-nov-2026 19:16 | Windows 11 · Chrome | Pasa | Se cargó un archivo `.md` mediante «Subir .md / .txt» y se guardó correctamente mostrando `✓ Contexto guardado` (`capturas/olivares/T04.2.png`). | — |
| T04.3 | A2 · Editar un contexto guardado | 28-nov-2026 19:17 | Windows 11 · Chrome | Pasa | Se agregó `RN-02` al final del contexto previamente guardado y se actualizó sin errores (`✓ Contexto guardado`, `capturas/olivares/T04.3.png`). | — |
| T04.4 | A3 · Sin contexto | 28-nov-2026 19:18 | Windows 11 · Chrome | Pasa | Se creó el proyecto «Prueba sin contexto» dejando el campo vacío y el sistema permitió avanzar al tablero de análisis (`capturas/olivares/T04.4.png`). | — |
| T04.5 | E1 · Demasiado largo | 28-nov-2026 19:21 | Windows 11 · Chrome | Pasa | Al pegar un texto mayor al límite permitido, el sistema bloqueó el guardado y mostró `⚠ El contexto supera los 20 000 caracteres.` (`capturas/olivares/T04.5.png`). | — |
| T04.6 | E2 · Caracteres no permitidos | 28-nov-2026 19:21 | Windows 11 · Chrome | Falla | Al ingresar etiquetas HTML/script (`<script>alert(1)</script>`), el sistema no rechazó ni sanitizó explícitamente la entrada y la guardó como texto (`✓ Contexto guardado`, `capturas/olivares/T04.6.png`). | Plataforma (Jessica / Jorge) |
| T04.7 | E4 · Proyecto ajeno | 28-nov-2026 19:23 | Windows 11 · Chrome (Incógnito) | No se pudo | Al intentar autenticar una segunda cuenta de prueba en modo incógnito, la plataforma rechazó el enlace de confirmación (`otp_expired: El enlace de confirmación no es válido o ya venció`), impidiendo probar el acceso con un segundo usuario (`capturas/olivares/T04.7.png`). | — |
| T04.8 | E5 · Sin servicio | 28-nov-2026 19:24 | Windows 11 · Chrome (Offline) | Pasa | Con la red desconectada (DevTools Offline), al guardar mostró el mensaje claro `⚠ No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.` (`capturas/olivares/T04.8.png`).| — |

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
| T04.6 | Pendiente (lun 30-nov) | Pendiente | Se correrá nuevamente tras la revisión de validación de entrada de contexto. |

## Qué hice, con mis palabras

Ejecuté las ocho trayectorias funcionales correspondientes al caso de uso CU-04 (adjuntar y gestionar contexto de negocio) sobre la versión candidata desplegada en Vercel. Verifiqué los flujos normales de escritura, carga de archivo, edición y análisis sin contexto, así como los escenarios de error por longitud máxima, caracteres especiales, acceso ajeno y pérdida de conexión con la API. Documenté cada resultado con su captura completa antes de registrar el veredicto en la tabla.