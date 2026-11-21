-- Prueba de la migración 20261121120000_sp9_a04_administracion.sql (SP9-A04.1, RF-28).
--
-- La corre el auditor en su Postgres; no toca Supabase. Autocontenida: todo va dentro de
-- begin ... rollback y no deja nada. Cada afirmación es un `assert` en un bloque `do`: si una falla,
-- psql se detiene con el mensaje de esa afirmación. Los esperados están escritos a mano. Además
-- imprime los CONTEOS de la prueba de dos cuentas (evidencia de A04.1).
--
-- Supone (igual que sp8_a32_versiones_codigo.sql):
--   * Los roles `authenticated` y `anon`, la tabla auth.users y un `auth.uid()` que lee
--     `request.jwt.claim.sub`.
--   * Que se corre como un rol que puede hacer `set role` a los dos (postgres).
--
-- Uso (desde la raíz del repo):
--   psql "$DB" -v ON_ERROR_STOP=1 -f supabase/tests/sp9_a04_administracion.sql
-- Esperado: imprime los conteos (Ana 1 fila, Beto 0 filas, update de Beto 0 filas) y termina en
-- ROLLBACK sin ningún error.
--
-- Control rojo (para el auditor): con la política configuracion_select_admin cambiada a
-- `using (true)`, el bloque de Beto falla en 'Beto no es administrador: debe ver 0 filas'.

\set ON_ERROR_STOP on

begin;

-- Idempotencia: dos corridas seguidas de la migración dentro de la transacción, sin error.
\ir ../migrations/20261121120000_sp9_a04_administracion.sql
\ir ../migrations/20261121120000_sp9_a04_administracion.sql

-- Ana (administradora) y Beto (no), como postgres, sin RLS.
insert into auth.users (id) values
  ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),
  ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb');
insert into public.administradores (usuario_id) values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa');

-- --- Forma: tablas, función y permisos ----------------------------------------------------------
do $$
begin
  assert (select relrowsecurity from pg_class where oid = 'public.administradores'::regclass),
    'administradores debe tener RLS';
  assert (select relrowsecurity from pg_class where oid = 'public.configuracion'::regclass),
    'configuracion debe tener RLS';
  assert (select prosecdef from pg_proc where oid =
    'public.configuracion_vigente()'::regprocedure) = true,
    'configuracion_vigente debe ser security definer';
  assert (select proconfig from pg_proc where oid =
    'public.configuracion_vigente()'::regprocedure) = array['search_path=""'],
    'configuracion_vigente debe fijar search_path vacío';
  assert not has_function_privilege('anon', 'public.configuracion_vigente()', 'execute'),
    'anon no debe poder ejecutar configuracion_vigente';
  assert has_function_privilege('authenticated', 'public.configuracion_vigente()', 'execute'),
    'authenticated debe poder ejecutar configuracion_vigente';
  assert not has_table_privilege('anon', 'public.configuracion', 'select'),
    'anon no debe leer configuracion';
  assert not has_table_privilege('authenticated', 'public.configuracion', 'delete'),
    'authenticated no debe poder borrar la configuración';
  assert not has_table_privilege('authenticated', 'public.administradores', 'insert'),
    'authenticated no debe poder nombrarse administrador';
end $$;

-- --- Ana (administradora): escribe y lee la única fila ------------------------------------------
set local role authenticated;
select set_config('request.jwt.claim.sub', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', true);

insert into public.configuracion (id, consultas_ia_por_dia, reglas_apagadas, proveedor)
values (1, 5, '{ruff E501}', 'claude');

select 'Ana (administradora) ve filas de configuracion' as prueba, count(*) as filas
  from public.configuracion;

do $$
declare
  v_filas integer;
begin
  assert (select count(*) from public.configuracion) = 1, 'Ana es administradora: ve 1 fila';
  assert (select count(*) from public.administradores) = 1, 'Ana ve su propia fila de administradores';
  update public.configuracion set consultas_ia_por_dia = 6 where id = 1;
  get diagnostics v_filas = row_count;
  assert v_filas = 1, 'el update de Ana afecta 1 fila';

  begin
    update public.configuracion set proveedor = 'simulado' where id = 1;
    assert false, 'simulado no se debe poder elegir';
  exception when check_violation then
    null;
  end;
end $$;

-- --- Beto (no es administrador): RLS no da error, da cero ---------------------------------------
select set_config('request.jwt.claim.sub', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', true);

select 'Beto (no administrador) ve filas de configuracion' as prueba, count(*) as filas
  from public.configuracion;

do $$
declare
  v_filas integer;
  v_vigente record;
begin
  assert (select count(*) from public.configuracion) = 0,
    'Beto no es administrador: debe ver 0 filas';
  assert (select count(*) from public.administradores) = 0,
    'Beto no debe ver la fila de administradores de Ana';

  update public.configuracion set consultas_ia_por_dia = 999 where id = 1;
  get diagnostics v_filas = row_count;
  raise notice 'update de Beto sobre configuracion: % filas', v_filas;
  assert v_filas = 0, 'el update de Beto debe afectar 0 filas';

  begin
    insert into public.configuracion (id, consultas_ia_por_dia) values (1, 999);
    assert false, 'Beto no debe poder insertar la configuración';
  exception when insufficient_privilege or unique_violation then
    -- 42501 (RLS) es lo esperado; unique_violation tampoco escribe nada.
    null;
  end;

  -- Lo que Beto sí puede saber: los tres valores vigentes, por la función.
  select * into v_vigente from public.configuracion_vigente();
  assert v_vigente.consultas_ia_por_dia = 6, 'Beto lee la cuota vigente (6) por la función';
  assert v_vigente.reglas_apagadas = array['ruff E501'], 'Beto lee las reglas apagadas';
  assert v_vigente.proveedor = 'claude', 'Beto lee el proveedor vigente';
end $$;

select 'Beto lee por configuracion_vigente()' as prueba, *
  from public.configuracion_vigente();

-- --- Sin sesión (anon): ni la función -----------------------------------------------------------
reset role;
set local role anon;
select set_config('request.jwt.claim.sub', '', true);
do $$
begin
  begin
    perform * from public.configuracion_vigente();
    assert false, 'anon no debe poder llamar configuracion_vigente';
  exception when insufficient_privilege then
    null;
  end;
end $$;

-- --- Como postgres: Beto no cambió nada y el sello es de Ana -------------------------------------
reset role;
do $$
begin
  assert (select consultas_ia_por_dia from public.configuracion where id = 1) = 6,
    'la cuota sigue en 6: el update de Beto no pasó';
  assert (select actualizado_por from public.configuracion where id = 1)
    = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',
    'el sello de quién cambió es de Ana (lo pone la base)';
end $$;

rollback;
