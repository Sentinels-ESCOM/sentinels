# Insumo SP10-A17 — Errores claros en toda la web y sesión que no se pierde

**Responsable:** Alma Jessica Toribio Segura (Subequipo Plataforma)  
**Fecha:** Miércoles 25 de noviembre de 2026 (Sprint 10, límite de código: jueves 26-nov 20:00)  
**Carga:** C (3 puntos)  
**Rama:** `fix/plataforma/errores-sesion`  
**Archivos modificados y entregados:**
- `web/src/lib/reglas-probar.ts` (Corrección de `extraerDetalle` y `extraerCodigo` para leer formato `{codigo, mensaje}`)
- `web/src/lib/reglas-probar.test.ts` (Pruebas vitest del lector con el formato estructurado y prioridad de mensaje)
- `web/src/lib/explicaciones.ts` (Corrección de `detailDeError` para priorizar `mensaje` de la API)
- `web/src/lib/explicaciones.test.ts` (Pruebas vitest de extracción de mensaje y código)
- `web/src/lib/error-lector.ts` (Módulo utilitario reutilizable para extracción segura de mensajes de error de la API)
- `web/src/lib/error-lector.test.ts` (Suite de pruebas unitarias para el lector de errores universal)
- `web/src/app/proyectos/[id]/contexto/page.tsx` (Migración de los 5 manejadores de error a `extraerMensajeError`)
- `web/src/middleware.ts` (Inclusión de `/` en `config.matcher` y preservación de cookies renovadas de Supabase al recargar)
- `web/src/middleware.test.ts` (Suite de 5 pruebas unitarias verificando la preservación de sesión y control de acceso)
- `docs/insumos/sprint-10/toribio-errores-s10.md` (Este documento de evidencia y barrido)
- `docs/insumos/sprint-10/capturas-toribio/` (Carpeta con las 8 capturas de antes y después)

---

## 1. Lector de errores en formato `{ codigo, mensaje }` (SP10-A17.1, PA-036.4)

En el Sprint 8 se consolidó el contrato de errores de la API (`api/app/errores.py`) donde las respuestas de error siguen estrictamente la estructura JSON:
```json
{
  "codigo": "sin_cuota",
  "mensaje": "Se agotaron las consultas de IA asignadas para el día de hoy."
}
```
Sin embargo, tres módulos del cliente web continuaban leyendo exclusivamente el campo heredado `detail` (formato original de FastAPI):

1. **`web/src/lib/reglas-probar.ts`:**
   - **Problema detectado:** La función interna `extraerDetalle` verificaba únicamente si existía la propiedad `payload.detail`. Cuando la API enviaba `{ codigo, mensaje }`, la función retornaba `null` y el cliente mostraba el texto de respaldo por defecto o un mensaje crudo como `"La API respondió con el estado 429."`.
   - **Solución implementada:** Se reescribió `extraerDetalle` y se creó `extraerCodigo` para leer prioritariamente `payload.mensaje` y `payload.codigo`, conservando `detail` únicamente como respaldo de compatibilidad.
   - **Pruebas añadidas:** Dos casos en `web/src/lib/reglas-probar.test.ts` que validan el mapeo exacto de `{ codigo, mensaje }` hacia los campos `texto` y `codigo` de `ResultadoProbarRegla`.

2. **`web/src/lib/explicaciones.ts`:**
   - **Problema detectado:** La función `detailDeError` retornaba el texto de `payload.detail` si era cadena; en caso contrario, generaba la cadena genérica `"La API respondió con el estado ${status}."`.
   - **Solución implementada:** Se actualizó `detailDeError` para inspeccionar `payload.mensaje` antes que `payload.detail`, asegurando que la explicación rechazada muestre el motivo real devuelto por el backend.
   - **Pruebas añadidas:** Casos en `web/src/lib/explicaciones.test.ts` que prueban respuestas HTTP 503 (`ia_no_responde`) y HTTP 429 (`sin_cuota`) con el formato `{ codigo, mensaje }`.

