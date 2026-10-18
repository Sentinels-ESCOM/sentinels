-- SP4-A19.2: tablas "analisis" y "hallazgos" con RLS por dueño y borrado en cascada
-- (RF-25, RNF-03, RN-02, RN-05, RN-06, RN-07). Un proyecto puede tener varios análisis; el último
-- es el que muestra el tablero. Los análisis no se editan: solo se crean, se leen y se borran.
create table public.analisis (
  id               uuid primary key default gen_random_uuid(),
  proyecto_id      uuid not null references public.proyectos (id) on delete cascade,
  owner_id         uuid not null default auth.uid()
                   references auth.users (id) on delete cascade,
  version_motor    text not null check (version_motor ~ '^[0-9]+\.[0-9]+\.[0-9]+$'),
  total            integer not null check (total >= 0),
  por_severidad    jsonb not null check (jsonb_typeof(por_severidad) = 'object'),
  por_regla        jsonb not null check (jsonb_typeof(por_regla) = 'object'),
  reglas_evaluadas jsonb not null check (jsonb_typeof(reglas_evaluadas) = 'array'),
  created_at       timestamptz not null default now()
);

create index analisis_proyecto_idx on public.analisis (proyecto_id, created_at desc);
create index analisis_owner_id_idx on public.analisis (owner_id);

create table public.hallazgos (
  analisis_id         uuid not null references public.analisis (id) on delete cascade,
  id                  text not null check (char_length(btrim(id)) > 0),
  owner_id            uuid not null default auth.uid()
                      references auth.users (id) on delete cascade,
  archivo             text not null check (char_length(btrim(archivo)) > 0),
  linea               integer not null check (linea >= 1),
  regla               text not null check (char_length(btrim(regla)) > 0),
  rf                  text not null check (rf ~ '^RF-[0-9]{2}$'),
  severidad           text not null check (severidad in ('crítica', 'alta', 'media', 'baja')),
  mensaje             text not null check (char_length(btrim(mensaje)) > 0),
  instrumento_nombre  text not null check (instrumento_nombre in ('ruff', 'regla propia')),
  instrumento_version text not null check (instrumento_version ~ '^[0-9]+\.[0-9]+\.[0-9]+$'),
  estado              text not null check (estado in ('detectado por regla')),
  version_motor       text not null check (version_motor ~ '^[0-9]+\.[0-9]+\.[0-9]+$'),
  primary key (analisis_id, id)
);

create index hallazgos_owner_id_idx on public.hallazgos (owner_id);

alter table public.analisis enable row level security;
alter table public.hallazgos enable row level security;

-- Permisos explícitos de la Data API, igual que en proyectos. Sin update: no se editan.
revoke all on public.analisis from anon;
revoke all on public.hallazgos from anon;
grant select, insert, delete on public.analisis to authenticated;
grant select, insert, delete on public.hallazgos to authenticated;
grant select, insert, update, delete on public.analisis to service_role;
grant select, insert, update, delete on public.hallazgos to service_role;

create policy "analisis_select_dueno" on public.analisis
  for select to authenticated
  using ((select auth.uid()) = owner_id);

-- Además de ser el dueño del análisis, el proyecto tiene que ser suyo
create policy "analisis_insert_dueno" on public.analisis
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

create policy "analisis_delete_dueno" on public.analisis
  for delete to authenticated
  using ((select auth.uid()) = owner_id);

create policy "hallazgos_select_dueno" on public.hallazgos
  for select to authenticated
  using ((select auth.uid()) = owner_id);

-- Además de ser el dueño del hallazgo, el análisis tiene que ser suyo
create policy "hallazgos_insert_dueno" on public.hallazgos
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.analisis a
      where a.id = analisis_id and a.owner_id = (select auth.uid())
    )
  );

create policy "hallazgos_delete_dueno" on public.hallazgos
  for delete to authenticated
  using ((select auth.uid()) = owner_id);
