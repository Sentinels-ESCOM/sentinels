# SP5-A37 · Encabezado de sesión, menú y cuota

Responsable: Jorge Samuel Mendoza Domínguez (Yorch) · Subequipo: Plataforma

Rama: `feat/plataforma/encabezado`

## A37.1 · Encabezado e identidad de sesión

**Qué se hizo:** el layout raíz monta `MarcoSesion`, que muestra el componente reutilizado `Barra` con nombre del sistema, correo de sesión y «Salir» en las pantallas protegidas. El cierre usa `signOut` de Supabase y redirige a `/entrar`. Las páginas públicas de autenticación no muestran el encabezado. Se retiró la barra duplicada de la pantalla de contexto.

**Archivos:** `web/src/app/layout.tsx`, `web/src/app/proyectos/[id]/contexto/page.tsx`, `web/src/components/sentinels/barra.tsx`, `web/src/components/sentinels/marco-sesion.tsx`, `web/src/lib/supabase/cerrar-sesion.ts`, `web/src/components/sentinels/barra.test.tsx`, `web/src/lib/supabase/cerrar-sesion.test.ts`, `web/vitest.config.ts`.

**Commits:** `80b6443` (`feat(web): agrega encabezado de sesión`).

**Prueba manual local:** aprobada por Jorge: encabezado y menú en `/proyectos`, otras pantallas del proyecto, páginas de autenticación sin encabezado y salida a `/entrar`.

**Automatización:** pruebas de encabezado y cierre de sesión aprobadas.

**Capturas locales; se reemplazarán por Vercel:**

- `capturas-a37/a37-proyectos-claro.png` — encabezado, menú y cuota en tema claro. Se tomó antes del ajuste final del texto y muestra «quedan 18 de 20»; el código actual usa el formato de A37.3 «18 de 20».
- `capturas-a37/a37-proyectos-oscuro.png` — encabezado, menú y cuota en tema oscuro. Se tomó antes del ajuste final del texto y muestra «quedan 18 de 20»; el código actual usa el formato de A37.3 «18 de 20».
- `capturas-a37/a37-proyecto-encabezado.png` — encabezado en una pantalla dentro de un proyecto.

## A37.2 · Navegación entre Proyectos y Ajustes

**Qué se hizo:** «Proyectos» sigue como enlace con foco visible y `aria-current="page"` en sus rutas. Tras integrarse `/ajustes` de Diego (A17) en `develop`, se habilitó «Ajustes» con `AJUSTES_DISPONIBLE = true`; ahora es un enlace a `/ajustes`, recibe foco y se marca con `aria-current="page"` en esa ruta. La página existe en `web/src/app/ajustes/page.tsx`, usa `MarcoSesion` desde el layout raíz y está protegida por el middleware. No se creó ni modificó la pantalla de Ajustes.

**Archivos:** `web/src/components/sentinels/navegacion-sesion.tsx`, `web/src/components/sentinels/navegacion-sesion.test.tsx`.

**Commits:** `fb87769` (`feat(web): agrega navegación de sesión`), `05aff88` (`feat(web): habilita el acceso a Ajustes`).

**Prueba manual local con la API real:** Jorge confirmó que el clic en Ajustes navega a `/ajustes`; el encabezado aparece y la pantalla actual queda marcada; Tab, foco visible y Enter funcionan; se puede volver a Proyectos y salir desde `/ajustes`; los temas claro y oscuro funcionan.

**Automatización:** tres pruebas verifican que Ajustes es un enlace a `/ajustes` con foco visible y sin `tabindex="-1"`, que lleva `aria-current="page"` en esa ruta, y que Proyectos conserva enlace, foco visible y marcado de sus rutas. El enlace nativo con `href` es enfocable por teclado.

**Capturas:**

- `capturas-a37/a37-ajustes-deshabilitado.png` — evidencia histórica del estado anterior, con Ajustes deshabilitado.
- `capturas-a37/a37-ajustes-habilitado.png` — pantalla de Ajustes habilitado en tema claro. Captura local; se reemplazará por Vercel cuando haya vista previa.

## A37.3 · Consultas de IA disponibles

**Qué se hizo:** la web consulta `GET /cuota` mediante `apiJson` y muestra «Consultas de IA hoy: n de m», usando `restantes` y `limite`. Valida que `usadas`, `limite` y `restantes` sean enteros no negativos y consistentes. Un 401, error de API/red o respuesta inválida muestra «No se pudo leer la cuota de IA», sin cifras inventadas. `restantes = 0` es válido.

