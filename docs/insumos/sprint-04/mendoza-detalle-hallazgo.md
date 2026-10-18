# SP4-A11 · Detalle del hallazgo con su explicación · Jorge Samuel Mendoza Domínguez (Yorch)

Rama de trabajo: `feat/plataforma/detalle-hallazgo`. Su contenido ya está integrado en `develop` mediante el PR #181: el tablero `web/src/app/proyectos/[id]/analisis/page.tsx` importa `DetalleHallazgo` y `ExplicacionHallazgo`.
Commits de A11: `941ec27` (detalle), `d189cca` (panel de explicación), `33fc3fe` (llamada y pruebas). `3a4464e` es un duplicado de `941ec27` creado por error; no cambia el contenido.
Despliegue de evidencias: https://sentinels-web-phi.vercel.app/proyectos

Estado general: **PARCIAL**. A11.1 y A11.2 están cumplidas con evidencia. A11.3 solo tiene evidencia del caso 403 y 429; el caso 503 no (ver causas).

## Plazo
- Plazo original del LEEME: sábado 17-oct, 20:00.
- Extensión: Luis Fernando Martínez González autorizó entregar A11 el domingo 18-oct, con las integraciones de A04, A07 y A19. Confirmación: mensaje de Luis en el grupo del equipo.

## Resumen por subactividad
| Subactividad | Estado | Evidencia |
|---|---|---|
| A11.1 Detalle del hallazgo desde el tablero | **COMPLETA** | `detalle-sin-explicacion.png` |
| A11.2 Botón "Explicar con IA" con [IA], modelo, versión y "sin validar" | **COMPLETA** (con proveedor simulado, ver pendientes) | `detalle-con-explicacion.png` |
| A11.3 Mensaje de la API en 403, 429 y 503 con el hallazgo visible | **PARCIAL**: 403 y 429 evidenciados; 503 no | `detalle-error-403.png` |

## Detalle por subactividad

### A11.1
- Al seleccionar un renglón del tablero se abre el detalle en el panel lateral: archivo:línea, severidad, estado "Detectado por regla", regla, requisito funcional, instrumento con versión, versión del motor y el mensaje del hallazgo.
- El detalle no tiene URL propia: se selecciona con estado local del tablero. El LEEME no fija una URL, así que lo documento como decisión.

### A11.2
- El botón "Explicar con IA" llama a `POST /proyectos/{id}/hallazgos/{hid}/explicacion` (`web/src/lib/explicaciones.ts`).
- La explicación se muestra con la etiqueta **[IA] sin validar**, el modelo (`determinista-v1`) y la versión (v1).
- La explicación de la evidencia viene del proveedor simulado de la API, que responde con un texto determinista y no consulta un modelo externo.

### A11.3
- **403 sin aceptación de IA:** el panel muestra el mensaje de la API ("Para usar la IA primero acepta el envío al proveedor.") con el enlace "Ir a aceptar el uso de IA", y el detalle sigue visible. **Evidenciado.**
- **429 (cuota agotada):** el manejo existe en `explicaciones.ts` y tiene prueba unitaria. **Evidenciado** en Vercel: no se provocó la cuota agotada en el despliegue.
- **503 (proveedor caído):** el manejo existe y tiene prueba unitaria. **Sin captura** en Vercel: no se provocó la caída del proveedor en el despliegue.

## Evidencias
| Caso | Archivo | Qué muestra |
|---|---|---|
| Sin explicación | `docs/insumos/sprint-04/capturas-a11/detalle-sin-explicacion.png` | Hallazgo `ejemplo.py:1` (ruff D100) seleccionado; botón "Explicar con IA" sin texto generado |
| Con explicación | `docs/insumos/sprint-04/capturas-a11/detalle-con-explicacion.png` | Mismo hallazgo tras pulsar el botón: `[IA] sin validar`, `determinista-v1`, versión v1 |
| Error 403 | `docs/insumos/sprint-04/capturas-a11/detalle-error-403.png` | Hallazgo `ejemplo.py:10` (regla propia except-sin-tipo); alerta de la API con enlace a aceptar IA; detalle visible |
| Error 429 | `docs/insumos/sprint-04/capturas-a11/detalle-sin-explicacion.png` | Hallazgo `ejemplo.py:10` Cuando el límite se alcance, aparecerá la alerta con el mensaje de la API: “Llegaste al límite de hoy; intenta mañana.”; detalle visible |

Las capturas son del despliegue de `develop` en Vercel y no muestran correos ni tokens.

## Causas abiertas y pendientes
1. **Proveedor simulado:** confirmar con Luis o Mau si A11.2 debe demostrarse con un modelo real. Si sí, la captura con explicación se repite cuando el proveedor esté configurado.
2. **503 sin captura en Vercel:** se documenta la causa; el manejo está cubierto por pruebas unitarias.
3. **Contrato de explicación** (a confirmar con Mau y Jess):
   - `tokens`: entero en el YAML v0.3; objeto en la respuesta de A07.
   - `estado`: no está en el contrato, pero la API lo devuelve ("sin validar" o "sin explicación"); la pantalla muestra "sin validar".
   - Cuerpo del POST: no documentado en el contrato; la llamada envía `archivo`, `linea`, `regla` y `severidad`.
4. **URL del detalle:** no definida por el LEEME; el detalle es estado local del tablero.

## Verificaciones locales (sobre `develop` tras la integración)
- `npm test`: 3 archivos, 33 pruebas, 0 fallas.
- `npm run lint`: sin errores.
- `npm run build`: compilado, 12 rutas generadas.
- `npm run contraste` (ejecutado en la rama antes de integrar `develop`): 166 aprobados, 0 reprobados.
- Grep de `zinc-|slate-|cyan-|indigo-|text-white|bg-white|#|rgb\(|dark:` en archivos nuevos: sin coincidencias.