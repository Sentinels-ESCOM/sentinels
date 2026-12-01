# SP8-A32 · Editor de código dentro de cada proyecto — Luis Fernando Martínez González

Sprint 8 · v1.1 del LEEME · diseño en `design/pantallas/sp08/` §10 · código: PR #313 (API, `b9bda94`) y #314 (web, `37742a7`), integrados en `develop` el 11-nov (CI verde) · ADR-0013.

## Subactividades

| Id | Se da por hecha cuando… | Evidencia |
|---|---|---|
| A32.1 | La API lee un archivo y guarda una versión nueva sin perder la anterior, con los límites de un archivo subido; otra cuenta no puede leer ni guardar (dos cuentas); el código nunca se ejecuta en la API | `api/app/rutas/editor.py`, `api/tests/test_editor.py`; `supabase/tests/sp8_a32_versiones_codigo.sql` (negativas con dos cuentas, corridas por el coordinador en PostgreSQL 16.15) |
| A32.2 | Editor del diseño: árbol, números de línea, resaltado, marcas en el margen, cambios sin guardar, «Descartar», «Guardar versión» y aviso al salir; con sus pruebas | `web/src/app/proyectos/[id]/codigo/page.tsx`, `web/src/lib/editor.test.ts`; capturas 1–5 |
| A32.3 | «Guardar y analizar» y los hallazgos cambian, en la web desplegada | capturas 6 y 7 |
| A32.4 | Este documento con capturas, pruebas y migración | abajo |

## Migración
`supabase/migrations/20261111200000_sp8_a32_versiones_codigo.sql` — aplicada en Supabase `Sentinels-pruebas` el **11-nov-2026 16:05** (SQL Editor); md5 `5b5ca3ee0e4de94a6654e66448b9188a`, igual al archivo integrado. Foto antes/después: proyectos 50 → 50, archivos 524 → 524, `archivos_versiones` nueva con RLS y 0 filas, `authenticated` sin DELETE, `anon` sin acceso.

## Capturas en la web desplegada (https://sentinels-web-phi.vercel.app), 11-nov

**1 · Editor (1366 px)** — diseño: `../../../design/pantallas/sp08/imagenes/editor.png`

| Claro | Oscuro |
|---|---|
| ![editor claro](evidencias-martinez/a32-editor-claro.png) | ![editor oscuro](evidencias-martinez/a32-editor-oscuro.png) |

**2 · Cambios sin guardar** (barra en las líneas, punto en el árbol y la pestaña, «N líneas cambiadas sin guardar»)

![cambios](evidencias-martinez/a32-cambios-sin-guardar.png)

**3 · Versión guardada y «Ver versiones»**

![versiones](evidencias-martinez/a32-versiones.png)

**4 · Otra pestaña guardó antes (409), lo escrito sigue ahí**

![409](evidencias-martinez/a32-409.png)

**5 · Aviso al salir con cambios**

![salir](evidencias-martinez/a32-salir-con-cambios.png)

**6 y 7 · Guardar y analizar: antes y después** (se corrige la línea marcada y la marca desaparece)

| Antes | Después |
|---|---|
| ![antes](evidencias-martinez/a32-analizar-antes.png) | ![después](evidencias-martinez/a32-analizar-despues.png) |

**8 · Teléfono (390 px)** — encabezado y botones; código abierto; un cambio sin guardar (punto en el archivo y en la pestaña)

| Encabezado | Código | Cambio sin guardar |
|---|---|---|
| ![teléfono encabezado](evidencias-martinez/a32-telefono-encabezado.png) | ![teléfono código](evidencias-martinez/a32-telefono.png) | ![teléfono cambio](evidencias-martinez/a32-telefono-cambios.png) |

**Quién tomó cada captura:** 1–4 y 6–7 las tomó el coordinador en el Chrome de Luis con la cuenta del equipo, 11-nov 17:44–17:47, a 1366 px.
- La 8 la tomó el coordinador el 16-nov en Vercel con la cuenta del equipo, en un marco de 390 px; el cambio de prueba se descartó sin guardar. La 5 es el diálogo del navegador (`window.confirm`): la toma Luis.
- La captura 1 es del proyecto «Aceptación S6 · reservas» (solo lectura, sin guardar).
- Las capturas 2–4 y 6–7 son del proyecto de prueba «Prueba SP06». En `recetas.py` se cambió la línea 15 de `random.choice` a `secrets.token_hex(8)` y se agregó `import secrets`. Con «Guardar y analizar» se creó la versión 2 y el hallazgo alto `random-para-token` desapareció (de 2 a 1 en ese archivo).
- Para el 409, una segunda pestaña guardó la versión 3; la primera, que seguía en la versión 2, recibió el aviso y conservó lo escrito, y después se descartó.

Las capturas 5 y 8 las toma Luis. La 5 abre un cuadro del navegador que la herramienta del coordinador no puede cerrar; la 8 pide el modo teléfono.

**Observado al capturar:** el contador de cambios cuenta como cambiadas las líneas que solo se desplazaron. Dos cambios reales (una línea nueva y una editada) dieron «13 líneas cambiadas sin guardar» y la barra marcó de la línea 4 a la 16. Queda para el Sprint 9: comparar por diferencias, no por posición.

## Pruebas
API: 1062 pasan, 3 saltadas (sin Docker), medido por el coordinador en Python 3.12.3 (11-nov). Web: 328 pruebas al cerrar P5 (reportado por Code). Pruebas SQL de la migración: corren sin errores en PostgreSQL 16.15 con Supabase simulado (coordinador).

## Lo que no incluye
El análisis no guarda todavía con qué versión del código se corrió (Sprint 9); el editor no crea ni borra archivos.
