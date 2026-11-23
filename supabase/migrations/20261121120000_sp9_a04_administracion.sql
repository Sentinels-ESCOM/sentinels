-- SP9-A04.1 · RF-28: administración de la cuota de consultas de IA, las reglas activas y el modelo.
--
-- Qué agrega:
--   * public.administradores (usuario_id): quién es administrador. NO hay pantalla para agregar a
--     alguien (RF-31 no entra en el Sprint 9): la fila la pone el coordinador en la base, como
--     postgres (ver «CÓMO SE NOMBRA A UN ADMINISTRADOR» al final). Cada usuario con sesión solo
--     puede ver SU PROPIA fila, para que la API sepa si responder 403; nadie la escribe por la API.
--   * public.configuracion: UNA sola fila (id = 1) con consultas_ia_por_dia, reglas_apagadas y
--     proveedor. Solo un administrador la lee y la escribe (RLS). A cualquier otra cuenta,
--     `select count(*) from public.configuracion` le da 0 y su `update` afecta 0 filas: RLS no da
--     error, da cero.
--   * public.configuracion_vigente(): para las cuentas que NO son administradoras. La API la llama
--     con el token del usuario para saber qué cuota, qué reglas y qué proveedor aplican. Es
--     security definer (lee la fila aunque la RLS no deje), pero devuelve SOLO esos tres valores,
--     que no son secretos (la cuota ya se ve en GET /cuota). Nunca se guarda una llave aquí: el
--     proveedor es un nombre ('gemini' o 'claude'); las llaves siguen en las variables del servidor.
--
-- Lo que impone quién es administrador es la BASE, no solo la API: la API usa el token del usuario
-- (llave anon), nunca service_role. Aunque alguien llamara PostgREST directo, sin una fila en
-- administradores no ve ni escribe la configuración.
--
-- 'simulado' no se puede elegir (check): no se fuerza el modo sin IA (SP7-A08).
--
-- Si la tabla configuracion está vacía, la API usa las variables de entorno de hoy
-- (LLM_CUOTA_DIARIA_POR_USUARIO, LLM_PROVEEDOR, todas las reglas).
--
-- Depende de auth.users y del rol authenticated (Supabase). No toca ninguna otra tabla.
-- Idempotente: se puede correr dos veces seguidas y deja el mismo estado (if not exists,
-- create or replace, drop policy if exists).
-- ORDEN DE DESPLIEGUE: indistinto. La API de SP9-A04 tolera que la migración no esté aplicada
-- (si configuracion_vigente() no existe, sigue con las variables de entorno), pero /admin dará 503
-- hasta aplicarla.

-- ---------------------------------------------------------------------------
-- 1. administradores
-- ---------------------------------------------------------------------------
create table if not exists public.administradores (
  usuario_id  uuid primary key references auth.users (id) on delete cascade,
  agregado_en timestamptz not null default now()
);

alter table public.administradores enable row level security;

-- Por la Data API solo se lee (y solo la propia fila). Altas y bajas: como postgres, a mano.
revoke all on public.administradores from anon, public, authenticated;
grant select on public.administradores to authenticated;
grant select, insert, update, delete on public.administradores to service_role;

drop policy if exists "administradores_select_propia" on public.administradores;
create policy "administradores_select_propia" on public.administradores
  for select to authenticated
  using ((select auth.uid()) = usuario_id);

-- ---------------------------------------------------------------------------
-- 2. configuracion (una sola fila)
-- ---------------------------------------------------------------------------
create table if not exists public.configuracion (
  id                   smallint primary key default 1 check (id = 1),
  consultas_ia_por_dia integer not null default 20
                       check (consultas_ia_por_dia between 0 and 1000),
  reglas_apagadas      text[] not null default '{}'
                       check (cardinality(reglas_apagadas) <= 100),
  proveedor            text not null default 'gemini'
                       check (proveedor in ('gemini', 'claude')),
  actualizado_en       timestamptz not null default now(),
  actualizado_por      uuid references auth.users (id) on delete set null
);

