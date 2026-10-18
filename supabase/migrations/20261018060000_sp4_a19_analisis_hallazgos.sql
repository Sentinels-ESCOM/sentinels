-- SP4-A19.2: tablas "analisis" y "hallazgos" con RLS por dueño y borrado en cascada (RF-25, RN-05, RN-07)
-- Escrita en la S016 (bloqueo de A19 documentado). Idempotente: se puede correr dos veces.
-- El código analizado nunca se guarda aquí: solo el resultado del motor.

create table if not exists public.analisis (
  id               uuid primary key default gen_random_uuid(),
  proyecto_id      uuid not null references public.proyectos (id) on delete cascade,
  owner_id         uuid not null default auth.uid()
                   references auth.users (id) on delete cascade,
  version_motor    text not null,
  total            integer not null check (total >= 0),
  por_severidad    jsonb not null default '{}'::jsonb,
  por_regla        jsonb not null default '{}'::jsonb,
  reglas_evaluadas jsonb not null default '[]'::jsonb,
  created_at       timestamptz not null default now()
);

create index if not exists analisis_proyecto_idx on public.analisis (proyecto_id, created_at desc);
create index if not exists analisis_owner_idx on public.analisis (owner_id);

create table if not exists public.hallazgos (
  id            uuid primary key default gen_random_uuid(),
  analisis_id   uuid not null references public.analisis (id) on delete cascade,
  proyecto_id   uuid not null references public.proyectos (id) on delete cascade,
  owner_id      uuid not null default auth.uid()
                references auth.users (id) on delete cascade,
  clave         text not null,           -- el "id" que da el motor dentro del análisis
  archivo       text not null,
  linea         integer not null check (linea >= 1),
  regla         text not null,
  rf            text not null check (rf ~ '^RF-[0-9]{2}$'),
  severidad     text not null check (severidad in ('crítica', 'alta', 'media', 'baja')),
  mensaje       text not null,
  instrumento   jsonb not null,
  estado        text not null default 'detectado por regla',
  version_motor text not null,
  unique (analisis_id, clave)
);

create index if not exists hallazgos_analisis_idx on public.hallazgos (analisis_id);
create index if not exists hallazgos_proyecto_idx on public.hallazgos (proyecto_id);
create index if not exists hallazgos_owner_idx on public.hallazgos (owner_id);

alter table public.analisis enable row level security;
alter table public.hallazgos enable row level security;

revoke all on public.analisis from anon;
revoke all on public.hallazgos from anon;
grant select, insert, delete on public.analisis to authenticated;
grant select, insert, delete on public.hallazgos to authenticated;
grant select, insert, update, delete on public.analisis to service_role;
grant select, insert, update, delete on public.hallazgos to service_role;

-- analisis: solo el dueño, y el proyecto tiene que ser suyo
drop policy if exists "analisis_select_dueno" on public.analisis;
create policy "analisis_select_dueno" on public.analisis
  for select to authenticated
  using ((select auth.uid()) = owner_id);

drop policy if exists "analisis_insert_dueno" on public.analisis;
create policy "analisis_insert_dueno" on public.analisis
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

drop policy if exists "analisis_delete_dueno" on public.analisis;
create policy "analisis_delete_dueno" on public.analisis
  for delete to authenticated
  using ((select auth.uid()) = owner_id);

-- hallazgos: solo el dueño; el análisis y el proyecto tienen que ser suyos
drop policy if exists "hallazgos_select_dueno" on public.hallazgos;
create policy "hallazgos_select_dueno" on public.hallazgos
  for select to authenticated
  using ((select auth.uid()) = owner_id);

drop policy if exists "hallazgos_insert_dueno" on public.hallazgos;
create policy "hallazgos_insert_dueno" on public.hallazgos
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.analisis a
      where a.id = analisis_id
        and a.owner_id = (select auth.uid())
        and a.proyecto_id = hallazgos.proyecto_id
    )
  );

drop policy if exists "hallazgos_delete_dueno" on public.hallazgos;
create policy "hallazgos_delete_dueno" on public.hallazgos
  for delete to authenticated
  using ((select auth.uid()) = owner_id);
