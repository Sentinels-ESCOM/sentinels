# SP9-A20 · Editor: versiones del archivo y contador de cambios correcto — Luis Fernando Martínez González

Sprint 9 · LEEME v1.1 · código: PR #340 (`26119f1` A20.1, `fb3c346` A20.2), integrado en `develop` el **20-nov 16:12** (`9afaae7`, CI verde) · publicado en Vercel el 20-nov 16:13 · sin migración nueva (usa `archivos_versiones` del ADR-0013, SP8-A32).

## Subactividades

| Id | Se da por hecha cuando… | Evidencia |
|---|---|---|
| A20.1 | El contador de cambios sin guardar cuenta líneas cambiadas por diferencias, no por posición: dos líneas cambiadas dicen 2 (antes decía 13), con su prueba | `web/src/lib/editor.ts`, `web/src/lib/editor.test.ts`; capturas 1 y 2 |
| A20.2 | En el editor, la lista de versiones guardadas del archivo con su fecha; «Ver» abre una versión anterior en solo lectura y la compara con la actual | `api/app/rutas/editor.py`, `api/tests/test_editor.py`, `web/src/lib/editor-versiones.test.ts`; capturas 3 y 4 |
| A20.3 | Este documento con capturas en claro y oscuro | abajo |

**No incluye:** restaurar una versión anterior; editar entre varias personas.

## Pruebas

Corridas por el coordinador el 20-nov 16:11 sobre la unión de `develop` (`4ac6433`) con la rama del PR (el mismo árbol que quedó en `develop`, `9afaae7`), en el contenedor: web **vitest 431/431**, `tsc --noEmit` y lint sin errores · API **pytest 1157 passed, 5 skipped** (las 5 saltadas son las de siempre, que piden Docker o Supabase reales). La CI del PR también salió verde (API y Web).

## Cómo se probó en la web desplegada (https://sentinels-web-phi.vercel.app), 20-nov

Proyecto `martinez-biblioteca-copia`, archivo `biblioteca/prestamos.py` (105 líneas). Dos cambios: una línea **insertada** después de la 1 (que recorre todas las de abajo) y un comentario agregado al final de `DIAS_PRESTAMO = 14`. Con el contador anterior, que comparaba línea por línea en la misma posición, la inserción habría contado casi todo el archivo; ahora dice **2**. Se guardó como versión 2 y se abrió la versión 1 desde «Ver versiones».

En modo claro se repitieron dos cambios sin guardarlos y se descartaron con «Descartar cambios» (el archivo volvió a la versión 2).

**1 · Dos cambios en el editor** (barra en las líneas cambiadas y punto en el árbol y la pestaña)

| Oscuro (16:16) | Claro (16:18) |
|---|---|
| ![editor oscuro](evidencias-martinez/a20-oscuro-1-editor.jpg) | ![editor claro](evidencias-martinez/a20-claro-1-editor.jpg) |

**2 · El contador dice «2 líneas cambiadas sin guardar»**

| Oscuro | Claro |
|---|---|
| ![contador oscuro](evidencias-martinez/a20-oscuro-2-contador.jpg) | ![contador claro](evidencias-martinez/a20-claro-2-contador.jpg) |

**3 · «Ver versiones»: la vigente es la 2 y la versión 1 aparece con su fecha**

| Oscuro | Claro |
|---|---|
| ![versiones oscuro](evidencias-martinez/a20-oscuro-3-versiones.jpg) | ![versiones claro](evidencias-martinez/a20-claro-3-versiones.jpg) |

**4 · La versión 1 en solo lectura, comparada con la vigente: «2 líneas distintas de la versión vigente (2)»**

| Oscuro | Claro |
|---|---|
| ![versión 1 oscuro](evidencias-martinez/a20-oscuro-4-version1.jpg) | ![versión 1 claro](evidencias-martinez/a20-claro-4-version1.jpg) |

## Lo que se observó y no es parte de A20

- El área de código del editor se ve oscura también en modo claro (el resto de la página sí cambia). No se revisó si es una decisión del diseño.
- Al abrir la versión 1, el área de código tarda alrededor de un segundo en pintar el texto; antes se ve un recuadro vacío.

## Qué hice, con mis palabras

El contador de cambios del editor contaba mal: si insertabas una línea, marcaba como cambiadas todas las de abajo. Le encargué a Claude Code que comparara por diferencias y que el editor guardara y mostrara las versiones anteriores de cada archivo; revisé las pruebas, lo integré y lo publiqué. Después lo probé en la web: con una línea insertada y otra modificada el contador dice 2, la versión 2 queda guardada y la versión 1 se abre en solo lectura diciendo cuántas líneas cambian respecto a la actual.
