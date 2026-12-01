-- SP3-A03.2: tabla "contextos" con RLS por dueño (RF-06, RN-05, RN-07, RN-08)
-- Un proyecto tiene como máximo un contexto; sin contexto el proyecto funciona igual.
create table public.contextos (
  proyecto_id uuid primary key references public.proyectos (id) on delete cascade,
  owner_id    uuid not null default auth.uid()
              references auth.users (id) on delete cascade,
  texto       text not null default '' check (char_length(texto) <= 20000),
  updated_at  timestamptz not null default now()
);

create index contextos_owner_id_idx on public.contextos (owner_id);

alter table public.contextos enable row level security;

revoke all on public.contextos from anon;
grant select, insert, update, delete on public.contextos to authenticated;
grant select, insert, update, delete on public.contextos to service_role;

create policy "contextos_select_dueno" on public.contextos
  for select to authenticated
  using ((select auth.uid()) = owner_id);

create policy "contextos_insert_dueno" on public.contextos
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

create policy "contextos_update_dueno" on public.contextos
  for update to authenticated
  using ((select auth.uid()) = owner_id)
  with check ((select auth.uid()) = owner_id);

create policy "contextos_delete_dueno" on public.contextos
  for delete to authenticated
  using ((select auth.uid()) = owner_id);
