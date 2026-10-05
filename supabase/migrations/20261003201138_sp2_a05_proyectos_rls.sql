-- SP2-A05: tabla "proyectos" con RLS por dueño (RF-01, RF-02, RN-05, RNF-06)
create table public.proyectos (
  id          uuid primary key default gen_random_uuid(),
  owner_id    uuid not null default auth.uid()
              references auth.users (id) on delete cascade,
  nombre      text not null check (char_length(btrim(nombre)) > 0),
  descripcion text,
  created_at  timestamptz not null default now()
);

create index proyectos_owner_id_idx on public.proyectos (owner_id);

alter table public.proyectos enable row level security;

-- Permisos explícitos de la Data API (Supabase ya no los otorga por defecto)
revoke all on public.proyectos from anon;
grant select, insert, update, delete on public.proyectos to authenticated;
grant select, insert, update, delete on public.proyectos to service_role;

create policy "proyectos_select_dueno" on public.proyectos
  for select to authenticated
  using ((select auth.uid()) = owner_id);

create policy "proyectos_insert_dueno" on public.proyectos
  for insert to authenticated
  with check ((select auth.uid()) = owner_id);

create policy "proyectos_update_dueno" on public.proyectos
  for update to authenticated
  using ((select auth.uid()) = owner_id)
  with check ((select auth.uid()) = owner_id);

create policy "proyectos_delete_dueno" on public.proyectos
  for delete to authenticated
  using ((select auth.uid()) = owner_id);