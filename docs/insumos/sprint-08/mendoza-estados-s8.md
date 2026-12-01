# Entrega Sprint 08 — estados de la aplicación

- **Autor:** Jorge Samuel Mendoza Domínguez (Yorch)
- **Actividades:** SP8-A08 y SP8-A16
- **Rama:** `feat/plataforma/estados`
- **Fecha:** 14-nov-2026
- **PR:** Pendiente / no verificado

## Resumen por subactividad

| Subactividad | Resultado | Archivos principales |
|---|---|---|
| SP8-A08.1 | Componentes de progreso, aviso y error; resolución de errores por código con fallback provisional HTTP | `web/src/components/sentinels/indicadores-estado.tsx`, `web/src/lib/estado-api.ts`, `web/src/components/sentinels/indicadores-estado.test.tsx`, `web/src/lib/estado-api.test.ts` |
| SP8-A08.2 | Indicadores aplicados a explicación, alternativas y resumen; protección síncrona contra doble envío y reintento | `web/src/components/sentinels/explicacion-hallazgo.tsx`, `web/src/components/sentinels/propuesta-correccion.tsx`, `web/src/components/sentinels/resumen-diagnostico.tsx`, `web/src/lib/consulta-ia-segura.ts`, `web/src/lib/estados-ia-pantallas.test.tsx` |
| SP8-A08.3 | Galería de estados SP8 agregada a `/diseno`; las capturas requeridas siguen pendientes | `web/src/app/diseno/page.tsx`, `web/src/app/diseno/demos.tsx`, este archivo |
| SP8-A16.1 | Pruebas Vitest de API lenta, apagada, 503 y 429 en los tres flujos | `web/src/lib/estados-ia-pantallas.test.tsx`, `web/src/components/sentinels/estados-ia.test-utils.tsx`, `web/src/components/sentinels/propuesta-correccion.test.tsx` |
| SP8-A16.2 | Pruebas de navegador del aviso de servidor dormido y doble clic real en las acciones de IA | `web/tests/desbordamiento/estados-ia.spec.ts`, `web/playwright.config.ts` |
| SP8-A16.3 | Estados largos añadidos a la prueba de desbordamiento y helpers compartidos | `web/tests/desbordamiento/sin-desbordamiento.spec.ts`, `web/tests/desbordamiento/playwright-helpers.ts`, `web/tests/desbordamiento/mock-servers.ts`, `web/tests/desbordamiento/estados-ia.spec.ts` |

## Decisiones provisionales

- **Prioridad del código.** Si la respuesta incluye un `codigo` explícito, `estado-api.ts` lo usa primero. Si falta, las inferencias provisionales por HTTP quedan aisladas en `resolverEstadoError`, con TODO para retirarlas cuando el contrato v0.8 se integre: 429 → `sin_cuota`; 403 de consultas de IA → `sin_aceptacion`; 503 → `error_interno`, conservando el mensaje de la API como respaldo; falta de respuesta → “No se pudo conectar con la API”.
- **Alcance del 503.** El 503 sin `codigo` no distingue por sí solo si proviene de IA, Supabase, GitHub o del motor de análisis; por eso el fallback es `error_interno`. El texto de proveedor `ia_no_responde` requiere el código explícito.
- **PA-029.7.** La prueba automatizada muestra el aviso de servidor dormido en Inicio después de 5 s, con el texto “Puede tardar hasta un minuto”, y comprueba que desaparece al responder la API. Se tomó como lectura de diseño la relación con SP7-A21. Es una suposición por confirmar con Luis; no demuestra que Render haya despertado realmente.
- **Ubicación de Playwright.** Los specs están en `web/tests/desbordamiento/`, que es el `testDir` de `web/playwright.config.ts`. Así se incluyen en el conjunto de pruebas que ejecuta CI, sin modificar el workflow.
- **Muestrario de capturas.** `/diseno` presenta todos los estados con los componentes de la aplicación y acciones inertes. No sustituye una captura del flujo real salvo que Luis confirme que el catálogo es evidencia suficiente.

