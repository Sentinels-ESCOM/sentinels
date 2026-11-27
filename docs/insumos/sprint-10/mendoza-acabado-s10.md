# SP10-A15 · Acabado de producción de la web

- **Rama:** `feat/plataforma/acabado-produccion`
- **PR:** PENDIENTE
- **CI:** PENDIENTE
- **SHA de entrega:** PENDIENTE
- **Origen de las capturas:** localhost
- **Fecha y hora de las capturas:** PENDIENTE

## A15.1 — Páginas de error

La 404 conserva el diseño existente. Las pantallas `error.tsx` y `global-error.tsx` muestran un mensaje general, permiten reintentar y volver a proyectos, y no presentan el mensaje ni la traza del error.

| Evidencia | Qué muestra |
|---|---|
| Prueba Vitest de `not-found.tsx` | PENDIENTE: salida de la prueba existente y revisión de la 404. |
| Pruebas Vitest de `error.tsx` y `global-error.tsx` | PENDIENTE: salida de las pruebas de render, mensaje seguro, regreso y reintento. |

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

Todas las capturas se tomarán en localhost, sin edición y con la barra de direcciones visible. Inserta cada imagen en su espacio y conserva su ruta relativa.

| Pantalla | Tema | Dispositivo | Qué muestra | Captura |
|---|---|---|---|---|
| 404 (`/ruta-inexistente`) | Claro | Computadora | Mensaje de página no encontrada y enlaces de regreso. | PENDIENTE — insertar captura aquí. |
| 404 (`/ruta-inexistente`) | Claro | Teléfono | La misma pantalla 404 en el viewport de teléfono. | PENDIENTE — insertar captura aquí. |
| 404 (`/ruta-inexistente`) | Oscuro | Computadora | La pantalla 404 en modo oscuro. | PENDIENTE — insertar captura aquí. |
| 404 (`/ruta-inexistente`) | Oscuro | Teléfono | La pantalla 404 oscura en el viewport de teléfono. | PENDIENTE — insertar captura aquí. |
| `error.tsx` | Claro | Computadora | Mensaje seguro, «Reintentar» y regreso a proyectos. | PENDIENTE — insertar captura aquí. |
| `error.tsx` | Claro | Teléfono | La pantalla de error en el viewport de teléfono. | PENDIENTE — insertar captura aquí. |
| `error.tsx` | Oscuro | Computadora | La pantalla de error en modo oscuro. | PENDIENTE — insertar captura aquí. |
| `error.tsx` | Oscuro | Teléfono | La pantalla de error oscura en el viewport de teléfono. | PENDIENTE — insertar captura aquí. |
| `global-error.tsx` | Claro | Computadora | Mensaje seguro, «Reintentar» y regreso, sin depender del layout raíz. | PENDIENTE — insertar captura aquí. |
| `global-error.tsx` | Claro | Teléfono | La pantalla global de error en el viewport de teléfono. | PENDIENTE — insertar captura aquí. |
| `global-error.tsx` | Oscuro | Computadora | La pantalla global de error en modo oscuro. | PENDIENTE — insertar captura aquí. |
| `global-error.tsx` | Oscuro | Teléfono | La pantalla global oscura en el viewport de teléfono. | PENDIENTE — insertar captura aquí. |
| `/proyectos` | Claro | Computadora | Título de pestaña e ícono de Sentinels. | PENDIENTE — insertar captura aquí. |
| `/proyectos` | Oscuro | Teléfono | Título de pestaña e ícono de Sentinels en el navegador móvil. | PENDIENTE — insertar captura aquí. |
| `/admin` | Claro | Teléfono | Título y descripción configurados para Administración. | PENDIENTE — insertar captura aquí. |
| `/diseno` | Oscuro | Computadora | Título de pestaña e ícono de Sentinels en modo oscuro. | PENDIENTE — insertar captura aquí. |

### Validación

| Comando (desde `web/`) | Resultado |
|---|---|
| `npm run lint` | PENDIENTE |
| `npm test` | PENDIENTE |
| `npm run build` | PENDIENTE |

## Qué hice, con mis palabras



