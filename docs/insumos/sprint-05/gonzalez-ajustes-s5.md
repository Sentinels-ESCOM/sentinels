# SP5-A17 · Ajustes: tema y proyecto ajeno sin controles

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `feat/plataforma/ajustes` · **Padre:** `c36959a` (develop, 23-oct)
- **Cierra:** H7 (el selector de tema solo existía en `/diseno`) y H6 (el proyecto de otra cuenta mostraba botones de
  carga)

| Sub | Estado | Evidencia |
|---|---|---|
| A17.1 | Hecha en código; capturas en Vercel (claro y oscuro) pendientes de la integración | Sección 1 |
| A17.2 | Hecha en código, con 4 pruebas nuevas; captura con dos cuentas en dos navegadores pendiente de la integración | Sección 2 |

## 1. `/ajustes` con el selector de tema (A17.1)

- **Archivo nuevo:** `web/src/app/ajustes/page.tsx`. Ofrece tres opciones como radios accesibles con teclado:
  Claro, Oscuro y Sistema.
- **La elección se conserva al recargar.** `setTheme(valor)` (`ajustes/page.tsx:73`) guarda el tema con
  next-themes en `localStorage` bajo la clave `sentinels-tema` (`components/sentinels/proveedor-tema.tsx:27`). Al
  recargar, el script previo al pintado de `ProveedorTema` lo aplica antes de mostrar la pantalla.
- **No hay desajuste de hidratación.** Antes de montar no se marca ninguna opción (`ajustes/page.tsx:29-32`), porque
  el servidor no conoce el tema guardado. Ya montada, la pantalla dice «Tema en uso: claro u oscuro (del sistema)».
- **La ruta exige sesión.** `/ajustes` se agregó al `matcher` del middleware (`web/src/middleware.ts:41`): sin sesión
  lleva a `/entrar`, igual que `/proyectos`.
- **Encabezado (A37, Jorge).** `navegacion-sesion.tsx` de la rama `feat/plataforma/encabezado` ya enlaza a `/ajustes`
  detrás de `AJUSTES_DISPONIBLE = false` («Activar cuando Diego integre SP5-A17»). Ese archivo todavía no está en
  `develop`, así que esta rama no lo toca. Cuando entren las dos, la constante se cambia a `true`.
- Solo usa tokens de `globals.css` (`border-marca`, `bg-superficie-suave`, `outline-foco`…) y componentes de
  `components/ui` y `components/sentinels`; no tiene colores a mano ni `dark:`.

## 2. Proyecto de otra cuenta sin controles (A17.2)

- **Cómo se decide.** La API responde 404 igual si el proyecto no existe o es de otra cuenta (`proyecto_propio`,
  `api/app/deps.py:11-19`, RN-05). `accesoDesdeError` (`web/src/lib/acceso-proyecto.ts`) traduce ese 404 a «ajeno». La
  API apagada o un 503 cuentan como «error», no como «ajeno».
- **Detalle del proyecto** (`web/src/app/proyectos/[id]/page.tsx`):
  - El acceso empieza en «verificando» (`[id]/page.tsx:57`). `GET /proyectos/{id}/archivos` sirve de comprobación
    (`[id]/page.tsx:64-78`).
  - Si el acceso no es «propio» (`[id]/page.tsx:224`), la pantalla no muestra pestañas de carga, contexto,
    «Aceptación de IA», «Ir al tablero» ni el id.
  - Con un proyecto ajeno muestra solo «Este proyecto no existe o no es tuyo.»
    (`components/sentinels/proyecto-no-disponible.tsx`) y «Volver a mis proyectos».
  - Con la API apagada muestra «No se pudo abrir el proyecto: <mensaje>» con «Reintentar» (`[id]/page.tsx:234-242`).
- **Tablero de análisis** (`web/src/app/proyectos/[id]/analisis/page.tsx`):
  - Un 404 que no sea «todavía no se ha analizado» pasa a «ajeno» (`analisis/page.tsx:75`) y la pantalla muestra solo
    el aviso (`analisis/page.tsx:117-121`).
  - «Analizar» aparece solo cuando la API ya confirmó el proyecto, con o sin análisis (`analisis/page.tsx:128` y
    `:147`). Ya no aparece mientras carga ni con un proyecto ajeno.
- **Pruebas** (`web/src/lib/acceso-proyecto.test.ts`, 4 casos con esperados escritos a mano): un 404 da «ajeno»; la API
  apagada no se confunde con un proyecto ajeno; un 503 conserva su mensaje; un valor que no es `Error` da un mensaje en
  español.
- **Prueba con dos cuentas (pendiente en Vercel).** Con la cuenta A en un navegador, crear un proyecto y copiar su
  dirección `/proyectos/<id>`. Con la cuenta B en otro navegador, o en una ventana privada (no en otra pestaña), abrir
  esa dirección y su `/analisis`. Esperado: solo el aviso, sin botones.
- **No cubre:** `/proyectos/[id]/contexto` (aceptación de IA), que ya muestra «Proyecto no encontrado o sin permisos»
  pero conserva sus botones. Esa pantalla está en cambio en A13 (Mauricio, `feat/plataforma/contexto-regreso`); se toca
  después de esa integración para no chocar.

## 3. Comprobaciones

| Comando | Resultado |
|---|---|
| `npm run lint` | 0 errores, 0 warnings |
| `npm run build` | Compila. Nueva ruta estática `/ajustes` de 5.21 kB. |
| `vitest run` (con Node 20 por `npx -p node@20`) | 4 archivos, **37 pruebas en verde**: antes eran 33, más 4 nuevas. Con el Node 18 de esta computadora vitest no arranca (`ERR_REQUIRE_ESM`). |
| `grep` de colores crudos (§8.5) | 0 líneas |
| `grep` de `dark:` (§8.5) | 0 líneas |

## 4. No incluye

Roles ni administración (Sprint 9).

## 5. Guion de la demo (martes)

En `/ajustes` de Vercel, elige «Oscuro», recarga y el tema se conserva. Con la cuenta B en otro navegador, abre la
dirección de un proyecto de A: aparece solo «Este proyecto no existe o no es tuyo», sin botones.
