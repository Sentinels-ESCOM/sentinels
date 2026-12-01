-- Prueba de la migración 20261021150000_sp5_a09_cuota_atomica.sql (SP5-A09.1).
--
-- La corre el auditor en su Postgres; no toca Supabase. Autocontenida: todo va dentro de
-- begin ... rollback y no deja nada. Cada afirmación es un `assert` en un bloque `do`: si una falla,
-- psql se detiene con el mensaje de esa afirmación.
--
-- Supone:
--   * Las migraciones 20261003201138_sp2_a05, 20261007183000_sp3_a08 y 20261021150000_sp5_a09 ya
--     aplicadas (la de sp5_a09 se vuelve a correr abajo para comprobar que es idempotente).
--   * Los roles `authenticated` y `anon`, y un `auth.uid()` que lee `request.jwt.claim.sub` (como el
--     de Supabase: nullif(current_setting('request.jwt.claim.sub', true), '')::uuid).
--   * Que se corre como un rol que puede hacer `set role` a los dos (postgres).
--
-- Uso (desde la raíz del repo):
--   psql "$DB" -v ON_ERROR_STOP=1 -f supabase/tests/sp5_a09_cuota_atomica.sql
-- Esperado: termina en ROLLBACK sin ningún error.
--
-- ---------------------------------------------------------------------------------------------
-- CONCURRENCIA REAL (dos sesiones a la vez; no cabe en una sola transacción, va aparte):
--
-- 0) Como postgres, datos comprometidos (se borran en el paso 4):
--      insert into auth.users (id) values ('cccccccc-cccc-4ccc-8ccc-cccccccccccc');
--      insert into public.proyectos (id, owner_id, nombre)
--        values ('dddddddd-dddd-4ddd-8ddd-dddddddddddd', 'cccccccc-cccc-4ccc-8ccc-cccccccccccc', 'Concurrencia');
--
-- 1) Guardar esto en /tmp/reserva.sql:
--      begin;
--      set local role authenticated;
--      select set_config('request.jwt.claim.sub', 'cccccccc-cccc-4ccc-8ccc-cccccccccccc', true);
--      select public.reservar_consulta_ia('dddddddd-dddd-4ddd-8ddd-dddddddddddd', 'simulado',
--        'determinista-v1', 1, now() - interval '1 day', now() + interval '1 day') as reserva;
--      select pg_sleep(2);   -- conserva el candado 2 s: la otra sesión tiene que esperarlo
--      commit;
--
-- 2) Lanzar dos sesiones al mismo tiempo:
--      psql "$DB" -f /tmp/reserva.sql & psql "$DB" -f /tmp/reserva.sql & wait
--    Esperado: una imprime un uuid; la otra tarda ~2 s más (esperó el candado) e imprime null.
--
-- 3) Comprobar como postgres:
--      select count(*) from public.consultas_llm
--       where owner_id = 'cccccccc-cccc-4ccc-8ccc-cccccccccccc';          -- esperado: 1
--    Control rojo: con la línea `perform pg_catalog.pg_advisory_xact_lock(...)` comentada en la
--    función (create or replace) y repitiendo 1-3, el conteo da 2 y las dos sesiones imprimen uuid.
--
-- 4) Limpiar como postgres (consultas_llm cae en cascada con el proyecto):
--      delete from public.proyectos where id = 'dddddddd-dddd-4ddd-8ddd-dddddddddddd';
--      delete from auth.users where id = 'cccccccc-cccc-4ccc-8ccc-cccccccccccc';
-- ---------------------------------------------------------------------------------------------

\set ON_ERROR_STOP on

begin;

-- Idempotencia: segunda corrida de la migración dentro de la transacción, sin error.
\ir ../migrations/20261021150000_sp5_a09_cuota_atomica.sql
-- S033-P2: la de sp5 acaba de volver a crear la firma de 6 argumentos; la de sp8_pa032 la borra y
-- deja la de 7 (p_tope_fallidas default null), como en producción. Sin esto las llamadas de abajo
-- con 6 argumentos serían ambiguas («function is not unique»).
\ir ../migrations/20261111190000_sp8_pa032_cuota_fallida.sql

-- Ana y Beto, con un proyecto cada uno (como postgres, sin RLS).
insert into auth.users (id) values
  ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),
  ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb');
