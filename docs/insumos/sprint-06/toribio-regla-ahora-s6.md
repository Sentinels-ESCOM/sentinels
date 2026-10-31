# Insumo SP6-A18 · «Probar una regla ahora» — pantalla

**Responsable:** Alma Jessica Toribio Segura (Plataforma)  
**Fecha:** Miércoles 28 de octubre de 2026, 21:10  
**Carga:** M (2 puntos)  
**Rama:** `feat/plataforma/regla-ahora`  
**Diseño de referencia:** Luis Fernando Martínez González (`design/pantallas/sp06/fuentes/Reglas-negocio.dc.html` y `Estados.dc.html`, `reglas-y-probar-regla.png`, `estados.png`)

---

## 1. Resumen de la actividad y cumplimiento

En respuesta a la solicitud de la profesora el 27 de octubre (*«¿qué pasa si quiero probar en ese momento una regla de negocio que a lo mejor no está considerada en ninguno de los archivos?»*), se implementa la sección interactiva **«Probar una regla ahora»** dentro de la pantalla de Reglas de negocio (`/proyectos/[id]/reglas`).

### 1.1 Cumplimiento de subactividades

| Sub | Requisito | Estado | Evidencia |
|---|---|:---:|---|
| **A18.1** | En «Reglas de negocio», campo «Probar una regla ahora» y resultado como en el diseño: cada coincidencia con `archivo:línea`, `razón` y marca `[IA]` con modelo; nada se suma al tablero | **Completo** | Componente [`probar-regla-ahora.tsx`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/components/sentinels/probar-regla-ahora.tsx) en [`/proyectos/[id]/reglas`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/app/proyectos/[id]/reglas/page.tsx). Cada coincidencia muestra su ubicación, razón y sello de procedencia sin persistir en el tablero. |
| **A18.2** | Sin aceptación (403), sin cuota (429), con API apagada / fallo de red o sin coincidencias (0), mostrar el mensaje del diseño tal cual (no una lista vacía muda) | **Completo** | Implementación de los 5 estados en [`reglas-probar.ts`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/lib/reglas-probar.ts) y [`probar-regla-ahora.tsx`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/components/sentinels/probar-regla-ahora.tsx) con textos literales de `Estados.dc.html` y botones de acción («Revisar y aceptar», «Reintentar»). |
| **A18.3** | `toribio-regla-ahora-s6.md` con verificación, salida limpia de compilación y pruebas automatizadas | **Completo** | Documento actual con 108 pruebas en verde y `next build` exitoso. |

---

## 2. Archivos entregados

1. **[`web/src/lib/reglas-probar.ts`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/lib/reglas-probar.ts):**
   - Cliente tipado para `POST /proyectos/{id}/reglas/probar`.
   - Validación local de longitud (hasta 300 caracteres, no vacía).
   - Mapeo fiel de códigos HTTP (200, 401, 403, 404, 422, 429, 503) y fallos de conexión hacia la especificación de estados.
   - Formateador de tokens con separadores de miles para México.

2. **[`web/src/lib/reglas-probar.test.ts`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/lib/reglas-probar.test.ts):**
   - 12 pruebas unitarias automatizadas con Vitest cubriendo validaciones de entrada, respuestas exitosas, respuestas sin coincidencias y cada uno de los códigos de error.

3. **[`web/src/components/sentinels/probar-regla-ahora.tsx`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/components/sentinels/probar-regla-ahora.tsx):**
   - Componente React cliente (`"use client"`).
   - Estilo fiel al lienzo: contenedor con borde discontinuo ambar (`border border-dashed border-aviso bg-superficie rounded-xl p-5`).
   - Firma del sistema: `[IA]` mono, título h2 `Probar una regla ahora`.
   - Textarea con contador dinámico en vivo en números tabulares (`71 / 300`).
   - Indicador de consultas diarias (`Usa 1 de tus n consultas de hoy.`).
   - Despliegue de resultados con encabezado de total de lugares, distintivo `sin validar` mediante `BadgeIa`, modelo y tokens consumidos.
   - Aclaración obligatoria visible: *«Escribe una regla que no esté en tu contexto y la IA revisa el proyecto contra ella. Lo que encuentre es una sugerencia: no se guarda como hallazgo ni cambia los conteos del tablero.»*
   - Tarjetas de estado con acciones para reintentar o ir a aceptar el consentimiento de IA.

