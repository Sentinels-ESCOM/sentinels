# SP5-A27 · Lista de proyectos: búsqueda y último análisis

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `feat/plataforma/lista-proyectos` · **Padre:** `c36959a` (develop, 23-oct)
- **Arrastre de:** SP4-A12.2 y SP4-A12.3
- **Archivo modificado:** `web/src/app/proyectos/page.tsx`

| Sub | Estado | Evidencia |
|---|---|---|
| A27.1 | Hecha | Este documento, sección 1 |
| A27.2 | Hecha en código; captura en Vercel pendiente de la integración | Sección 2 |
| A27.3 | Hecha en código; capturas en Vercel pendientes de la integración | Sección 3 |

Las citas de archivo y línea de la sección 1 corresponden al padre `c36959a`, salvo las de
`web/src/app/proyectos/page.tsx`, que corresponden a esta rama.

## 1. Arrastre (A27.1): cómo funcionan hoy las pantallas de proyectos

### 1.1 Cómo la lista lee los proyectos

1. **La pantalla pide la lista al montarse.** En `web/src/app/proyectos/page.tsx:108-110`, un `useEffect` llama a
   `cargarProyectos` (`page.tsx:86`). Esa función hace `apiJson('/proyectos')` (`page.tsx:90`) y acepta dos formas de
   respuesta: `{proyectos: [...]}`, que es la del contrato, o un arreglo plano.
2. **Cada petición lleva la sesión del usuario.** `apiJson` (`web/src/lib/api.ts:91`) llama a `apiFetch`
   (`api.ts:20`), que obtiene la sesión de Supabase (`api.ts:33`) y agrega `Authorization: Bearer <token>`
   (`api.ts:13`). Sin sesión lanza un error y no inventa datos. Un fallo de red se convierte en el mensaje en español
   «No se pudo conectar con la API…», y un estado que no sea 2xx se convierte en `ErrorApi` con el `detail` del
   servidor y su código (`api.ts:75`).
3. **La API responde solo con lo del usuario.** `GET /proyectos` (`api/app/rutas/proyectos.py:30-39`) llama a
   `supabase.listar_proyectos(sesion.token)` (`api/app/supabase.py:92-98`). Esa función consulta `/rest/v1/proyectos`
   con el token del usuario, no con `service_role`. Por eso la RLS de Supabase solo devuelve sus filas (RN-05). Las
   filas salen ordenadas de la más reciente a la más antigua y pasan por `Proyecto.desde_fila`
   (`api/app/modelos.py:22`), que no expone `owner_id`. Si Supabase falla, la API responde 503 con un mensaje en
   español (`proyectos.py:37-38`).
4. **Con la API apagada no se ven datos falsos.** El `catch` de `cargarProyectos` vacía la lista y guarda el mensaje
   (`page.tsx:99-102`). La pantalla lo muestra en un `Alert` con «Reintentar».

### 1.2 Cómo el detalle lee el contexto guardado

1. **El id sale de la URL.** `web/src/app/proyectos/[id]/page.tsx:38-39` lee `params.id` con `useParams`.
2. **Al montarse pide archivos y contexto.** El `useEffect` de `[id]/page.tsx:89-91` llama a `cargarArchivos` y a
   `cargarContexto`. `cargarContexto` (`[id]/page.tsx:75-86`) hace `apiJson('/proyectos/{id}/contexto')` y pone en el
   cuadro de texto `data.texto`, o `data.contexto` si la respuesta trae ese nombre.
3. **La API comprueba primero que el proyecto sea del usuario.** `GET /proyectos/{id}/contexto`
   (`api/app/rutas/contexto.py:18-28`) depende de `proyecto_propio` (`api/app/deps.py:11-19`). Si el proyecto no
   existe o es de otra cuenta, responde 404 «Proyecto no encontrado.» (RN-05).
4. **Lee la fila del contexto con el token del usuario.** `supabase.leer_contexto` (`api/app/supabase.py:223-236`)
   consulta `/rest/v1/contextos` filtrando por `proyecto_id` y selecciona `texto` y `updated_at`.