## Estados y evidencias

Todas las capturas están **PENDIENTE** hasta que Jorge las suba. Los nombres indican el archivo esperado; no se creó ninguna imagen.

| Estado | Texto del diseño | Pantalla donde capturar | Imagen del diseño | Captura clara | Captura oscura | Tipo |
|---|---|---|---|---|---|---|
| Cargando | “Cargando…” | `/diseno#estado-cargando` | `design/pantallas/sp08/imagenes/estados-catalogo.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-cargando-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-cargando-oscuro.png` | Catálogo en `/diseno` |
| Procesando · Subiendo | “Subiendo” | `/diseno#estado-procesando-subiendo` | `design/pantallas/sp08/imagenes/estados-catalogo.png`, `design/pantallas/sp08/imagenes/estados-en-pantallas.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-procesando-subiendo-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-procesando-subiendo-oscuro.png` | Catálogo en `/diseno` |
| Procesando · Revisando el archivo | “Revisando el archivo” | `/diseno#estado-procesando-revisando` | `design/pantallas/sp08/imagenes/estados-catalogo.png`, `design/pantallas/sp08/imagenes/estados-en-pantallas.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-procesando-revisando-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-procesando-revisando-oscuro.png` | Catálogo en `/diseno` |
| Procesando · Analizando | “Analizando N archivos” (N de muestra: 12) | `/diseno#estado-procesando-analizando` | `design/pantallas/sp08/imagenes/estados-catalogo.png`, `design/pantallas/sp08/imagenes/estados-en-pantallas.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-procesando-analizando-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-procesando-analizando-oscuro.png` | Catálogo en `/diseno` |
| Procesando · Listo | “Listo” | `/diseno#estado-procesando-listo` | `design/pantallas/sp08/imagenes/estados-catalogo.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-procesando-listo-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-procesando-listo-oscuro.png` | Catálogo en `/diseno` |
| Consultando a la IA | “[IA] Consultando a la IA… Puede tardar hasta un minuto. Mientras tanto puedes seguir revisando lo que detectó el motor.” | Detalle de hallazgo o resumen; alternativa en `/diseno#estado-consultando-ia` | `design/pantallas/sp08/imagenes/estados-catalogo.png`, `design/pantallas/sp08/imagenes/estados-en-pantallas.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/flujo-consultando-ia-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/flujo-consultando-ia-oscuro.png` | Flujo real; catálogo disponible |
| Intentando conectar | “Se está intentando conectar con el servicio…” · “Intento 2 de 3” | `/diseno#estado-intentando-conectar` | `design/pantallas/sp08/imagenes/estados-catalogo.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-intentando-conectar-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-intentando-conectar-oscuro.png` | Catálogo; no está conectado a un flujo real |
| No se conectó | “No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.” · “Reintentar” | Acción de IA en detalle/resumen o `/diseno#estado-sin-respuesta` | `design/pantallas/sp08/imagenes/estados-catalogo.png`, `design/pantallas/sp08/imagenes/codigos-de-error.png`, `design/pantallas/sp08/imagenes/estados-en-pantallas.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/flujo-sin-respuesta-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/flujo-sin-respuesta-oscuro.png` | Flujo real posible; reintentos automáticos no conectados |
| Servidor despertando | “El servidor estaba en reposo y está despertando. Puede tardar hasta un minuto; no cierres la página.” | Inicio (`/inicio`) | `design/pantallas/sp08/imagenes/estados-catalogo.png`, `design/pantallas/sp08/imagenes/estados-en-pantallas.png`, `design/pantallas/sp08/imagenes/inicio.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/flujo-servidor-despertando-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/flujo-servidor-despertando-oscuro.png` | Flujo real condicional; Render no verificado |
| Entorno aislado no disponible | “Las pruebas no se ejecutaron: el entorno aislado no está disponible. Lo que Sentinels revisó sin ejecutar sigue aquí. La alternativa queda «No se pudo validar» y los tiempos, «No medidos».” | Inicio; catálogo en `/diseno#estado-entorno-no-disponible` | `design/pantallas/sp08/imagenes/estados-catalogo.png`, `design/pantallas/sp08/imagenes/estados-en-pantallas.png`, `design/pantallas/sp08/imagenes/inicio.png`, `design/pantallas/sp08/imagenes/tiempos.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-entorno-no-disponible-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-entorno-no-disponible-oscuro.png` | Catálogo; estado real depende de `/health` |
| `sin_sesion` | “Tu sesión terminó. Inicia sesión de nuevo para continuar.” · “Iniciar sesión” | `/diseno#estado-sin_sesion` | `design/pantallas/sp08/imagenes/codigos-de-error.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-sin-sesion-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-sin-sesion-oscuro.png` | Catálogo; 401 no controlable desde Vercel |
| `sin_permiso` | “No tienes permiso para ver esto. Pídele acceso a quien lo compartió.” | `/diseno#estado-sin_permiso` | `design/pantallas/sp08/imagenes/codigos-de-error.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-sin-permiso-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-sin-permiso-oscuro.png` | Catálogo; 403 no controlable desde Vercel |
| `no_encontrado` | “Esto ya no existe; puede que se haya borrado.” · “Volver a Proyectos” | `/diseno#estado-no_encontrado` | `design/pantallas/sp08/imagenes/codigos-de-error.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-no-encontrado-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-no-encontrado-oscuro.png` | Catálogo; 404 del estado IA no controlable de forma fiable |
| `entrada_invalida` | “Lo que enviaste no se puede analizar: {motivo de la API}.” Ejemplo de muestra: “el archivo no es .py”. | `/diseno#estado-entrada_invalida` | `design/pantallas/sp08/imagenes/codigos-de-error.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-entrada-invalida-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-entrada-invalida-oscuro.png` | Catálogo; 422 controlado no disponible en Vercel |
| `sin_aceptacion` | “Para usar la IA en este proyecto, primero revisa qué se envía al proveedor y acéptalo. Sin eso, el tablero muestra solo lo que detectó el motor.” · “Revisar y aceptar” | `/diseno#estado-sin_aceptacion` | `design/pantallas/sp08/imagenes/codigos-de-error.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-sin-aceptacion-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-sin-aceptacion-oscuro.png` | Catálogo; acción inerte en la galería |
| `sin_cuota` | “Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.” | `/diseno#estado-sin_cuota` | `design/pantallas/sp08/imagenes/codigos-de-error.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-sin-cuota-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-sin-cuota-oscuro.png` | Catálogo; no se consumieron 20 consultas reales |
| `ia_no_responde` | “El proveedor del modelo no contestó. Inténtalo de nuevo en unos minutos; lo que detectó el motor sigue disponible.” · “Reintentar” | `/diseno#estado-ia_no_responde` | `design/pantallas/sp08/imagenes/codigos-de-error.png`, `design/pantallas/sp08/imagenes/estados-en-pantallas.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-ia-no-responde-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-ia-no-responde-oscuro.png` | Catálogo; requiere código v0.8 para distinguirlo del 503 genérico |
| `entorno_no_disponible` | “Las pruebas no se ejecutaron: el entorno aislado no está disponible. Lo que Sentinels revisó sin ejecutar sigue aquí.” | `/diseno#estado-entorno_no_disponible` | `design/pantallas/sp08/imagenes/codigos-de-error.png`, `design/pantallas/sp08/imagenes/estados-catalogo.png`, `design/pantallas/sp08/imagenes/tiempos.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-entorno-no-disponible-error-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-entorno-no-disponible-error-oscuro.png` | Catálogo; `/health` de Vercel no verificado |
| `tiempo_agotado` | “Tardó más de lo permitido y se detuvo. Prueba con un archivo más pequeño o inténtalo de nuevo.” · “Reintentar” | `/diseno#estado-tiempo_agotado` | `design/pantallas/sp08/imagenes/codigos-de-error.png`, `design/pantallas/sp08/imagenes/estados-catalogo.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-tiempo-agotado-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-tiempo-agotado-oscuro.png` | Catálogo; timeout controlado no disponible en Vercel |
| `error_interno` | “Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.” · “Reintentar” | `/diseno#estado-error_interno` | `design/pantallas/sp08/imagenes/codigos-de-error.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-error-interno-claro.png` | PENDIENTE — `docs/insumos/sprint-08/evidencias-mendoza/catalogo-error-interno-oscuro.png` | Catálogo; no se provocó un fallo real de servidor |

