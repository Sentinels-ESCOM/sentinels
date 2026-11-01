-- SP6-A21 (opción 2 decidida por Luis Fernando, 31-oct): las reglas de negocio, requerimientos y
-- casos de uso que el usuario revisó a partir de su contexto (RF-32) se guardan en la base.
--
-- Qué: una fila por elemento revisado, con su clave visible («R1», «Q1»), tipo, texto completo y la
-- frase literal del contexto de la que salió (frase_origen). Hasta ahora
-- PUT /proyectos/{id}/contexto/elementos los guardaba en un diccionario en memoria de la API
-- (SP3-A09): no había GET para leerlos y se perdían al reiniciar Render.
--
-- Cómo se escribe: la API llama a reemplazar_elementos_contexto, que borra la lista anterior del
-- proyecto e inserta la nueva en una sola transacción (si un elemento no pasa los check, no se
-- pierde la lista anterior). Es security invoker: corre con la RLS del usuario que llama (la API
-- usa siempre el token del usuario, nunca service_role).
--
-- RLS por dueño (RN-05): cada quien ve, inserta y borra solo filas de sus proyectos. No hay update:
-- cambiar la lista es reemplazarla. anon no tiene ningún permiso. creado_en lo pone la base.
--
-- Depende de: 20261003201138_sp2_a05_proyectos_rls.sql (tabla proyectos), auth.users y auth.uid().
-- Idempotente: se puede correr dos veces seguidas sin error.

create table if not exists public.elementos_contexto (
  id            uuid primary key default gen_random_uuid(),
  proyecto_id   uuid not null references public.proyectos (id) on delete cascade,
  owner_id      uuid not null default auth.uid()
                references auth.users (id) on delete cascade,
  clave         text not null check (char_length(btrim(clave)) between 1 and 40),
  tipo          text not null check (tipo in ('regla_negocio', 'requerimiento', 'caso_de_uso')),
  texto         text not null check (char_length(btrim(texto)) between 1 and 2000),
  frase_origen  text not null check (char_length(btrim(frase_origen)) between 1 and 2000),
  orden         integer not null check (orden >= 0),
  creado_en     timestamptz not null default now(),
  constraint elementos_contexto_clave_unica unique (proyecto_id, clave)
);

create index if not exists elementos_contexto_owner_id_idx on public.elementos_contexto (owner_id);
create index if not exists elementos_contexto_proyecto_orden_idx
  on public.elementos_contexto (proyecto_id, orden);

alter table public.elementos_contexto enable row level security;

-- Permisos explícitos: se revoca todo primero para que los de abajo sean los únicos que quedan.
-- Insert solo de las columnas que manda la función: id, owner_id y creado_en los pone la base.
revoke all on public.elementos_contexto from anon, authenticated, public;
grant select, delete on public.elementos_contexto to authenticated;
grant insert (proyecto_id, clave, tipo, texto, frase_origen, orden)
  on public.elementos_contexto to authenticated;

drop policy if exists "elementos_contexto_select_dueno" on public.elementos_contexto;
create policy "elementos_contexto_select_dueno" on public.elementos_contexto
  for select to authenticated
  using ((select auth.uid()) = owner_id);

-- Insertar exige ser el dueño de la fila y del proyecto: la cuenta B no puede agregar reglas al
-- proyecto de A aunque conozca su id.
drop policy if exists "elementos_contexto_insert_dueno" on public.elementos_contexto;
create policy "elementos_contexto_insert_dueno" on public.elementos_contexto
  for insert to authenticated
  with check (
    (select auth.uid()) = owner_id
    and exists (
      select 1 from public.proyectos p
      where p.id = proyecto_id and p.owner_id = (select auth.uid())
    )
  );

drop policy if exists "elementos_contexto_delete_dueno" on public.elementos_contexto;
create policy "elementos_contexto_delete_dueno" on public.elementos_contexto
  for delete to authenticated
  using ((select auth.uid()) = owner_id);

-- ---------------------------------------------------------------------------
-- reemplazar_elementos_contexto: borra la lista del proyecto e inserta p_elementos (arreglo JSON de
-- {clave, tipo, texto, frase_origen}) en ese orden. Devuelve cuántos insertó. Si el proyecto no es
-- del usuario (o no existe) falla con 42501 y no toca nada.
-- ---------------------------------------------------------------------------
create or replace function public.reemplazar_elementos_contexto(
  p_proyecto_id uuid,
  p_elementos   jsonb
)
returns integer
language plpgsql
volatile
security invoker
set search_path = ''
as $$
declare
  v_usuario    uuid := auth.uid();
  v_insertados integer;
begin
  if v_usuario is null then
    raise exception 'reemplazar_elementos_contexto requiere una sesión' using errcode = '42501';
  end if;
  if p_elementos is null or pg_catalog.jsonb_typeof(p_elementos) <> 'array' then
    raise exception 'p_elementos debe ser un arreglo' using errcode = '22023';
  end if;
  if pg_catalog.jsonb_array_length(p_elementos) > 200 then
    raise exception 'p_elementos admite como máximo 200 elementos' using errcode = '22023';
  end if;
  -- La RLS de proyectos ya oculta los ajenos; esta comprobación evita borrar «nada» en silencio.
  if not exists (
    select 1 from public.proyectos p where p.id = p_proyecto_id and p.owner_id = v_usuario
  ) then
    raise exception 'proyecto no encontrado' using errcode = '42501';
  end if;

  delete from public.elementos_contexto e where e.proyecto_id = p_proyecto_id;

  insert into public.elementos_contexto (proyecto_id, clave, tipo, texto, frase_origen, orden)
  select p_proyecto_id,
         pg_catalog.btrim(x.elemento ->> 'clave'),
         x.elemento ->> 'tipo',
         pg_catalog.btrim(x.elemento ->> 'texto'),
         pg_catalog.btrim(x.elemento ->> 'frase_origen'),
         (x.posicion - 1)::integer
    from pg_catalog.jsonb_array_elements(p_elementos) with ordinality as x(elemento, posicion);
  get diagnostics v_insertados = row_count;
  return v_insertados;
end;
$$;

-- Solo usuarios con sesión (Supabase da execute por defecto a anon en las funciones nuevas).
revoke execute on function public.reemplazar_elementos_contexto(uuid, jsonb) from public, anon;
grant execute on function public.reemplazar_elementos_contexto(uuid, jsonb) to authenticated;

-- ---------------------------------------------------------------------------
-- REVERSA (no se ejecuta): borra las reglas guardadas de todos los proyectos. La API de SP6-A21
-- deja de funcionar sin la tabla; revertir solo junto con la API anterior.
-- ---------------------------------------------------------------------------
-- drop function if exists public.reemplazar_elementos_contexto(uuid, jsonb);
-- drop table if exists public.elementos_contexto;
