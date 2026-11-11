# ADR-0013 — Versiones del código editado en Sentinels

- **Estado:** propuesta (pasa a aceptada al integrarse tras la auditoría de S033-P4)
- **Fecha:** 2026-11-11 · **Decide:** Luis Fernando Martínez González (SP8-A32, diseño del 11-nov) · **Consultado:** no consta · **Informado:** Plataforma (la pantalla del editor es S033-P5), Alma Jessica Toribio Segura (contrato v0.8: rutas nuevas), equipo Sentinels

## Contexto y problema
SP8-A32 pide editar el código del proyecto dentro de Sentinels (`design/pantallas/sp08/README.md` §10): guardar crea una
**versión nueva** y la anterior se conserva; «Guardar y analizar» vuelve a analizar lo guardado. Hasta hoy el código vive en
`public.archivos(contenido text)` sin versión ni hash, y cada carga (zip, pegado, GitHub) **reemplaza** todo
(`archivos.py:guardar_archivos`). Fuerzas en juego: el código del usuario es dato y nunca se ejecuta en la API (§5.1); dos
pestañas, o una pestaña y una carga, pueden escribir a la vez y la segunda no debe pisar en silencio a la primera; la RLS de
dueño tiene que seguir decidiendo quién ve y quién escribe; el plan Free de Supabase no se debe llenar sin control.

## Opciones consideradas
1. **Sin versiones**: el editor sobrescribe `archivos`. Simple, pero contradice el diseño («la anterior se conserva») y pierde
   trabajo cuando dos pestañas guardan.
2. **Copia completa del proyecto en cada guardado** (todas las rutas). Fácil de restaurar, pero multiplica el espacio por el
   número de archivos en cada guardado.
3. **Copia solo del archivo que cambia** en `archivos_versiones`, más un número de versión del proyecto que sirve de candado
   optimista, todo dentro de una función de la base.
4. **Storage de Supabase** con un objeto por versión. Mueve el código a otro servicio y otra política de acceso; no existe hoy.

## Decisión
Elegimos **la opción 3**, porque conserva lo anterior con el menor espacio y deja la concurrencia en la base, donde la RLS ya
manda. En detalle:
- `proyectos.version_codigo` (1 por omisión) es la versión vigente. El editor guarda diciendo qué versión editó.
- `public.guardar_archivo_editor(proyecto, ruta, contenido, líneas, versión esperada)` (security invoker, `search_path = ''`)
  bloquea la fila del proyecto (`for update`), devuelve **PT409** si la versión cambió, copia la fila actual de `archivos` a
  `archivos_versiones` con la versión vigente, actualiza `archivos` y sube la versión, en una transacción. Solo archivos que ya
  existen (**PT404** si no): el editor no crea archivos en este sprint.
- Las tres cargas siguen reemplazando todo; antes de hacerlo llaman a `registrar_carga_codigo`, que guarda `proyectos.origen`
  (nombre del .zip, owner/repo, nombre pegado) y sube la versión **si ya había código**, para que un editor abierto con la
  versión anterior reciba 409 en lugar de pisar lo cargado. Las cargas **no** copian a `archivos_versiones`.
- `archivos_versiones` tiene RLS de dueño (select, insert y update con el proyecto propio) y **sin delete** para
  `authenticated`: el historial no se borra a mano; se va en cascada con el proyecto.
- La API (`api/app/rutas/editor.py`) aplica los límites del pegado (200 KB, sin `\x00`, solo `.py`) y solo mide el texto.

## Consecuencias
- Bueno: guardar nunca pierde lo anterior; dos pestañas no se pisan (la segunda recibe 409 con mensaje propio); un usuario no
  puede leer ni escribir en el proyecto de otro (RLS en las dos funciones y en la tabla).
- Malo: el historial crece sin tope (una copia por guardado). Si el plan Free se acerca a su límite, hará falta podar versiones
  viejas con una regla explícita (no se hace en este sprint).
- Malo: `proyectos` concede `update` en todas sus columnas al dueño (migración de SP2-A05), así que el dueño puede cambiar su
  propio `version_codigo` u `origen` por la Data API. Solo se afecta a sí mismo; la copia en conflicto se conserva (`on conflict
  do nothing`).
- Neutro: la primera carga de un proyecto es la versión 1; cada carga posterior y cada guardado suben uno.
- Orden de despliegue: la migración `20261111200000_sp8_a32_versiones_codigo.sql` **antes** de integrar la API.

## Comprobación
- API (`cd api && python -m pytest -q`): `tests/test_editor.py` —
  `test_guardar_sube_la_version_y_la_anterior_queda_en_archivos_versiones`, `test_version_vieja_da_409_y_nada_cambia`,
  `test_422_y_nada_cambia` (4 casos), `test_negativa_beto_no_lee_ni_guarda_en_el_proyecto_de_ana_y_no_cambia_ninguna_fila`,
  `test_el_analisis_despues_de_guardar_lee_el_contenido_nuevo`, `test_el_pegado_guarda_el_origen_y_solo_sube_la_version_si_ya_habia_codigo`,
  `test_editor_py_no_importa_ni_ejecuta_el_contenido` (con su control positivo).
- Base: `supabase/tests/sp8_a32_versiones_codigo.sql` (dos usuarios, `begin … rollback`; la corre el auditor).

## Evidencia
Inspección del código y de la base: reporte S033-P1 §2 (11-nov). Suite de la API en la laptop de Luis, 11-nov, Python 3.11.9:
antes de S033-P4, 1032 pasan y 3 saltadas (Docker); después, **1062 pasan, 3 saltadas (las mismas), 0 fallan**; las
pruebas nuevas fallaron antes del cambio (28 fallan y 2 errores en `test_editor.py`; la que pasó es el control positivo del grep). La prueba de la base **no
se ha corrido** (no hay Postgres en la laptop): solo se validó su sintaxis con libpg_query (pglast 8.7), con control rojo.