El endpoint de A09, integrado en `develop`, devuelve `{usadas, limite, restantes}`, responde 401 sin sesión y 503 si Supabase falla.

**Archivos:** `web/src/components/sentinels/cuota-sesion.tsx`, `web/src/lib/cuota-ia.ts`, `web/src/lib/cuota-ia.test.ts`.

**Commits:** `416d755` (`feat(web): muestra la cuota de IA disponible`), `c8c65c9` (`fix(web): alinea el consumo con la cuota de IA`) y `88c0e72` (`fix(web): ajusta el texto visible de la cuota`).

**Prueba automatizada:** casos aprobados para respuesta válida, 401, cero restante, API caída, formato inválido y formato visible exacto.

**Prueba manual local con API real:** aprobada por Jorge; cuota visible con datos reales de `GET /cuota`.

**Capturas locales; se reemplazarán por Vercel:**

- `capturas-a37/a37-proyectos-claro.png` — cuota real junto al encabezado en tema claro. Captura previa al ajuste de texto: muestra «quedan 18 de 20».
- `capturas-a37/a37-proyectos-oscuro.png` — cuota real junto al encabezado en tema oscuro. Captura previa al ajuste de texto: muestra «quedan 18 de 20».

## A37.4 · Cierre de sesión y navegación atrás

**Qué se hizo:** el middleware evita almacenar respuestas de rutas privadas con `Cache-Control: private, no-store, max-age=0`. Si el navegador restaura una página desde bfcache, `MarcoSesion` vuelve a consultar la sesión y redirige a `/entrar` si ya no existe o no se puede verificar.

**Alcance:** el middleware y la revalidación en bfcache cubren el caso de Atrás sin sesión; el caso de volver con Atrás a una página cargada por otra cuenta en el mismo navegador no está cubierto (ver hallazgo para el Sprint 6).

**Archivos:** `web/src/middleware.ts`, `web/src/components/sentinels/marco-sesion.tsx`.

**Commits:** `2073729` (`fix(web): evita restaurar proyectos tras cerrar sesión`).

**Prueba manual local:** aprobada por Jorge: «Salir» lleva a `/entrar`; Atrás no muestra proyectos y lleva nuevamente a `/entrar`.

**Capturas locales; se reemplazarán por Vercel:**

- `capturas-a37/a37-salir-entrar.png` — página `/entrar` después de salir.
- `capturas-a37/a37-atras-sin-sesion.png` — resultado de Atrás tras salir, sin mostrar proyectos.

## Resultado manual y alcance de las evidencias

Jorge reportó como aprobados en local los diez casos: encabezado y cuota real, encabezado dentro de proyecto, ausencia en páginas públicas, salida, Atrás, teclado, Ajustes deshabilitado (estado anterior a la integración de A17), temas claro/oscuro y marcado de pantalla actual. Ese recorrido manual se hizo antes del ajuste final del texto de cuota; las capturas de `/proyectos` también conservan el rótulo anterior. El acceso habilitado a Ajustes se cubre en esta rama con pruebas automatizadas; no se afirma una prueba manual nueva.

**Pendiente:** el recorrido y todas las capturas son locales, con la API real configurada mediante `--env-file ../.env`. No se verificó en Vercel ni se cuenta todavía con capturas de la vista previa; las imágenes anteriores deberán reemplazarse por evidencia de Vercel antes de cerrar ese requisito.

## Hallazgo para el Sprint 6

- **Reportado por:** Francisco, en la reunión del 2026-10-23.
- **Qué pasa:** al salir y entrar con otra cuenta en el mismo navegador, la flecha «Atrás» muestra la página de la cuenta anterior.
- **Causa:** el manejo de `pageshow` en `MarcoSesion` redirige a `/entrar` si no hay sesión, pero no compara el usuario con el que se cargó la página contra el de la sesión actual.
- **Propuesta:** guardar el id de usuario con el que se cargó la página, compararlo con el de la sesión al restaurar desde bfcache y recargar si difieren; con prueba automatizada.
- **Estado:** pendiente, no corregido en el Sprint 5.

## Validación automatizada

Comandos ejecutados desde `web/`:

- `npm ci`: correcto; npm informó 5 vulnerabilidades en dependencias (3 críticas, 1 alta, 1 moderada). No se aplicaron cambios de dependencias.
- `npm run lint`: sin errores.
- `npm run build`: compilación correcta; 14 rutas.
- `npm test`: 12 archivos, 92 pruebas aprobadas.
- `npm run tokens`: generador ejecutado correctamente; no produjo cambios en `globals.css`.
- `npm run contraste`: 166 aprobados, 0 reprobados, 20 saltados.
