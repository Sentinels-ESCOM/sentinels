-- Prueba de la migración 20261024142528_sp5_a10_github_conexiones.sql (SP5-A10, ADR-0010).
--
-- La corre el auditor en su Postgres; no toca Supabase. Autocontenida: todo va dentro de
-- begin ... rollback y no deja nada. Cada afirmación es un `assert` en un bloque `do`: si una falla,
-- psql se detiene con el mensaje de esa afirmación.
--
-- Supone:
--   * La migración 20261024142528_sp5_a10_github_conexiones.sql ya aplicada (se vuelve a correr
--     abajo para comprobar que es idempotente). No depende de otras migraciones del proyecto.
--   * Los roles `authenticated` y `anon`, la tabla auth.users y un `auth.uid()` que lee
--     `request.jwt.claim.sub` (como el de Supabase: nullif(current_setting('request.jwt.claim.sub',
--     true), '')::uuid).
--   * Que se corre como un rol que puede hacer `set role` a los dos (postgres).
--
-- Uso (desde la raíz del repo):
--   psql "$DB" -v ON_ERROR_STOP=1 -f supabase/tests/sp5_a10_github_conexiones.sql
-- Esperado: termina en ROLLBACK sin ningún error.

\set ON_ERROR_STOP on

begin;

-- Idempotencia: segunda corrida de la migración dentro de la transacción, sin error.
\ir ../migrations/20261024142528_sp5_a10_github_conexiones.sql

-- Ana, Beto y Caro (como postgres, sin RLS).
insert into auth.users (id) values
  ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),
  ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb'),
  ('cccccccc-cccc-4ccc-8ccc-cccccccccccc');

-- --- Permisos y RLS --------------------------------------------------------------------------
do $$
declare
  v_columna text;
begin
  assert (select relrowsecurity from pg_class where oid = 'public.github_conexiones'::regclass),
    'la RLS debe estar habilitada';
  assert (select count(*) from pg_policies
           where schemaname = 'public' and tablename = 'github_conexiones') = 4,
    'deben existir exactamente 4 políticas (select, insert, update, delete)';
  assert (select count(*) from pg_policies
           where schemaname = 'public' and tablename = 'github_conexiones'
             and roles <> '{authenticated}') = 0,
    'las 4 políticas deben ser solo para authenticated';

  foreach v_columna in array array['owner_id', 'installation_id', 'github_login', 'firma',
                                   'creado_en'] loop
    assert not has_column_privilege('anon', 'public.github_conexiones', v_columna, 'select'),
      format('anon no debe poder leer %s', v_columna);
    assert not has_column_privilege('anon', 'public.github_conexiones', v_columna, 'insert'),
      format('anon no debe poder insertar %s', v_columna);
    assert not has_column_privilege('anon', 'public.github_conexiones', v_columna, 'update'),
      format('anon no debe poder cambiar %s', v_columna);
  end loop;
  assert not has_table_privilege('anon', 'public.github_conexiones', 'delete'),
    'anon no debe poder borrar';

  assert has_table_privilege('authenticated', 'public.github_conexiones', 'select'),
    'authenticated debe poder leer (la RLS filtra)';
  assert has_table_privilege('authenticated', 'public.github_conexiones', 'delete'),
    'authenticated debe poder borrar (la RLS filtra)';
  assert has_column_privilege('authenticated', 'public.github_conexiones', 'installation_id',
    'insert'), 'authenticated debe poder insertar installation_id';
  assert has_column_privilege('authenticated', 'public.github_conexiones', 'firma', 'update'),
    'authenticated debe poder cambiar la firma (upsert al volver a conectar)';
  assert not has_column_privilege('authenticated', 'public.github_conexiones', 'creado_en',
    'insert'), 'creado_en lo pone la base: authenticated no lo inserta';
  assert not has_column_privilege('authenticated', 'public.github_conexiones', 'creado_en',
    'update'), 'creado_en lo pone la base: authenticated no lo cambia';
end $$;

-- --- anon: nada --------------------------------------------------------------------------------
set local role anon;
do $$
begin
  begin
    perform 1 from public.github_conexiones;
    assert false, 'anon leyó github_conexiones';
  exception when insufficient_privilege then
    null;
  end;
  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 111, 'ana-gh', repeat('a', 64));
    assert false, 'anon insertó en github_conexiones';
  exception when insufficient_privilege then
    null;
  end;
end $$;
reset role;

-- --- authenticated sin sesión (sin sub): no inserta ------------------------------------------
set local role authenticated;
select set_config('request.jwt.claim.sub', '', true);
do $$
begin
  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 111, 'ana-gh', repeat('a', 64));
    assert false, 'sin sesión no se debe poder insertar';
  exception when insufficient_privilege then
    null;
  end;
end $$;

