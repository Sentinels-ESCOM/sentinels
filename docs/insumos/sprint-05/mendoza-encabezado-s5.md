# SP5-A37 · Encabezado de sesión, menú y cuota

Responsable: Jorge Samuel Mendoza Domínguez (Yorch) · Subequipo: Plataforma
Rama: `feat/plataforma/encabezado`

## A37.1 · Encabezado e identidad de sesión

El layout raíz monta `MarcoSesion`, que muestra `Barra` en las rutas con sesión de proyectos y ajustes. El encabezado reutiliza el componente y el selector de tema existentes, muestra el correo de Supabase y permite cerrar sesión con `signOut`, redirigiendo a `/entrar`. Se retiró la barra duplicada de la pantalla de contexto.

Commits: `80b6443`.

Verificación: `npm run lint` sin errores; prueba de encabezado y cierre de sesión: 3 pruebas aprobadas. Verificación completa posterior: `npm ci`, lint, build de 12 rutas, 36 pruebas aprobadas, tokens generados sin diferencias y contraste con 166 aprobados y 0 reprobados.

Captura pendiente: encabezado con sesión, correo de prueba oculto y menú en modo claro en Vercel.

Captura pendiente: encabezado con sesión, correo de prueba oculto y menú en modo oscuro en Vercel.

## A37.2 · Navegación entre Proyectos y Ajustes

La navegación principal marca Proyectos con `aria-current="page"` en sus rutas. El enlace tiene foco visible con el token de foco de la barra. Ajustes se muestra temporalmente deshabilitado: `aria-disabled="true"`, sin `href` ni foco de teclado, con el título «Disponible próximamente». La única bandera `AJUSTES_DISPONIBLE` se activa cuando Diego integre SP5-A17. No se creó la pantalla.

Commits: `fb87769`.

Verificación: pruebas de navegación y encabezado: 5 pruebas aprobadas; `npm run lint` sin errores.

Captura pendiente: navegación con Ajustes deshabilitado y Proyectos activo en modo claro en Vercel.

Captura pendiente: navegación con Ajustes deshabilitado y Proyectos activo en modo oscuro en Vercel.

## A37.3 · Consultas de IA disponibles

La web consulta `GET /cuota` mediante `apiJson` y espera `usadas`, `limite` y `restantes` como enteros no negativos. Valida además que `usadas + restantes = limite`, conforme a la respuesta del endpoint. Un 401, error de red, error del API o respuesta inválida muestra «No se pudo leer la cuota de IA», sin inventar cifras. `restantes = 0` es una respuesta válida y se muestra como cuota agotada.

`GET /cuota` quedó integrado en `develop` y devuelve `{usadas, limite, restantes}`; responde 401 sin sesión y 503 cuando Supabase falla. Se actualizó esta rama con `origin/develop` mediante merge, sin conflictos.

Commits: `416d755`; integración de A09 desde `origin/develop`.

Verificación: pruebas específicas de cuota: 5 aprobadas para respuesta válida, 401, cuota agotada, API caída y respuesta inválida/inconsistente.

Captura pendiente: error explícito de cuota sin datos simulados en modo claro en Vercel.

Captura pendiente: error explícito de cuota sin datos simulados en modo oscuro en Vercel.

## A37.4 · Cierre de sesión y navegación atrás

El middleware de `/proyectos/:path*` establece `Cache-Control: private, no-store, max-age=0` tanto en respuestas autenticadas como en redirecciones. Si una página se restaura desde bfcache, `MarcoSesion` vuelve a consultar la sesión; si está ausente o no puede verificarse, navega a `/entrar`. El middleware existente también redirige a `/entrar` en una solicitud de proyecto sin usuario.

Commits: `2073729`.

Verificación automatizada: build y lint correctos; suite completa de `web/` con 43 pruebas aprobadas.

Captura pendiente: tras cerrar sesión y usar Atrás, Vercel redirige a `/entrar` en modo claro, sin mostrar proyectos.

Captura pendiente: tras cerrar sesión y usar Atrás, Vercel redirige a `/entrar` en modo oscuro, sin mostrar proyectos.

## Validación completa

Comandos ejecutados desde `web/`:

- `npm ci`: terminó correctamente; npm informó 10 vulnerabilidades de auditoría (2 críticas, 6 altas y 2 moderadas). No se aplicaron cambios de dependencias.
- `npm run lint`: sin errores.
- `npm run build`: correcto; 12 rutas generadas.
- `npm test`: 7 archivos, 43 pruebas aprobadas.
- `npm run tokens`: generó `globals.css` sin diferencias.
- `npm run contraste`: 166 aprobados, 0 reprobados, 20 saltados.

Pendiente de comprobación manual y capturas en Vercel: recorrido con y sin sesión, cierre de sesión, Atrás, teclado y ambos temas. A37.4 no se cierra hasta confirmar ese recorrido.