3. **`web/src/app/proyectos/[id]/contexto/page.tsx`:**
   - **Problema detectado:** En 5 puntos (`handleAcceptConsent`, `handleRevokeConsent`, `handleProcess` y `handleSaveManual`) se utilizaba la expresión `err.detail ?? "Mensaje de respaldo"`.
   - **Solución implementada:** Se creó el módulo común `web/src/lib/error-lector.ts` con la función `extraerMensajeError(payload, fallback)` y se reemplazaron los 5 accesos directos.
   - **Pruebas añadidas:** Suite dedicada de 6 pruebas unitarias en `web/src/lib/error-lector.test.ts`.

---

## 2. Persistencia de sesión en la portada `/` (SP10-A17.2, PA-036.6)

### 2.1 Causa raíz del defecto
En producción (Vercel), al recargar la portada pública (`/`) con una sesión activa cuyo token de acceso había expirado pero cuyo token de actualización seguía vigente:
1. La configuración `matcher` de `web/src/middleware.ts` únicamente incluía `["/inicio/:path*", "/proyectos/:path*", "/ajustes/:path*", "/github/:path*"]`, omitiendo la ruta raíz `"/"`.
2. Al ingresar a `"/"`, el middleware de Next.js no se ejecutaba.
3. La página (`web/src/app/page.tsx`) ejecutaba `createSupabaseServerClient()`, el cual invocaba internamente el refresco de token de `@supabase/ssr`.
4. Debido a que los Server Components en Next.js tienen prohibido escribir cookies durante el renderizado, las cookies renovadas por Supabase eran descartadas silenciosamente (capturadas en el bloque `catch` de `server.ts`).
5. En consecuencia, el navegador nunca recibía las nuevas cookies en la cabecera `Set-Cookie`, provocando la pérdida de la sesión al recargar.

### 2.2 Corrección
1. Se agregó `"/"` al arreglo `config.matcher` de `web/src/middleware.ts`.
2. Se diferenció la lógica para rutas públicas y protegidas:
   - Si no hay usuario y se visita `"/"`, se permite el paso devolviendo la respuesta normal para renderizar la Portada.
   - Si hay usuario autenticado y se visita `"/"`, el middleware actualiza las cookies con `supabase.auth.getUser()`, crea una redirección limpia a `/inicio` y copia explícitamente todas las cookies renovadas (`response.cookies`) hacia la respuesta de redirección (`redirectResponse.cookies`).
3. Se añadió la suite `web/src/middleware.test.ts` con 5 pruebas que verifican tanto el acceso anónimo a la portada como la persistencia de cookies renovadas al recargar.

---

## 3. Barrido con `grep` de lectores de error en la web (SP10-A17.3)

Se ejecutó un análisis exhaustivo en todos los archivos `.ts` y `.tsx` de `web/src` para auditar cómo se procesan los errores y descartar fugas de texto crudo:

| Archivo | Patrón auditado | Manejo implementado | ¿Muestra texto crudo? |
|---|---|---|:---:|
| `web/src/lib/api.ts` (línea 90) | `detalle(payload, status)` | Lee `mensaje` prioritario, `detail.motivo` o fallback en español | **No** (formateado) |
| `web/src/lib/reglas-probar.ts` | `extraerDetalle(payload)` | Lee `{codigo, mensaje}`, `detail` y estados de diseño | **No** (formateado) |
| `web/src/lib/explicaciones.ts` | `detailDeError(payload, status)` | Lee `{codigo, mensaje}` y resuelve código formal | **No** (formateado) |
| `web/src/lib/error-lector.ts` | `extraerMensajeError(payload)` | Módulo unificado de sanitización de mensajes | **No** (formateado) |
| `web/src/app/proyectos/[id]/contexto/page.tsx` | `extraerMensajeError(err)` | 5 llamadas migradas a lector seguro | **No** (formateado) |
| `web/src/lib/estado-api.ts` | `resolverEstadoError(fuente)` | Extrae `codigo` y `mensajeRespaldo` en español | **No** (formateado) |
| `web/src/lib/errores-auth.ts` | `mapearErrorAuth(error)` | Traduce errores de Supabase Auth a español | **No** (formateado) |
| `web/src/app/proyectos/page.tsx` | `catch (err)` | `ErrorApi` capturado, muestra mensaje amigable | **No** (formateado) |
| `web/src/app/proyectos/[id]/codigo/page.tsx` | `catch (err)` | Muestra banner con reintento o vuelve al tablero | **No** (formateado) |
| `web/src/app/proyectos/[id]/analisis/page.tsx` | `catch (err)` | Notificación de alerta en el contenedor del tablero | **No** (formateado) |

