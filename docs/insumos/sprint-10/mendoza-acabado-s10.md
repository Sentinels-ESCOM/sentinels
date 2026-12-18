# SP10-A15 · Acabado de producción de la web

- **Rama:** `feat/plataforma/acabado-produccion`
- **PR:** #371
- **CI:** verde
- **SHA de entrega:** 80dda4f
- **Origen de las capturas:** localhost
- **Fecha y hora de las capturas:** 2026-11-28 13:00

## A15.1 — Páginas de error

La 404 conserva el diseño existente. Las pantallas `error.tsx` y `global-error.tsx` muestran un mensaje general, permiten reintentar y volver a proyectos, y no presentan el mensaje ni la traza del error.

| Evidencia | Qué muestra |
|---|---|
| Prueba Vitest de `not-found.tsx` | Incluida en la suite: 47 archivos y 465 pruebas, todas pasan. |
| Pruebas Vitest de `error.tsx` y `global-error.tsx` | Incluidas en la suite: 47 archivos y 465 pruebas, todas pasan. |

## A15.2 — Títulos, descripciones e ícono

La plantilla del título es `%s · Sentinels`. La descripción por defecto está en el layout raíz. La metadata propia de cada ruta queda así:

| Ruta | Título en la pestaña | Descripción |
|---|---|---|
| `/` | Analizador de código Python · Sentinels | Revisa buenas prácticas, seguridad y rendimiento en proyectos Python, con hallazgos por archivo y línea. |
| `/entrar` | Iniciar sesión · Sentinels | Entra para continuar a tus proyectos. |
| `/registro` | Crear cuenta · Sentinels | Regístrate con tu correo y una contraseña. |
| `/recuperar` | Recuperar contraseña · Sentinels | Ingresa el correo de tu cuenta para recibir un enlace de recuperación. |
| `/nueva-contrasena` | Nueva contraseña · Sentinels | Actualiza la contraseña de tu cuenta mediante el enlace de recuperación. |
| `/inicio` | Inicio · Sentinels | Consulta el resumen de tu cuenta en Sentinels. |
| `/proyectos` | Proyectos · Sentinels | Crea y administra tus proyectos de código Python. |
| `/proyectos/[id]` | Proyecto · Sentinels | Carga código Python y contexto para analizarlo con Sentinels. |
| `/proyectos/[id]/analisis` | Tablero de hallazgos · Sentinels | Consulta los hallazgos, filtros y detalles del análisis de un proyecto. |
| `/proyectos/[id]/codigo` | Código del proyecto · Sentinels | Consulta y edita los archivos, hallazgos y versiones del código del proyecto. |
| `/proyectos/[id]/contexto` | Contexto del proyecto · Sentinels | Revisa los elementos del contexto procesado y la aceptación para usar IA. |
| `/proyectos/[id]/reglas` | Reglas de negocio · Sentinels | Consulta las reglas del contexto y prueba una regla contra el código. |
| `/proyectos/[id]/reporte` | Reporte de análisis · Sentinels | Consulta e imprime los hallazgos del análisis del proyecto. |
| `/ajustes` | Ajustes · Sentinels | Configura el tema y el modelo de IA preferido. |
| `/admin` | Administración · Sentinels | Configura la cuota de consultas de IA, las reglas activas y el modelo. |
| `/diseno` | Muestrario del sistema de diseño · Sentinels | Componentes y estados del sistema de diseño de Sentinels en claro y oscuro. |
| `/github/callback` | Conectar GitHub · Sentinels | Finaliza la conexión con GitHub y regresa al proyecto. |

`web/src/app/favicon.ico` existe y Next.js lo reconoce como ícono de pestaña. La sección SP10-A15 no pide `apple-icon`.

## A15.3 — Capturas

Las capturas disponibles se reportan como tomadas en localhost. Se enlazan solo los archivos existentes en `capturas-mendoza-a15/`; las evidencias faltantes quedan pendientes.

