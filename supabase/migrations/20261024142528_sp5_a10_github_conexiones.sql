-- SP5-A10 (ADR-0010): conexión de cada usuario con la GitHub App de Sentinels.
--
-- Qué: una fila por usuario con el installation_id de la app que instaló en GitHub, su login de
-- GitHub y una firma de la API. Ningún token: el de usuario se descarta al conectar y el de
-- instalación se pide en cada petición (ADR-0010, «Dónde vive cada secreto»).
--
-- Por qué la columna `firma` (no está en el ADR-0010; el reporte S020-P1 la propone como errata):
-- la API escribe esta fila con el token del usuario, nunca con service_role, así que el usuario
-- también puede escribirla directo en la Data API con su sesión. Sin firma podría poner el
-- installation_id de otra persona (no es secreto: aparece en direcciones de GitHub) y la API le
-- pediría a GitHub un token para esa instalación. La API solo usa una fila cuya firma
-- (HMAC-SHA256 de owner_id, installation_id y github_login con GITHUB_ESTADO_SECRETO, que vive
-- solo en Render) coincide; si no coincide, la borra y pide conectar de nuevo. La firma no es un
-- secreto: copiada a otra fila o a otro dueño no sirve.
--
-- RLS por dueño en las cuatro operaciones (RN-05): cada quien ve, crea, cambia y borra solo su
-- fila. anon no tiene ningún permiso. creado_en lo pone la base.
--
-- Depende de: auth.users y auth.uid() (Supabase). No depende de otras migraciones del proyecto.
-- Idempotente: se puede correr dos veces seguidas sin error.

create table if not exists public.github_conexiones (
  owner_id        uuid primary key default auth.uid()
                  references auth.users (id) on delete cascade,
  installation_id bigint not null check (installation_id > 0),
  github_login    text not null check (char_length(github_login) between 1 and 39),
  firma           text not null check (firma ~ '^[0-9a-f]{64}$'),
  creado_en       timestamptz not null default now()
);

alter table public.github_conexiones enable row level security;

-- Permisos explícitos. Se revoca todo primero (también a authenticated) para que los privilegios
-- por columna de abajo sean los únicos que quedan, aunque el proyecto tenga privilegios por defecto.
revoke all on public.github_conexiones from anon, authenticated, public;
grant select, delete on public.github_conexiones to authenticated;
grant insert (owner_id, installation_id, github_login, firma)
  on public.github_conexiones to authenticated;
-- Volver a conectar es un upsert de PostgREST (on conflict (owner_id) do update), que reescribe
-- todas las columnas que manda, owner_id incluido; la política de update impide cambiar de dueño.
grant update (owner_id, installation_id, github_login, firma)
  on public.github_conexiones to authenticated;

drop policy if exists "github_conexiones_select_dueno" on public.github_conexiones;
create policy "github_conexiones_select_dueno" on public.github_conexiones
  for select to authenticated
  using ((select auth.uid()) = owner_id);

drop policy if exists "github_conexiones_insert_dueno" on public.github_conexiones;
create policy "github_conexiones_insert_dueno" on public.github_conexiones
  for insert to authenticated
  with check ((select auth.uid()) = owner_id);

drop policy if exists "github_conexiones_update_dueno" on public.github_conexiones;
create policy "github_conexiones_update_dueno" on public.github_conexiones
  for update to authenticated
  using ((select auth.uid()) = owner_id)
  with check ((select auth.uid()) = owner_id);

drop policy if exists "github_conexiones_delete_dueno" on public.github_conexiones;
create policy "github_conexiones_delete_dueno" on public.github_conexiones
  for delete to authenticated
  using ((select auth.uid()) = owner_id);

-- ---------------------------------------------------------------------------
-- REVERSA (no se ejecuta): deshace esta migración. Borra las conexiones (cada usuario tendría que
-- conectar GitHub de nuevo; las instalaciones siguen en GitHub). Las políticas caen con la tabla.
-- ---------------------------------------------------------------------------
-- drop table if exists public.github_conexiones;