insert into public.proyectos (id, owner_id, nombre) values
  ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 'Proyecto de Ana'),
  ('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 'Proyecto de Beto');

-- Permisos de las funciones: anon y public sin execute; authenticated con execute.
do $$
begin
  assert not has_function_privilege('anon',
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)', 'execute'),
    'anon no debe poder ejecutar reservar_consulta_ia';
  assert not has_function_privilege('anon',
    'public.cerrar_consulta_ia(uuid, integer, integer, numeric, integer, text)', 'execute'),
    'anon no debe poder ejecutar cerrar_consulta_ia';
  assert has_function_privilege('authenticated',
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)', 'execute'),
    'authenticated debe poder ejecutar reservar_consulta_ia';
  assert has_function_privilege('authenticated',
    'public.cerrar_consulta_ia(uuid, integer, integer, numeric, integer, text)', 'execute'),
    'authenticated debe poder ejecutar cerrar_consulta_ia';
  assert not has_table_privilege('authenticated', 'public.consultas_llm', 'delete'),
    'authenticated no debe poder borrar consultas';
  assert not has_column_privilege('authenticated', 'public.consultas_llm', 'owner_id', 'update'),
    'authenticated no debe poder cambiar owner_id';
  assert not has_column_privilege('authenticated', 'public.consultas_llm', 'creada_en', 'update'),
    'authenticated no debe poder cambiar creada_en';
  assert (select prosecdef from pg_proc where oid =
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)'::regprocedure) = false,
    'reservar_consulta_ia debe ser security invoker';
  assert (select prosecdef from pg_proc where oid =
    'public.cerrar_consulta_ia(uuid, integer, integer, numeric, integer, text)'::regprocedure) = false,
    'cerrar_consulta_ia debe ser security invoker';
end $$;

-- --- anon no puede ejecutar las funciones -----------------------------------------------------
set local role anon;
do $$
begin
  begin
    perform public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
      'determinista-v1', 5, now() - interval '1 hour', now() + interval '1 hour');
    assert false, 'anon ejecutó reservar_consulta_ia';
  exception when insufficient_privilege then
    null;
  end;
  begin
    perform public.cerrar_consulta_ia(gen_random_uuid(), 0, 0, 0, 0, 'completada');
    assert false, 'anon ejecutó cerrar_consulta_ia';
  exception when insufficient_privilege then
    null;
  end;
end $$;
reset role;

-- --- Sin sesión (authenticated sin sub): excepción --------------------------------------------
set local role authenticated;
select set_config('request.jwt.claim.sub', '', true);
do $$
begin
  begin
    perform public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
      'determinista-v1', 5, now() - interval '1 hour', now() + interval '1 hour');
    assert false, 'reservar sin sesión no debe funcionar';
  exception when insufficient_privilege then
    null;
  end;
end $$;

-- --- Ana: límite 1 -> la primera reserva da id, la segunda null ---------------------------------
select set_config('request.jwt.claim.sub', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', true);
do $$
declare
  v_primera uuid;
  v_segunda uuid;
  v_fila    public.consultas_llm;
begin
  v_primera := public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour');
  assert v_primera is not null, 'la primera reserva con límite 1 debe dar un id';

  v_segunda := public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour');
  assert v_segunda is null, 'la segunda reserva con límite 1 debe dar null';

  assert (select count(*) from public.consultas_llm) = 1, 'Ana debe tener exactamente 1 fila';
  select * into v_fila from public.consultas_llm where id = v_primera;
  assert v_fila.resultado = 'en_curso', 'la reserva nace en_curso';
  assert v_fila.owner_id = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 'la reserva es de Ana';
  assert (v_fila.tokens_entrada, v_fila.tokens_salida, v_fila.costo_estimado, v_fila.duracion_ms)
         = (0, 0, 0::numeric, 0), 'la reserva nace con consumo en 0';

  -- Límite 0: nunca reserva.
  assert public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 0, now() - interval '1 hour', now() + interval '1 hour') is null,
    'con límite 0 no se reserva';

  -- Una ventana que no incluye la fila de hoy no la cuenta: con límite 1 vuelve a reservar.
  -- (Se crea y se deshace dentro de un subbloque para no alterar las cuentas de abajo.)
  begin
    assert public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
      'determinista-v1', 1, now() - interval '2 days', now() - interval '1 day') is not null,
      'una ventana de ayer no debe contar la reserva de hoy';
    raise exception 'deshacer' using errcode = 'P0001';
  exception when sqlstate 'P0001' then
    null;
  end;
  assert (select count(*) from public.consultas_llm) = 1, 'el subbloque se deshizo';

  -- Proyecto ajeno: la política de insert lo rechaza.
  begin
    perform public.reservar_consulta_ia('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'simulado',
      'determinista-v1', 10, now() - interval '1 hour', now() + interval '1 hour');
    assert false, 'Ana no debe poder reservar en el proyecto de Beto';
  exception when insufficient_privilege then
    null;
  end;

  -- Límite negativo y ventana invertida: error de parámetro.
  begin
    perform public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
      'determinista-v1', -1, now() - interval '1 hour', now() + interval '1 hour');
    assert false, 'un límite negativo debe fallar';
  exception when invalid_parameter_value then
    null;
  end;
  begin
    perform public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
      'determinista-v1', 5, now() + interval '1 hour', now() - interval '1 hour');
    assert false, 'una ventana invertida debe fallar';
  exception when invalid_parameter_value then
    null;
  end;

  perform set_config('prueba.reserva_ana', v_primera::text, true);
