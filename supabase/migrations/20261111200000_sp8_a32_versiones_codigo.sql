-- S033-P4 · SP8-A32.1 · ADR-0013: versiones del código editado en Sentinels.
--
-- Qué agrega:
--   * proyectos.version_codigo (integer, 1 por omisión): la versión vigente del código del proyecto.
--     La sube cada guardado desde el editor y cada carga (zip, pegado, GitHub) que reemplaza código
--     que ya existía. Sirve también de candado optimista: el editor guarda diciendo qué versión
--     editó y, si otra pestaña guardó antes, el guardado se rechaza (PT409) sin pisar nada.
--   * proyectos.origen (text, nulo): de dónde vino el código — el nombre del .zip, owner/repo de
--     GitHub o el nombre del archivo pegado. GET /inicio lo devuelve (hallazgo H5 de la auditoría P3).
--   * public.archivos_versiones: la COPIA de lo que había antes de cada guardado desde el editor.
--     Nunca se borra a mano (sin delete para authenticated); se va en cascada con el proyecto.
--   * public.guardar_archivo_editor(...): bloquea el proyecto, compara la versión, copia la fila
--     actual de archivos a archivos_versiones, actualiza archivos y sube la versión, en UNA
--     transacción (la de la llamada RPC). Solo archivos que ya existen: el editor no crea archivos.
--   * public.registrar_carga_codigo(...): lo que llaman las tres cargas antes de reemplazar el
--     código: guarda el origen y sube la versión si el proyecto ya tenía archivos.
--
-- Todo es security invoker con set search_path = '': corre con el token y la RLS del usuario (la
-- API nunca usa service_role). Un proyecto ajeno no se ve (RLS), así que para B el de A «no existe»
-- (PT404) y no cambia ninguna fila.
--
-- §5.1: el contenido es texto. Nada aquí lo interpreta: se copia y se guarda tal cual.
--
-- Depende de 20261003201138_sp2_a05_proyectos_rls.sql (proyectos) y 20261010120000_sp3_a01_archivos_rls.sql
-- (archivos). No cambia las políticas de esas dos tablas.
-- Idempotente y tolerante: se puede correr dos veces seguidas y deja el mismo estado.
-- ORDEN DE DESPLIEGUE: esta migración ANTES de integrar la API de S033-P4 (Render despliega al
-- integrar a develop): la API nueva llama a guardar_archivo_editor y registrar_carga_codigo y lee
-- version_codigo y origen.

-- ---------------------------------------------------------------------------
-- 1. Columnas nuevas de proyectos
-- ---------------------------------------------------------------------------
alter table public.proyectos add column if not exists version_codigo integer not null default 1;
alter table public.proyectos add column if not exists origen text;

do $$
begin
  if not exists (
    select 1 from pg_constraint
     where conname = 'proyectos_version_codigo_positiva'
       and conrelid = 'public.proyectos'::regclass
  ) then
    alter table public.proyectos
      add constraint proyectos_version_codigo_positiva check (version_codigo >= 1);
  end if;
  if not exists (
    select 1 from pg_constraint
     where conname = 'proyectos_origen_corto'
       and conrelid = 'public.proyectos'::regclass
  ) then
    alter table public.proyectos
      add constraint proyectos_origen_corto check (origen is null or char_length(origen) <= 300);
  end if;
end $$;

-- ---------------------------------------------------------------------------
-- 2. archivos_versiones: copia de lo que había antes de cada guardado desde el editor
-- ---------------------------------------------------------------------------
create table if not exists public.archivos_versiones (
  id          uuid primary key default gen_random_uuid(),
  proyecto_id uuid not null references public.proyectos (id) on delete cascade,
  owner_id    uuid not null default auth.uid()
              references auth.users (id) on delete cascade,
  version     integer not null check (version >= 1),
  ruta        text not null check (char_length(btrim(ruta)) > 0),
  contenido   text not null default '',   -- el código se guarda como texto; nunca se ejecuta
  lineas      integer not null default 0 check (lineas >= 0),
  guardado_en timestamptz not null default now(),
  unique (proyecto_id, version, ruta)
);

create index if not exists archivos_versiones_owner_id_idx on public.archivos_versiones (owner_id);
create index if not exists archivos_versiones_proyecto_version_idx
  on public.archivos_versiones (proyecto_id, version desc);

alter table public.archivos_versiones enable row level security;

-- Permisos explícitos de la Data API, igual que en archivos, pero SIN delete para authenticated:
-- el historial no se borra a mano (si el usuario pudiera, perdería la copia que justifica guardar
-- una versión nueva). Se va en cascada al borrar el proyecto (las acciones de llave foránea no
-- pasan por la RLS ni por los grants).
revoke all on public.archivos_versiones from anon, public;
revoke delete on public.archivos_versiones from authenticated;
grant select, insert, update on public.archivos_versiones to authenticated;
grant select, insert, update, delete on public.archivos_versiones to service_role;

drop policy if exists "archivos_versiones_select_dueno" on public.archivos_versiones;
create policy "archivos_versiones_select_dueno" on public.archivos_versiones
  for select to authenticated
  using ((select auth.uid()) = owner_id);

drop policy if exists "archivos_versiones_insert_dueno" on public.archivos_versiones;
create policy "archivos_versiones_insert_dueno" on public.archivos_versiones
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

drop policy if exists "archivos_versiones_update_dueno" on public.archivos_versiones;
create policy "archivos_versiones_update_dueno" on public.archivos_versiones
  for update to authenticated
  using ((select auth.uid()) = owner_id)
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

