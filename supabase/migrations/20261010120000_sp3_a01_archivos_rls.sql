-- SP3-A01.3: tabla "archivos" con RLS por dueño y borrado en cascada (RF-03, RN-05, RN-07)
create table public.archivos (
  id          uuid primary key default gen_random_uuid(),
  proyecto_id uuid not null references public.proyectos (id) on delete cascade,
  owner_id    uuid not null default auth.uid()
              references auth.users (id) on delete cascade,
  ruta        text not null check (char_length(btrim(ruta)) > 0),
  lineas      integer not null default 0 check (lineas >= 0),
  contenido   text not null default '',   -- el código se guarda como texto; nunca se ejecuta
  analizable  boolean not null default false,
  created_at  timestamptz not null default now(),
  unique (proyecto_id, ruta)
);

create index archivos_owner_id_idx on public.archivos (owner_id);

alter table public.archivos enable row level security;

-- Permisos explícitos de la Data API, igual que en proyectos
revoke all on public.archivos from anon;
grant select, insert, update, delete on public.archivos to authenticated;
grant select, insert, update, delete on public.archivos to service_role;

create policy "archivos_select_dueno" on public.archivos
  for select to authenticated
  using ((select auth.uid()) = owner_id);

-- Además de ser el dueño del archivo, el proyecto tiene que ser suyo
create policy "archivos_insert_dueno" on public.archivos
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

create policy "archivos_update_dueno" on public.archivos
  for update to authenticated
  using ((select auth.uid()) = owner_id)
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

create policy "archivos_delete_dueno" on public.archivos
  for delete to authenticated
  using ((select auth.uid()) = owner_id);