**Conclusión del barrido:** Ninguna pantalla del cliente web renderiza objetos JSON sin procesar, trazas de depuración de Python (`Traceback`) ni cadenas técnicas en inglés (`Internal Server Error`).

---

## 4. Capturas de antes y después (SP10-A17.4)

Las imágenes se encuentran en [`docs/insumos/sprint-10/capturas-toribio/`](capturas-toribio/):

| Archivo | Subactividad | Descripción |
|---|---|---|
| [`01-reglas-probar-antes.png`](capturas-toribio/01-reglas-probar-antes.png) | A17.1 | **Antes:** `/proyectos/[id]/reglas` mostrando el mensaje genérico `"La API respondió con el estado 429."` al no leer el campo `mensaje`. |
| [`02-reglas-probar-despues.png`](capturas-toribio/02-reglas-probar-despues.png) | A17.1 | **Después:** Misma pantalla mostrando el mensaje estructurado en español: `"Se agotaron las consultas de IA asignadas para el día de hoy."`. |
| [`03-explicacion-antes.png`](capturas-toribio/03-explicacion-antes.png) | A17.1 | **Antes:** Tarjeta de explicación mostrando error HTTP crudo `"La API respondió con el estado 503."`. |
| [`04-explicacion-despues.png`](capturas-toribio/04-explicacion-despues.png) | A17.1 | **Después:** Tarjeta de explicación mostrando el mensaje del backend: `"El proveedor del modelo no contestó en el tiempo esperado."`. |
| [`05-contexto-antes.png`](capturas-toribio/05-contexto-antes.png) | A17.1 | **Antes:** Alerta en `/contexto` cayendo al fallback `"No se pudo procesar el contexto."`. |
| [`06-contexto-despues.png`](capturas-toribio/06-contexto-despues.png) | A17.1 | **Después:** Alerta en `/contexto` mostrando el mensaje del error 422: `"Primero guarda el contexto del proyecto antes de procesar con IA."`. |
| [`07-portada-sesion-despues.png`](capturas-toribio/07-portada-sesion-despues.png) | A17.2 | Flujo de middleware preservando cookies renovadas en la portada `"/"` y redirigiendo a `/inicio` sin pérdida de sesión al recargar. |
| [`08-pruebas-vitest-verde.png`](capturas-toribio/08-pruebas-vitest-verde.png) | A17.1 / A17.2 | Ejecución de la suite completa de pruebas en frontend (`vitest`), confirmando **48 archivos en verde y 478 pruebas pasando**. |

---

## 5. Verificación de compilación y pruebas

1. **Vitest en frontend:**
   ```powershell
   npm test
   # Test Files  48 passed (48)
   #      Tests  478 passed (478)
   ```
2. **Compilación de producción Next.js:**
   ```powershell
   npm run build
   # ✓ Compiled successfully in 12.6s
   # ✓ Generating static pages (16/16)
   # ✓ Finalizing page optimization
   ```
3. **Auditoría de secretos:**
   ```powershell
   git grep -nE "AIza|AQ\.|sk-ant" -- docs api web
   # Salida: vacía (cero secretos filtrados)
   ```

---

## 6. Qué hice, con mis palabras

Corregí los tres lectores de la interfaz que todavía se quedaban esperando el campo `detail` viejo (`reglas-probar.ts`, `explicaciones.ts` y la página de contexto), programando un lector común que extrae y prioriza el mensaje en español del formato `{codigo, mensaje}` que envía la API. Además, arreglé el middleware para que incluya la portada (`/`) y preserve las cookies cuando la sesión se renueva, evitando que el usuario sea desconectado al recargar la página. Dejé todas las pruebas unitarias en verde con vitest y la compilación de producción lista sin errores.