5. **Un proyecto sin contexto funciona igual (RN-08).** Si no hay fila, la API devuelve `{texto: "", actualizado_en:
   null}` con 200, no 404 (`contexto.py:26-27`). El comentario de `[id]/page.tsx:84` («la API devuelve 404») describe
   un caso que hoy solo ocurre con un proyecto ajeno o inexistente. Ese comportamiento lo atiende A17.2.
6. **El contexto se guarda con `PUT`** en el mismo recurso (`[id]/page.tsx:197-199`) con el cuerpo `{texto}`.

## 2. Búsqueda por nombre (A27.2, mockup 1)

- El campo «Buscar proyecto» (`page.tsx:203-213`) filtra la lista ya cargada, sin otra llamada a la API.
- La comparación ignora mayúsculas y acentos con `normalizar` (`page.tsx:38-39`), así que «analisis» encuentra
  «Análisis». El filtro está en `proyectosFiltrados` (`page.tsx:139-141`).
- Mientras se busca, la pantalla muestra «n de m proyectos». Si nada coincide, muestra «Ningún proyecto coincide con
  «…».» con el botón «Limpiar búsqueda».
- **Captura pendiente:** la búsqueda en Vercel con la dirección visible, después de la integración.

## 3. Último análisis en cada tarjeta (A27.3, mockup 1)

- Después de leer la lista, `cargarUltimos` (`page.tsx:78-84`) pide `GET /proyectos/{id}/analisis/ultimo`
  (`api/app/rutas/analisis.py:106-116`) para cada proyecto. Las peticiones son independientes: si una falla, las demás
  tarjetas se muestran igual.
- `leerUltimoAnalisis` (`page.tsx:48-62`) traduce la respuesta a uno de cuatro estados. La lista solo contiene
  proyectos propios, así que un 404 en esta ruta significa «sin análisis» (`page.tsx:54-55`).

| Estado | Lo que muestra la tarjeta | Botón |
|---|---|---|
| Con análisis | «Último análisis: <fecha> · n hallazgos» (`creado_en` y `total` de la API) | «Ver reporte» → `/proyectos/{id}/analisis` |
| Sin análisis (404) | «Sin análisis» | «Analizar» → `/proyectos/{id}/analisis`, donde está el botón que lanza `POST /analisis` |
| API apagada u otro error | «No se pudo leer el último análisis: <mensaje de la API>» en color de error | Ninguno; nunca se muestra un conteo inventado |
| Mientras llega | «Consultando el último análisis…» | Ninguno |

- «Cargar código / Configurar» se conserva en todas las tarjetas como botón secundario. Borrar sigue igual.
- **Capturas pendientes en Vercel:** una tarjeta con análisis, una sin análisis y la lista con la API apagada.

## 4. Comprobaciones

| Comando | Resultado |
|---|---|
| `npm run lint` | 0 errores, 0 warnings. El primer intento marcó `react-hooks/exhaustive-deps`; se corrigió con `useCallback`. |
| `npm run build` | Compila. `/proyectos` pesa 17.2 kB (245 kB de primera carga). |
| `grep` de colores crudos (§8.5) | 0 líneas |
| `grep` de `dark:` (§8.5) | 0 líneas |
| `npm test` (vitest) | **No se pudo ejecutar** en esta computadora: Node 18.20.8 no carga `vite` como ESM (`ERR_REQUIRE_ESM` al leer `vitest.config.ts`). No depende de este cambio; la CI corre con su propio Node. |

## 5. No incluye

- Borrar proyectos, que ya existe (`BotonBorrarProyecto`).
- Búsqueda en el servidor o paginación: la lista completa ya llega en una sola respuesta.

## 6. Guion de la demo (martes)

En `/proyectos` de Vercel, escribe parte de un nombre sin acento y la lista se filtra. Una tarjeta analizada muestra la
fecha, el conteo y «Ver reporte»; una sin analizar muestra «Sin análisis» y «Analizar», que lleva al análisis.