alter table public.configuracion enable row level security;

revoke all on public.configuracion from anon, public, authenticated;
grant select, insert, update on public.configuracion to authenticated;
grant select, insert, update, delete on public.configuracion to service_role;

drop policy if exists "configuracion_select_admin" on public.configuracion;
create policy "configuracion_select_admin" on public.configuracion
  for select to authenticated
  using (exists (
    select 1 from public.administradores a where a.usuario_id = (select auth.uid())
  ));

drop policy if exists "configuracion_insert_admin" on public.configuracion;
create policy "configuracion_insert_admin" on public.configuracion
  for insert to authenticated
  with check (exists (
    select 1 from public.administradores a where a.usuario_id = (select auth.uid())
  ));

drop policy if exists "configuracion_update_admin" on public.configuracion;
create policy "configuracion_update_admin" on public.configuracion
  for update to authenticated
  using (exists (
    select 1 from public.administradores a where a.usuario_id = (select auth.uid())
  ))
  with check (exists (
    select 1 from public.administradores a where a.usuario_id = (select auth.uid())
  ));

-- Sin delete para authenticated: borrar la fila es «volver a las variables de entorno»; si hace
-- falta, lo hace el coordinador como postgres.
drop policy if exists "configuracion_delete_admin" on public.configuracion;

-- Quién y cuándo cambió la configuración: lo pone la base, no lo que mande el cliente.
create or replace function public.configuracion_sellar()
returns trigger
language plpgsql
security invoker
set search_path = ''
as $$
begin
  new.actualizado_en := pg_catalog.now();
  new.actualizado_por := (select auth.uid());
  return new;
end;
$$;

drop trigger if exists configuracion_sellar on public.configuracion;
create trigger configuracion_sellar
  before insert or update on public.configuracion
  for each row execute function public.configuracion_sellar();

revoke execute on function public.configuracion_sellar() from public, anon;

-- ---------------------------------------------------------------------------
-- 3. configuracion_vigente(): los tres valores, para cualquier usuario con sesión
-- ---------------------------------------------------------------------------
create or replace function public.configuracion_vigente()
returns table (consultas_ia_por_dia integer, reglas_apagadas text[], proveedor text)
language sql
stable
security definer
set search_path = ''
as $$
  select c.consultas_ia_por_dia, c.reglas_apagadas, c.proveedor
    from public.configuracion c
   where c.id = 1
     and (select auth.uid()) is not null;
$$;

-- Solo usuarios con sesión. Supabase da execute por defecto a anon en las funciones nuevas de
-- public; se revoca explícitamente (también de public, de donde lo heredaría cualquier rol).
revoke execute on function public.configuracion_vigente() from public, anon;
grant execute on function public.configuracion_vigente() to authenticated;

-- PostgREST recarga su caché de esquema (Supabase también lo hace solo tras un DDL).
notify pgrst, 'reload schema';

-- ---------------------------------------------------------------------------
-- CÓMO SE NOMBRA A UN ADMINISTRADOR (no se ejecuta; lo corre el coordinador como postgres)
-- ---------------------------------------------------------------------------
-- insert into public.administradores (usuario_id)
--   select id from auth.users where email = '<correo de la cuenta administradora>'
--   on conflict do nothing;
--
-- ---------------------------------------------------------------------------
-- REVERSA (no se ejecuta): deja la base como antes de SP9-A04. La API vuelve a las variables de
-- entorno sola (configuracion_vigente() ya no existe → usa LLM_CUOTA_DIARIA_POR_USUARIO, etc.).
-- ---------------------------------------------------------------------------
-- drop function if exists public.configuracion_vigente();
-- drop trigger if exists configuracion_sellar on public.configuracion;
-- drop function if exists public.configuracion_sellar();
-- drop table if exists public.configuracion;
-- drop table if exists public.administradores;
