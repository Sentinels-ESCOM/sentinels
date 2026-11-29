# SP10-A29 · Pruebas de funcionalidad · Jorge Samuel Mendoza Domínguez

Casos de uso: CU-02 (Gestionar proyectos (RF-02, RF-29, RN-05, RN-07)) · **8 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/mendoza/` con el id de la trayectoria en el nombre (`T01.1.png`).

**Entorno de las pruebas:** 2026-11-28 · MacBook · macOS · Chrome · versión desplegada en [https://sentinels-web-phi.vercel.app](https://sentinels-web-phi.vercel.app). **SHA:** PENDIENTE (el LEEME no proporciona uno).

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T02.1 | P · Crear proyecto | 2026-11-28 18:40 | MacBook · macOS · Chrome | Pasa | Inicié sesión con una cuenta de prueba, pulsé «+ Nuevo proyecto», llené el nombre y pulsé «Crear proyecto». Vi que el modal se cerró y que la lista mostró el proyecto nuevo con su nombre y fecha de creación. Captura: [T02.1.png](capturas/mendoza/T02.1.png) | N/A |
| T02.2 | A1 · Cancelar la creación | 2026-11-28 18:48 | MacBook · macOS · Chrome | Pasa | Con Network abierta, limpié la lista de solicitudes, pulsé «+ Nuevo proyecto» y «Cancelar». Vi que el modal se cerró y que no apareció `POST /proyectos`. Captura: [T02.2.png](capturas/mendoza/T02.2.png) | N/A |
| T02.3 | A2 · Borrar con confirmación | 2026-11-28 18:52 | MacBook · macOS · Chrome | Pasa | Copié la URL del proyecto creado en T02.1, limpié Network, pulsé «Borrar» y confirmé. Vi que se envió `DELETE /proyectos/{id}` y que la tarjeta desapareció. Al pegar la URL copiada, comprobé que ya no podía abrir el reporte. Capturas: [T02.3.png](capturas/mendoza/T02.3.png) (lista con el DELETE) y [T02.3b.png](capturas/mendoza/T02.3b.png) (URL sin acceso al reporte). | N/A |
| T02.4 | E1 · Nombre vacío | 2026-11-28 18:45 | MacBook · macOS · Chrome | Cambió la ficha | Con Network abierta, abrí «+ Nuevo proyecto», dejé el nombre vacío y pulsé «Crear proyecto». No vi ninguna solicitud en Network. El plan esperaba «El nombre del proyecto es obligatorio»; vi «Completa este campo». Cerré el modal con «Cancelar». Captura: [T02.4.png](capturas/mendoza/T02.4.png) | Por asignar (lo decide Luis) |
| T02.5 | E2 · Sesión expirada | 2026-11-28 19:08 | MacBook · macOS · Chrome | Cambió la ficha | Con la lista abierta, borré las cookies del sitio (Application → Cookies → Clear all cookies) e intenté crear un proyecto. El plan esperaba la redirección a `/entrar` con «Tu sesión ha expirado; por favor inicia sesión nuevamente»; vi «Se requiere una sesión para llamar a la API.». No verifiqué si la página redirigió a `/entrar`. Captura: [T02.5.png](capturas/mendoza/T02.5.png) | Por asignar (lo decide Luis) |
| T02.6 | E3 · Proyecto no encontrado | 2026-11-28 18:58 | MacBook · macOS · Chrome | Cambió la ficha | Creé un proyecto y abrí la lista en dos pestañas. Lo borré en la pestaña 1 y, sin recargar la pestaña 2, pulsé «Borrar» sobre el mismo proyecto y confirmé. El plan esperaba «No encontramos ese proyecto»; vi «No se encontró el proyecto o no tienes permiso para borrarlo.». Captura de la pestaña 2: [T02.6.png](capturas/mendoza/T02.6.png) | Por asignar (lo decide Luis) |
| T02.7 | E4 · Sin servicio | 2026-11-28 19:03 | MacBook · macOS · Chrome | Cambió la ficha | En la lista de proyectos, puse Network en Offline, pulsé «+ Nuevo proyecto», escribí un nombre y pulsé «Crear proyecto». El plan esperaba «El servicio no respondió; por favor intenta más tarde»; vi «No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.». Captura: [T02.7.png](capturas/mendoza/T02.7.png) | Por asignar (lo decide Luis) |
| T02.8 | Criterio de RF-29 · Otra cuenta no puede borrar | 2026-11-28 19:12 | MacBook · macOS · Chrome | Cambió la ficha | Con la cuenta A creé un proyecto y copié su id. Con la cuenta B, en otro navegador, intenté borrarlo como indica el plan. Vi que la respuesta fue 404 y que el proyecto de A siguió existiendo. El plan esperaba el mensaje «No encontramos ese proyecto»; vi «Este proyecto no existe o no es tuyo». Captura: [T02.8.png](capturas/mendoza/T02.8.png) | Por asignar (lo decide Luis) |

«Cambió la ficha» significa que el sistema hizo algo razonable, pero distinto de lo documentado; cuenta como Falla para la calificación.

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
|  |  |  |  |

## Qué hice, con mis palabras