| Pantalla | Tema | Dispositivo | Qué muestra | Captura |
|---|---|---|---|---|
| 404 (`/ruta-inexistente`) | Claro | Computadora | Mensaje de página no encontrada y enlaces de regreso. | [404-claro-escritorio.png](./capturas-mendoza-a15/404-claro-escritorio.png) — Qué muestra: pantalla 404 en claro, en computadora, con enlaces de regreso. — localhost. |
| 404 (`/ruta-inexistente`) | Claro | Teléfono | La misma pantalla 404 en el viewport de teléfono. | [404-claro-telefono.png](./capturas-mendoza-a15/404-claro-telefono.png) — Qué muestra: pantalla 404 en claro, en teléfono, con enlaces de regreso. — localhost. |
| 404 (`/ruta-inexistente`) | Oscuro | Computadora | La pantalla 404 en modo oscuro. | [404-oscuro-escritorio.png](./capturas-mendoza-a15/404-oscuro-escritorio.png) — Qué muestra: pantalla 404 en oscuro, en computadora. — localhost. |
| 404 (`/ruta-inexistente`) | Oscuro | Teléfono | La pantalla 404 oscura en el viewport de teléfono. | [404-oscuro-telefono.png](./capturas-mendoza-a15/404-oscuro-telefono.png) — Qué muestra: pantalla 404 en oscuro, en teléfono. — localhost. |
| `error.tsx` | Claro | Computadora | Mensaje seguro, «Reintentar» y regreso a proyectos. | [error-claro-escritorio.png](./capturas-mendoza-a15/error-claro-escritorio.png) — Qué muestra: pantalla de error en claro, en computadora, con reintento y regreso. — localhost. |
| `error.tsx` | Claro | Teléfono | La pantalla de error en el viewport de teléfono. | [error-claro-telefono.png](./capturas-mendoza-a15/error-claro-telefono.png) — Qué muestra: pantalla de error en claro, en teléfono, con reintento y regreso. — localhost. |
| `error.tsx` | Oscuro | Computadora | La pantalla de error en modo oscuro. | [error-oscuro-escritorio.png](./capturas-mendoza-a15/error-oscuro-escritorio.png) — Qué muestra: pantalla de error en oscuro, en computadora. — localhost. |
| `error.tsx` | Oscuro | Teléfono | La pantalla de error oscura en el viewport de teléfono. | [error-oscuro-telefono.png](./capturas-mendoza-a15/error-oscuro-telefono.png) — Qué muestra: pantalla de error en oscuro, en teléfono. — localhost. |
| `global-error.tsx` | Claro | Computadora | Mensaje seguro, «Reintentar» y regreso, sin depender del layout raíz. | PENDIENTE — falta esta captura. |
| `global-error.tsx` | Claro | Teléfono | La pantalla global de error en el viewport de teléfono. | PENDIENTE — falta esta captura. |
| `global-error.tsx` | Oscuro | Computadora | La pantalla global de error en modo oscuro. | PENDIENTE — falta esta captura. |
| `global-error.tsx` | Oscuro | Teléfono | La pantalla global oscura en el viewport de teléfono. | PENDIENTE — falta esta captura. |
| `/proyectos` | Claro | Computadora | Título de pestaña e ícono de Sentinels. | PENDIENTE — falta esta captura. |
| `/proyectos` | Oscuro | Teléfono | Título de pestaña e ícono de Sentinels en el navegador móvil. | PENDIENTE — falta esta captura. |
| `/admin` | Claro | Teléfono | Título y descripción configurados para Administración. | PENDIENTE — falta esta captura. |
| `/diseno` | Oscuro | Computadora | Título de pestaña e ícono de Sentinels en modo oscuro. | PENDIENTE — falta esta captura. |

### Validación

| Comando (desde `web/`) | Resultado |
|---|---|
| `npm run lint` | Sin errores. |
| `npm test` | 47 archivos; 465 pruebas, todas pasan. |
| `npm run build` | Correcto; 16 páginas. |

## Qué hice, con mis palabras

Hice lo que distingue una web profesional: una página 404 propia, una pantalla de error que no muestra el error crudo, el título correcto en cada pestaña y el ícono de Sentinels.