## Verificación

Comandos ejecutados desde `web/`:

| Comando | Resultado real |
|---|---|
| `npm test` | **34 archivos y 356 pruebas pasaron** |
| `npm run lint` | `eslint .` terminó sin errores ni advertencias |
| `npx tsc --noEmit` | Terminó con código 0; sin salida |
| `npm run build` | Compiló correctamente; Next.js validó tipos y generó 15 páginas estáticas |
| `npx playwright test` | **123 passed (1.2m)** |

La primera ejecución de Playwright usó un build cuyo bundle no tenía las variables públicas de prueba y falló con `Internal Server Error`; se reconstruyó con las variables mock indicadas por `playwright.config.ts` y se volvió a ejecutar el comando. El resultado final es el conteo de la tabla.

La búsqueda solicitada de marcadores de llave encontró dos coincidencias: una llave de prueba sembrada en `api/tests/test_health.py:46` y la instrucción del propio `docs/insumos/sprint-08/LEEME.md:103`. No se comparte aquí el valor sembrado. Al incluir la referencia en este reporte se evitó copiar el patrón de búsqueda literal para no generar una coincidencia adicional.

## Límites conocidos

- `EstadoCarga`, `EstadoProcesando` (con etapas) y `EstadoIntentandoConectar` existen, pero ningún flujo real los usa todavía; la galería de `/diseno` los presenta como catálogo.
- El reintento automático de tres intentos, con dos segundos entre intentos, propuesto en el diseño no está implementado en `api.ts`. El botón manual “Reintentar” sí conserva la acción en los flujos que lo usan.
- En la vista previa de Vercel no se pueden provocar de forma controlada desde el navegador 403, 422, timeout, `ia_no_responde` ni `entorno_no_disponible`; los estados de error correspondientes se muestran en el catálogo de `/diseno`.
- `sin_cuota` no se capturó agotando las 20 consultas de una cuenta real.
- La fuente del diseño extiende el aviso de entorno aislado con “La alternativa queda «No se pudo validar» y los tiempos, «No medidos»”. `EstadoEntornoAislado` muestra el mensaje del código; la coincidencia visual completa de esa extensión en la galería no se verificó.
- Los clics dobles se probaron con clics de navegador en Playwright; no se hizo una comprobación manual fuera de Playwright.

## Pendiente / no verificado

- Respuesta de Luis sobre si el catálogo de `/diseno` es evidencia suficiente o si exige capturas de cada flujo real.
- Confirmación de Luis sobre si los estados “Intentando conectar” y “No se conectó” corresponden al alcance de A08 o a las actividades de Diego. El LEEME incluye esos estados en A08.1, pero excluye los reintentos automáticos.
- Integración del contrato v0.8 con `codigo`; hasta entonces continúa activo el fallback provisional por HTTP.
- Despertar real del servidor de Render y captura en Vercel en ambos temas.
- Todas las capturas de la tabla, claras y oscuras; ninguna está adjunta todavía.
- PR y entrega individual en Teams.
