-- SP3-A08: aceptación del envío al modelo por proyecto (RN-09) y registro de consultas
-- al modelo para la cuota diaria (RN-04). Mismo patrón de RLS por dueño que SP2-A05.
-- Idempotente: se puede correr dos veces seguidas sin error.

-- ---------------------------------------------------------------------------
-- aceptaciones_ia: historial de aceptaciones; una sola vigente por proyecto.
-- ---------------------------------------------------------------------------
create table if not exists public.aceptaciones_ia (
  id           uuid primary key default gen_random_uuid(),
  proyecto_id  uuid not null references public.proyectos (id) on delete cascade,
  owner_id     uuid not null default auth.uid()
               references auth.users (id) on delete cascade,
  proveedor    text not null check (char_length(btrim(proveedor)) > 0),
  uso_de_datos text not null check (char_length(btrim(uso_de_datos)) > 0),
  otorgada_en  timestamptz not null default now(),
  revocada_en  timestamptz,
  constraint aceptaciones_ia_revocada_despues_de_otorgada
    check (revocada_en is null or revocada_en >= otorgada_en)
);

create index if not exists aceptaciones_ia_owner_id_idx on public.aceptaciones_ia (owner_id);

create unique index if not exists aceptaciones_ia_vigente_por_proyecto_uidx
  on public.aceptaciones_ia (proyecto_id)
  where revocada_en is null;

alter table public.aceptaciones_ia enable row level security;

-- Permisos explícitos. Se revoca todo primero (también a authenticated) para que los
-- privilegios por columna de abajo sean los únicos que quedan, aunque el proyecto tenga
-- privilegios por defecto sobre public.
revoke all on public.aceptaciones_ia from anon, authenticated, public;
grant select on public.aceptaciones_ia to authenticated;
-- Las fechas las pone el servidor: el usuario no puede fijar otorgada_en ni revocada_en al crear.
grant insert (proyecto_id, owner_id, proveedor, uso_de_datos) on public.aceptaciones_ia to authenticated;
-- Revocar es la única modificación posible; sin delete (la aceptación es historial).
grant update (revocada_en) on public.aceptaciones_ia to authenticated;
grant select, insert, update on public.aceptaciones_ia to service_role;

drop policy if exists "aceptaciones_ia_select_dueno" on public.aceptaciones_ia;
create policy "aceptaciones_ia_select_dueno" on public.aceptaciones_ia
  for select to authenticated
  using ((select auth.uid()) = owner_id);

drop policy if exists "aceptaciones_ia_insert_dueno" on public.aceptaciones_ia;
create policy "aceptaciones_ia_insert_dueno" on public.aceptaciones_ia
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

-- Solo una aceptación vigente puede pasar a revocada; una revocada no se reactiva
-- (para volver a aceptar se crea un renglón nuevo con su propia fecha).
drop policy if exists "aceptaciones_ia_update_dueno" on public.aceptaciones_ia;
create policy "aceptaciones_ia_update_dueno" on public.aceptaciones_ia
  for update to authenticated
  using ((select auth.uid()) = owner_id and revocada_en is null)
  with check ((select auth.uid()) = owner_id and revocada_en is not null);

-- ---------------------------------------------------------------------------
-- consultas_llm: una fila por consulta al modelo; la cuota cuenta las del día.
-- ---------------------------------------------------------------------------
create table if not exists public.consultas_llm (
  id             uuid primary key default gen_random_uuid(),
  owner_id       uuid not null default auth.uid()
                 references auth.users (id) on delete cascade,
  proyecto_id    uuid not null references public.proyectos (id) on delete cascade,
  proveedor      text not null,
  modelo         text not null,
  tokens_entrada integer check (tokens_entrada >= 0),
  tokens_salida  integer check (tokens_salida >= 0),
  costo_estimado numeric check (costo_estimado >= 0),
  duracion_ms    integer check (duracion_ms >= 0),
  resultado      text not null,
  creada_en      timestamptz not null default now()
);

create index if not exists consultas_llm_owner_id_idx on public.consultas_llm (owner_id);
create index if not exists consultas_llm_owner_id_creada_en_idx
  on public.consultas_llm (owner_id, creada_en);

alter table public.consultas_llm enable row level security;

-- Sin update ni delete (ni grant ni política): si el usuario pudiera borrar o editar sus
-- consultas, reiniciaría su propia cuota. creada_en la pone el servidor.
revoke all on public.consultas_llm from anon, authenticated, public;
grant select on public.consultas_llm to authenticated;
grant insert (
  owner_id, proyecto_id, proveedor, modelo, tokens_entrada, tokens_salida,
  costo_estimado, duracion_ms, resultado
) on public.consultas_llm to authenticated;
grant select, insert on public.consultas_llm to service_role;

drop policy if exists "consultas_llm_select_dueno" on public.consultas_llm;
create policy "consultas_llm_select_dueno" on public.consultas_llm
  for select to authenticated
  using ((select auth.uid()) = owner_id);

drop policy if exists "consultas_llm_insert_dueno" on public.consultas_llm;
create policy "consultas_llm_insert_dueno" on public.consultas_llm
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

-- ---------------------------------------------------------------------------
-- REVERSA (no se ejecuta): deshace esta migración. Borra el historial de aceptaciones y de
-- consultas al modelo; solo para PRUEBAS o con respaldo. Las políticas y los índices caen con
-- sus tablas.
-- ---------------------------------------------------------------------------
-- drop table if exists public.consultas_llm;
-- drop table if exists public.aceptaciones_ia;