4. **[`web/src/components/sentinels/probar-regla-ahora.test.tsx`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/components/sentinels/probar-regla-ahora.test.tsx):**
   - 4 pruebas automatizadas con `renderToStaticMarkup` que comprueban la presencia de etiquetas semánticas, accesibilidad (`aria-labelledby="t-probar"`), estado deshabilitado inicial y cero colores hex manuales ni clases `dark:`.

5. **[`web/src/app/proyectos/[id]/reglas/page.tsx`](file:///C:/Users/Jessica%20Toribio/Documents/GitHub/sentinels/web/src/app/proyectos/[id]/reglas/page.tsx):**
   - Página Next.js en la ruta `/proyectos/[id]/reglas`.
   - Incorpora miga de pan dinámica de regreso (`← Nombre de proyecto`), encabezado de Reglas de negocio, botón de «Editar contexto» hacia `/contexto` y la sección de prueba de regla ahora.
   - No interfiere con las tareas de compañeros de equipo; queda lista para que Diego incorpore el listado de reglas extraídas del contexto (SP6-A21) en la misma pantalla.

---

## 3. Evidencia de pruebas automatizadas

### 3.1 Suite de pruebas Vitest (`web/`)

```text
 RUN  v3.2.7 C:/Users/Jessica Toribio/Documents/GitHub/sentinels/web

 ✓ src/lib/tipos-problema.test.ts (6 tests) 33ms
 ✓ src/lib/supabase/cerrar-sesion.test.ts (2 tests) 11ms
 ✓ src/lib/explicaciones.test.ts (11 tests) 30ms
 ✓ src/lib/navegacion.test.ts (11 tests) 10ms
 ✓ src/lib/reglas-probar.test.ts (12 tests) 80ms
 ✓ src/lib/correccion.test.ts (15 tests) 39ms
 ✓ src/lib/api.test.ts (8 tests) 23ms
 ✓ src/lib/cuota-ia.test.ts (6 tests) 13ms
 ✓ src/components/sentinels/navegacion-sesion.test.tsx (3 tests) 44ms
 ✓ src/lib/errores-auth.test.ts (15 tests) 10ms
 ✓ src/lib/acceso-proyecto.test.ts (4 tests) 6ms
 ✓ src/lib/github.test.ts (10 tests) 10ms
 ✓ src/components/sentinels/probar-regla-ahora.test.tsx (4 tests) 30ms
 ✓ src/components/sentinels/barra.test.tsx (1 test) 32ms

 Test Files  14 passed (14)
      Tests  108 passed (108)
   Start at  21:12:46
   Duration  2.48s
```

### 3.2 Compilación de producción Next.js (`npm run build`)

```text
   ▲ Next.js 15.5.27

   Creating an optimized production build ...
 ✓ Compiled successfully in 41s
   Linting and checking validity of types ...
   Collecting page data ...
 ✓ Generating static pages (14/14)
   Finalizing page optimization ...
   Collecting build traces ...

Route (app)                                 Size  First Load JS
┌ ○ /                                      162 B         106 kB
├ ○ /_not-found                            995 B         104 kB
├ ○ /ajustes                             4.86 kB         120 kB
├ ƒ /auth/callback                         122 B         103 kB
├ ○ /diseno                                47 kB         217 kB
├ ƒ /entrar                                139 B         193 kB
├ ○ /github/callback                     3.17 kB         188 kB
├ ƒ /nueva-contrasena                      175 B         193 kB
├ ○ /proyectos                           6.64 kB         209 kB
├ ƒ /proyectos/[id]                      9.04 kB         197 kB
├ ƒ /proyectos/[id]/analisis             12.6 kB         198 kB
├ ƒ /proyectos/[id]/contexto             9.17 kB         194 kB
├ ƒ /proyectos/[id]/reglas               7.22 kB         192 kB
├ ○ /recuperar                             175 B         193 kB
└ ○ /registro                              139 B         193 kB
+ First Load JS shared by all             103 kB

○  (Static)   prerendered as static content
ƒ  (Dynamic)  server-rendered on demand
```

---

## 4. Guía para capturas en Vercel tras despliegue

Una vez que Luis despliegue en Vercel el sábado 31 a las 22:00, se capturarán las 4 evidencias requeridas:
- Capturas **completas**, **sin editar**, **sin recortar** y **con la barra de direcciones del navegador visible**:
  1. `/proyectos/[id]/reglas` con una regla que produce coincidencias (modo claro).
  2. `/proyectos/[id]/reglas` con una regla que produce coincidencias (modo oscuro).
  3. `/proyectos/[id]/reglas` con una regla sin coincidencias (`Sin coincidencias`, modo claro).
  4. `/proyectos/[id]/reglas` con una regla sin coincidencias (modo oscuro).
