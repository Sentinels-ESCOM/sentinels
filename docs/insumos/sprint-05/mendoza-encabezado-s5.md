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

**Qué se hizo:** «Proyectos» es un enlace con foco visible y `aria-current="page"` en sus rutas. «Ajustes» queda como elemento deshabilitado, sin `href` ni foco de teclado, con `aria-disabled="true"` y el texto auxiliar «Disponible próximamente». La única bandera `AJUSTES_DISPONIBLE` se activa cuando Diego integre A17. No se creó la pantalla de Ajustes.

**Archivos:** `web/src/components/sentinels/barra.tsx`, `web/src/components/sentinels/marco-sesion.tsx`, `web/src/components/sentinels/navegacion-sesion.tsx`, `web/src/components/sentinels/navegacion-sesion.test.tsx`.

**Commits:** `fb87769` (`feat(web): agrega navegación de sesión`).

**Prueba manual local:** aprobada por Jorge: navegación por teclado, Ajustes deshabilitado y pantalla actual marcada.

**Automatización:** pruebas de navegación aprobadas.

**Captura local; se reemplazará por Vercel:**

- `capturas-a37/a37-ajustes-deshabilitado.png` — Ajustes deshabilitado y sin destino navegable.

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

Jorge reportó como aprobados en local los diez casos: encabezado y cuota real, encabezado dentro de proyecto, ausencia en páginas públicas, salida, Atrás, teclado, Ajustes deshabilitado, temas claro/oscuro y marcado de pantalla actual. Ese recorrido manual se hizo antes del ajuste final del texto de cuota; las capturas de `/proyectos` también conservan el rótulo anterior.

**Pendiente:** el recorrido y todas las capturas son locales, con la API real configurada mediante `--env-file ../.env`. No se verificó en Vercel ni se cuenta todavía con capturas de la vista previa; las imágenes anteriores deberán reemplazarse por evidencia de Vercel antes de cerrar ese requisito.

## Hallazgo para el Sprint 6

- **Reportado por:** Francisco, en la reunión del 2026-10-23.
- **Qué pasa:** al salir y entrar con otra cuenta en el mismo navegador, la flecha «Atrás» muestra la página de la cuenta anterior.
- **Causa:** el manejo de `pageshow` en `MarcoSesion` redirige a `/entrar` si no hay sesión, pero no compara el usuario con el que se cargó la página contra el de la sesión actual.
- **Propuesta:** guardar el id de usuario con el que se cargó la página, compararlo con el de la sesión al restaurar desde bfcache y recargar si difieren; con prueba automatizada.
- **Estado:** pendiente, no corregido en el Sprint 5.

## Validación automatizada

Comandos ejecutados desde `web/`:

- `npm ci`: correcto; npm informó 10 vulnerabilidades en dependencias (2 críticas, 6 altas, 2 moderadas). No se aplicaron cambios de dependencias.
- `npm run lint`: sin errores.
- `npm run build`: compilación correcta; 12 rutas.
- `npm test`: 7 archivos, 44 pruebas aprobadas.
- `npm run tokens`: generador ejecutado; `globals.css` quedó sin diferencias.
- `npm run contraste`: 166 aprobados, 0 reprobados, 20 saltados.