end $$;

-- --- Beto: no ve ni cierra la de Ana; su cuota es aparte ---------------------------------------
select set_config('request.jwt.claim.sub', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', true);
do $$
declare
  v_ana uuid := current_setting('prueba.reserva_ana')::uuid;
  v_cambiadas integer;
begin
  assert (select count(*) from public.consultas_llm where id = v_ana) = 0,
    'Beto no debe ver la reserva de Ana';
  assert public.cerrar_consulta_ia(v_ana, 1, 1, 0, 1, 'completada') = false,
    'Beto no debe poder cerrar la reserva de Ana';

  update public.consultas_llm set resultado = 'completada' where id = v_ana;
  get diagnostics v_cambiadas = row_count;
  assert v_cambiadas = 0, 'Beto no debe poder actualizar la fila de Ana';

  assert public.reservar_consulta_ia('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour') is not null,
    'la cuota de Beto no depende de las consultas de Ana';
end $$;

-- --- Ana: cierra su reserva una vez; no se cierra dos veces; no se cierra como en_curso --------
select set_config('request.jwt.claim.sub', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', true);
do $$
declare
  v_ana  uuid := current_setting('prueba.reserva_ana')::uuid;
  v_fila public.consultas_llm;
  v_cambiadas integer;
begin
  begin
    perform public.cerrar_consulta_ia(v_ana, 1, 1, 0, 1, 'en_curso');
    assert false, 'no se debe poder cerrar como en_curso';
  exception when invalid_parameter_value then
    null;
  end;

  assert public.cerrar_consulta_ia(v_ana, 120, 80, 0.0004, 250, 'completada') = true,
    'Ana debe poder cerrar su reserva en curso';
  select * into v_fila from public.consultas_llm where id = v_ana;
  assert (v_fila.tokens_entrada, v_fila.tokens_salida, v_fila.costo_estimado, v_fila.duracion_ms,
          v_fila.resultado) = (120, 80, 0.0004::numeric, 250, 'completada'),
    'el cierre debe anotar tokens, costo, duración y resultado';

  assert public.cerrar_consulta_ia(v_ana, 999, 999, 9, 999, 'error: X') = false,
    'una fila cerrada no se vuelve a cerrar';
  select * into v_fila from public.consultas_llm where id = v_ana;
  assert v_fila.tokens_entrada = 120, 'el segundo cierre no cambió nada';

  -- Directo por la tabla: una fila cerrada no se reabre (la política exige en_curso en using).
  update public.consultas_llm set resultado = 'en_curso' where id = v_ana;
  get diagnostics v_cambiadas = row_count;
  assert v_cambiadas = 0, 'una fila cerrada no se puede reabrir';

  -- La fila cerrada sigue contando: con límite 1, Ana no reserva otra.
  assert public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour') is null,
    'la consulta cerrada sigue contando para la cuota';

  -- Columnas que nadie puede cambiar ni borrar: error de permisos.
  begin
    update public.consultas_llm set owner_id = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb' where id = v_ana;
    assert false, 'no se debe poder cambiar owner_id';
  exception when insufficient_privilege then
    null;
  end;
  begin
    update public.consultas_llm set creada_en = now() - interval '2 days' where id = v_ana;
    assert false, 'no se debe poder cambiar creada_en';
  exception when insufficient_privilege then
    null;
  end;
  begin
    delete from public.consultas_llm where id = v_ana;
    assert false, 'no se debe poder borrar una consulta';
  exception when insufficient_privilege then
    null;
  end;
end $$;

reset role;

rollback;