-- --- Ana: su fila; no a nombre de otro; upsert al volver a conectar -----------------------------
select set_config('request.jwt.claim.sub', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', true);
do $$
begin
  insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
  values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 111, 'ana-gh', repeat('a', 64));
  assert (select count(*) from public.github_conexiones) = 1, 'Ana debe ver su fila';
  assert (select creado_en from public.github_conexiones) is not null,
    'creado_en lo pone la base';

  -- Con owner_id por omisión (auth.uid()) también es suya: se deshace en el subbloque.
  begin
    delete from public.github_conexiones;
    insert into public.github_conexiones (installation_id, github_login, firma)
    values (999, 'ana-gh', repeat('a', 64));
    assert (select owner_id from public.github_conexiones)
           = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 'owner_id por omisión es auth.uid()';
    raise exception 'deshacer' using errcode = 'P0001';
  exception when sqlstate 'P0001' then
    null;
  end;
  assert (select installation_id from public.github_conexiones) = 111, 'el subbloque se deshizo';

  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 111, 'ana-gh', repeat('a', 64));
    assert false, 'Ana no debe poder insertar con el owner_id de Beto';
  exception when insufficient_privilege then
    null;
  end;

  -- Con el id de Ana: si el permiso de columna existiera, chocaría con la llave primaria
  -- (unique_violation, que no se atrapa) en vez de pasar por la RLS.
  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma, creado_en)
    values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 111, 'ana-gh', repeat('a', 64), now());
    assert false, 'no se debe poder fijar creado_en';
  exception when insufficient_privilege then
    null;
  end;

  -- Lo que manda PostgREST con on_conflict=owner_id y resolution=merge-duplicates.
  insert into public.github_conexiones as g (owner_id, installation_id, github_login, firma)
  values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 222, 'ana-gh', repeat('b', 64))
  on conflict (owner_id) do update
    set owner_id = excluded.owner_id, installation_id = excluded.installation_id,
        github_login = excluded.github_login, firma = excluded.firma;
  assert (select count(*) from public.github_conexiones) = 1, 'el upsert no duplica';
  assert (select (installation_id, firma) from public.github_conexiones)
         = (222::bigint, repeat('b', 64)), 'el upsert reemplaza installation_id y firma';
end $$;

-- --- Beto: no ve, no inserta como Ana, no cambia ni borra la de Ana ----------------------------
select set_config('request.jwt.claim.sub', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', true);
do $$
declare
  v_cambiadas integer;
begin
  assert (select count(*) from public.github_conexiones) = 0, 'Beto no debe ver la fila de Ana';
  assert (select count(*) from public.github_conexiones
           where owner_id = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa') = 0,
    'Beto no debe ver la fila de Ana ni filtrando por su owner_id';

  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 333, 'beto-gh', repeat('c', 64));
    assert false, 'Beto no debe poder insertar con el owner_id de Ana';
  exception when insufficient_privilege then
    null;
  end;

  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 333, 'beto-gh', repeat('c', 64))
    on conflict (owner_id) do update
      set installation_id = excluded.installation_id, firma = excluded.firma;
    assert false, 'Beto no debe poder reescribir la fila de Ana con un upsert';
  exception when insufficient_privilege then
    null;
  end;

  update public.github_conexiones set installation_id = 333
   where owner_id = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
  get diagnostics v_cambiadas = row_count;
  assert v_cambiadas = 0, 'Beto no debe poder cambiar la fila de Ana';

  delete from public.github_conexiones where owner_id = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
  get diagnostics v_cambiadas = row_count;
  assert v_cambiadas = 0, 'Beto no debe poder borrar la fila de Ana (0 filas afectadas)';

  -- Beto sí crea la suya, y no la puede pasar a nombre de Caro.
  insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
  values ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 444, 'beto-gh', repeat('d', 64));
  assert (select count(*) from public.github_conexiones) = 1, 'Beto ve solo la suya';
  begin
    update public.github_conexiones set owner_id = 'cccccccc-cccc-4ccc-8ccc-cccccccccccc'
     where owner_id = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb';
    assert false, 'Beto no debe poder pasar su fila a otro dueño';
  exception when insufficient_privilege then
    null;
  end;
end $$;

-- --- Ana: su fila sigue igual; borra la suya ---------------------------------------------------
select set_config('request.jwt.claim.sub', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', true);
do $$
declare
  v_borradas integer;
begin
  assert (select (installation_id, github_login, firma) from public.github_conexiones)
         = (222::bigint, 'ana-gh'::text, repeat('b', 64)), 'Beto no tocó la fila de Ana';
  delete from public.github_conexiones;
  get diagnostics v_borradas = row_count;
  assert v_borradas = 1, 'Ana borra solo su fila (la de Beto no la ve)';
end $$;

reset role;

-- --- Restricciones y cascada (como postgres) ---------------------------------------------------
do $$
begin
  assert (select count(*) from public.github_conexiones) = 1, 'queda solo la fila de Beto';
  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('cccccccc-cccc-4ccc-8ccc-cccccccccccc', 0, 'caro-gh', repeat('e', 64));
    assert false, 'installation_id debe ser mayor que 0';
  exception when check_violation then
    null;
  end;
  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('cccccccc-cccc-4ccc-8ccc-cccccccccccc', 555, 'caro-gh', 'no-es-hex');
    assert false, 'la firma debe ser hex de 64';
  exception when check_violation then
    null;
  end;
  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('cccccccc-cccc-4ccc-8ccc-cccccccccccc', 555, repeat('x', 40), repeat('e', 64));
    assert false, 'un login de GitHub tiene a lo más 39 caracteres';
  exception when check_violation then
    null;
  end;
  begin
    insert into public.github_conexiones (owner_id, installation_id, github_login, firma)
    values ('dddddddd-dddd-4ddd-8ddd-dddddddddddd', 555, 'nadie', repeat('e', 64));
    assert false, 'owner_id debe existir en auth.users';
  exception when foreign_key_violation then
    null;
  end;

  delete from auth.users where id = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb';
  assert (select count(*) from public.github_conexiones) = 0,
    'al borrar al usuario se borra su conexión (en cascada)';
end $$;

rollback;