-- Sin política de delete a propósito (ver arriba). Si alguna vez se creó, se quita.
drop policy if exists "archivos_versiones_delete_dueno" on public.archivos_versiones;

-- ---------------------------------------------------------------------------
-- 3. guardar_archivo_editor: guarda un archivo existente y sube la versión del proyecto.
--    Devuelve la versión nueva. PT404 = proyecto o archivo que el usuario no ve; PT409 = la
--    versión cambió desde que se abrió el editor (otra pestaña guardó o hubo una carga).
-- ---------------------------------------------------------------------------
create or replace function public.guardar_archivo_editor(
  p_proyecto_id      uuid,
  p_ruta             text,
  p_contenido        text,
  p_lineas           integer,
  p_version_esperada integer
)
returns integer
language plpgsql
volatile
security invoker
set search_path = ''
as $$
declare
  v_usuario uuid := auth.uid();
  v_version integer;
  v_actual  public.archivos;
begin
  if v_usuario is null then
    raise exception 'guardar_archivo_editor requiere una sesión' using errcode = '42501';
  end if;
  if p_ruta is null or pg_catalog.btrim(p_ruta) = '' or p_contenido is null
     or p_lineas is null or p_lineas < 0 or p_version_esperada is null then
    raise exception 'parámetros incompletos' using errcode = '22023';
  end if;

  -- Bloquea la fila del proyecto hasta el fin de la transacción: dos guardados del mismo
  -- proyecto se forman y el segundo ya ve la versión que subió el primero. Con la RLS, un
  -- proyecto ajeno no aparece (y FOR UPDATE exige además la política de update del dueño).
  select p.version_codigo into v_version
    from public.proyectos p
   where p.id = p_proyecto_id
   for update;
  if not found then
    raise exception 'proyecto_no_encontrado' using errcode = 'PT404';
  end if;

  if v_version <> p_version_esperada then
    raise exception 'version_cambio' using errcode = 'PT409';
  end if;

  select * into v_actual
    from public.archivos a
   where a.proyecto_id = p_proyecto_id
     and a.ruta = p_ruta
   for update;
  if not found then
    raise exception 'archivo_no_encontrado' using errcode = 'PT404';
  end if;

  -- La copia de lo que había, con la versión vigente. Si ya existe una copia de esa versión y
  -- ruta (solo pasa si el dueño cambió version_codigo a mano por la Data API), se conserva la
  -- primera y el guardado sigue.
  insert into public.archivos_versiones (proyecto_id, owner_id, version, ruta, contenido, lineas)
  values (p_proyecto_id, v_usuario, v_version, v_actual.ruta, v_actual.contenido, v_actual.lineas)
  on conflict (proyecto_id, version, ruta) do nothing;

  update public.archivos a
     set contenido = p_contenido,
         lineas    = p_lineas
   where a.id = v_actual.id;

  update public.proyectos p
     set version_codigo = v_version + 1
   where p.id = p_proyecto_id;

  return v_version + 1;
end;
$$;

-- ---------------------------------------------------------------------------
-- 4. registrar_carga_codigo: lo llaman las tres cargas ANTES de reemplazar los archivos. Guarda
--    el origen (recortado a 300) y sube la versión solo si el proyecto ya tenía archivos (la
--    primera carga es la versión 1). Devuelve la versión resultante. PT404 si no se ve el proyecto.
-- ---------------------------------------------------------------------------
create or replace function public.registrar_carga_codigo(
  p_proyecto_id uuid,
  p_origen      text
)
returns integer
language plpgsql
volatile
security invoker
set search_path = ''
as $$
declare
  v_usuario uuid := auth.uid();
  v_version integer;
begin
  if v_usuario is null then
    raise exception 'registrar_carga_codigo requiere una sesión' using errcode = '42501';
  end if;

  update public.proyectos p
     set origen = nullif(pg_catalog.left(pg_catalog.btrim(coalesce(p_origen, '')), 300), ''),
         version_codigo = p.version_codigo + case
           when exists (select 1 from public.archivos a where a.proyecto_id = p.id) then 1
           else 0
         end
   where p.id = p_proyecto_id
  returning p.version_codigo into v_version;

  if not found then
    raise exception 'proyecto_no_encontrado' using errcode = 'PT404';
  end if;
  return v_version;
end;
$$;

-- Solo usuarios con sesión. Supabase da execute por defecto a anon en las funciones nuevas de
-- public; se revoca explícitamente (también de public, de donde lo heredaría cualquier rol).
revoke execute on function public.guardar_archivo_editor(uuid, text, text, integer, integer) from public, anon;
revoke execute on function public.registrar_carga_codigo(uuid, text) from public, anon;
grant execute on function public.guardar_archivo_editor(uuid, text, text, integer, integer) to authenticated;
grant execute on function public.registrar_carga_codigo(uuid, text) to authenticated;

-- PostgREST recarga su caché de esquema (Supabase también lo hace solo tras un DDL).
notify pgrst, 'reload schema';

-- ---------------------------------------------------------------------------
-- REVERSA (no se ejecuta): deja la base como antes de S033-P4. Borra el historial de versiones.
-- Revertir solo junto con la API anterior (la nueva llama a las dos funciones).
-- ---------------------------------------------------------------------------
-- drop function if exists public.registrar_carga_codigo(uuid, text);
-- drop function if exists public.guardar_archivo_editor(uuid, text, text, integer, integer);
-- drop table if exists public.archivos_versiones;
-- alter table public.proyectos drop constraint if exists proyectos_origen_corto;
-- alter table public.proyectos drop constraint if exists proyectos_version_codigo_positiva;
-- alter table public.proyectos drop column if exists origen;
-- alter table public.proyectos drop column if exists version_codigo;
