# SP10-A26 · Pruebas de funcionalidad · Luis Fernando Martínez González

Casos de uso: CU-07 (Exportar el reporte (RF-26)), CU-10 (Administrar cuentas (RF-31, RN-07)) · **9 trayectorias**.

Los datos de prueba y el **resultado esperado** de cada trayectoria están en el plan SP9-A32 (`santiago-illoldi-plan-funcionalidad-s9.md`), sección 2. Se prueba en la **versión candidata** (desplegada el jueves 26-nov 22:00), del viernes 27 al sábado 28-nov 20:00. Solo hay cuatro resultados: **Pasa**, **Falla**, **No se pudo** y **Cambió la ficha** (plan, sección 3). Toma la captura **antes** de escribir el resultado y guárdala en `capturas/martinez/` con el id de la trayectoria en el nombre (`T01.1.png`).

Cuenta A: la cuenta del equipo, con 32 proyectos, entre ellos «Hotel Proyecto Sentinels» (análisis del 21-nov 01:08, 55 hallazgos). Cuenta B: una cuenta sin proyectos, abierta en otro navegador. La cuenta A pasó a ser administradora el 27-nov a las 15:24 (fila agregada a `public.administradores` por Luis) para T10.1 y T10.2; la cuenta B no lo es. Todo se probó desde `https://sentinels-web-phi.vercel.app`, con la API `0.2.0` y el motor `0.1.0`.

| Id | Trayectoria | Fecha y hora | Computadora | Resultado | Qué pasó (con la captura) | Quién lo corrige |
|---|---|---|---|---|---|---|
| T07.1 | P · JSON | 27-nov 15:09 | laptop Windows, Chrome | Pasa | «Exportar JSON» descarga `sentinels-hotel-proyecto-sentinels-2026-11-21.json` con 55 hallazgos; la pantalla dice «Mostrando 55 de 55». Contra `api/app/reporte.schema.json`: 0 errores. Para comprobar el validador, se le quitó una regla a un hallazgo y se puso una severidad inventada en otro: marcó los 2 errores (captura [T07.1-T07.5-T07.6-tablero](capturas/martinez/T07.1-T07.5-T07.6-tablero.jpeg)) | — |
| T07.2 | P · PDF | 27-nov 15:10 | laptop Windows, Chrome | Pasa | «Exportar PDF» abre la vista de impresión con «Imprimir / Guardar como PDF». Tiene 55 filas; la primera (`demo.py:19`, Media) y la última (`tests/test_tarifas.py:34`, Baja) coinciden con el tablero. En impresión, la regla `@media print` oculta el encabezado y los botones. El cuadro de impresión no se abrió (captura [T07.2-vista-impresion](capturas/martinez/T07.2-vista-impresion.jpeg)) | — |
| T07.3 | E · Proyecto ajeno | 27-nov 15:11 | laptop Windows, navegador de la app de Claude | Pasa | La cuenta B abre el reporte del hotel de la cuenta A. La página dice «Este proyecto no existe o no es tuyo», sin datos, y la API responde 404 `no_encontrado` (captura [T07.3-cuenta-B](capturas/martinez/T07.3-cuenta-B.jpeg)) | — |
| T07.4 | E · Análisis de otro proyecto | 27-nov 15:12 | laptop Windows, Chrome | Pasa | `GET /proyectos/<hotel>/analisis/<análisis de Cafeteria-copia>/reporte` con la cuenta A responde 404 «Análisis no encontrado.». El mismo análisis pedido desde su propio proyecto responde 200. La página dice «Este proyecto no existe o no es tuyo» (captura [T07.4-analisis-ajeno](capturas/martinez/T07.4-analisis-ajeno.jpeg)) | — |
| T07.5 | A · No gasta cuota | 27-nov 15:11 | laptop Windows, Chrome | Pasa | Antes de exportar, «20 de 20»; después de dos JSON y la vista de impresión, `/cuota` devuelve `usadas 0 · límite 20 · restantes 20` (captura [T07.1-T07.5-T07.6-tablero](capturas/martinez/T07.1-T07.5-T07.6-tablero.jpeg)) | — |
| T07.6 | Ficha vs. pantalla | 27-nov 15:08 | laptop Windows, Chrome | Cambió la ficha | La pantalla ofrece dos botones, «Exportar JSON» y «Exportar PDF», en lugar de un selector de formato (captura [T07.1-T07.5-T07.6-tablero](capturas/martinez/T07.1-T07.5-T07.6-tablero.jpeg)) | Francisco (ficha de CU-07, A23.3) |
| T10.1 | P · Buscar y bloquear | 27-nov 15:26 | laptop Windows, Chrome | Cambió la ficha | Con la cuenta A ya administradora (`/admin/sesion` → `administrador: true`), `/admin` solo trae «Cuota de consultas de IA», «Reglas activas» y «Modelo de IA»: no se pueden buscar ni bloquear cuentas. `/admin/cuentas` y `/admin/usuarios` responden 404. CU-10 (RF-31) está fuera de la v1.0 (captura [T10.1-T10.2-admin](capturas/martinez/T10.1-T10.2-admin.jpeg)) | Francisco (ficha de CU-10, A23.3) |
| T10.2 | P · Eliminar | 27-nov 15:26 | laptop Windows, Chrome | Cambió la ficha | En la misma pantalla no hay forma de eliminar una cuenta, así que RN-07 (borrar sus proyectos) no se puede ejercitar desde la administración (captura [T10.1-T10.2-admin](capturas/martinez/T10.1-T10.2-admin.jpeg)) | Francisco (ficha de CU-10, A23.3) |
| T10.3 | E · Cuenta normal | 27-nov 15:12 | laptop Windows, navegador de la app de Claude | Cambió la ficha | La cuenta B abre `/admin`: «Sin permiso · Solo una cuenta administradora puede ver y cambiar la configuración», sin datos. No hay gestión de usuarios que abrir porque CU-10 está fuera de la v1.0 (captura [T10.3-cuenta-B-admin](capturas/martinez/T10.3-cuenta-B-admin.jpeg)) | Francisco (ficha de CU-10, A23.3) |

**Sobre las capturas:** el agente tomó las capturas del área de la página, sin la barra de direcciones; la dirección y la hora de cada una están en su fila.

**Observaciones (no cambian ningún resultado):** (1) al abrir un proyecto recién creado salió una vez «No se pudo conectar con la API», y al recargar abrió bien. (2) En T07.4 la página dice «Este proyecto no existe o no es tuyo», aunque lo ajeno es el análisis y no el proyecto.

## Re-prueba del lunes 30-nov (16:00 a 20:00)

Solo las trayectorias que quedaron **Falla** o **Cambió la ficha**, corridas otra vez sobre lo desplegado ese día. Si ninguna falló, escribe «ninguna falló».

| Id | Fecha y hora | Resultado | Qué pasó (con la captura) |
|---|---|---|---|
|  |  |  |  |

## Qué hice, con mis palabras

Corrí las 9 trayectorias de CU-07 y CU-10 el viernes 27-nov sobre la versión candidata, con el coordinador (Claude) operando el navegador y yo dando las cuentas y la autorización de administrador. Exportar el reporte funciona como se espera: el JSON cumple el esquema, el PDF trae los mismos hallazgos que la pantalla, no gasta cuota y nadie ve el reporte de otro proyecto ni de otra cuenta (404). Las diferencias con la ficha son de forma: dos botones en lugar de un selector, y CU-10 (bloquear y borrar cuentas) no existe porque quedó fuera de la versión 1.0. Esas cuatro filas son «Cambió la ficha» y las corrige Francisco en sus fichas (A23.3).
