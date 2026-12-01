-- Prueba de la migración 20261111200000_sp8_a32_versiones_codigo.sql (S033-P4, SP8-A32.1, ADR-0013).
--
-- La corre el auditor en su Postgres; no toca Supabase. Autocontenida: todo va dentro de
-- begin ... rollback y no deja nada. Cada afirmación es un `assert` en un bloque `do`: si una falla,
-- psql se detiene con el mensaje de esa afirmación. Los esperados están escritos a mano.
--
-- Supone (igual que sp8_pa032_cuota_fallida.sql):
--   * Las migraciones 20261003201138_sp2_a05 (proyectos), 20261010120000_sp3_a01 (archivos) y
--     20261111200000_sp8_a32 ya aplicadas (la de sp8_a32 se vuelve a correr dos veces abajo para
--     comprobar que es idempotente).
--   * Los roles `authenticated` y `anon`, y un `auth.uid()` que lee `request.jwt.claim.sub`.
--   * Que se corre como un rol que puede hacer `set role` a los dos (postgres).
--
-- Uso (desde la raíz del repo):
--   psql "$DB" -v ON_ERROR_STOP=1 -f supabase/tests/sp8_a32_versiones_codigo.sql
-- Esperado: termina en ROLLBACK sin ningún error.
--
-- Control rojo (para el auditor): con la línea `select p.version_codigo ... for update` cambiada
-- para no comparar la versión (borrar el `if v_version <> p_version_esperada`), el bloque «versión
-- vieja» falla en 'una versión esperada vieja debe dar PT409'.

\set ON_ERROR_STOP on

begin;

-- Idempotencia: dos corridas seguidas de la migración dentro de la transacción, sin error.
\ir ../migrations/20261111200000_sp8_a32_versiones_codigo.sql
\ir ../migrations/20261111200000_sp8_a32_versiones_codigo.sql

-- Ana y Beto, con un proyecto cada uno y código (como postgres, sin RLS). Ana tiene además un
-- proyecto vacío para la primera carga.
insert into auth.users (id) values
  ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),
  ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb');
insert into public.proyectos (id, owner_id, nombre) values
  ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 'Proyecto de Ana'),
  ('a2a2a2a2-a2a2-4a2a-8a2a-a2a2a2a2a2a2', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 'Vacío de Ana'),
  ('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 'Proyecto de Beto');
insert into public.archivos (proyecto_id, owner_id, ruta, lineas, contenido, analizable) values
  ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 'app.py', 1, 'x = 1', true),
  ('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 'beto.py', 1, 'b = 1', true);

-- --- Forma: columnas, tabla, funciones y permisos ---------------------------------------------
do $$
begin
  assert (select version_codigo from public.proyectos
           where id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1') = 1,
    'un proyecto empieza en la versión 1';
  assert (select origen from public.proyectos
           where id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1') is null,
    'origen empieza nulo';
  assert (select relrowsecurity from pg_class where oid = 'public.archivos_versiones'::regclass),
    'archivos_versiones debe tener RLS';

  assert (select prosecdef from pg_proc where oid =
    'public.guardar_archivo_editor(uuid, text, text, integer, integer)'::regprocedure) = false,
    'guardar_archivo_editor debe ser security invoker';
  assert (select proconfig from pg_proc where oid =
    'public.guardar_archivo_editor(uuid, text, text, integer, integer)'::regprocedure)
    = array['search_path=""'],
    'guardar_archivo_editor debe fijar search_path vacío';
  assert (select prosecdef from pg_proc where oid =
    'public.registrar_carga_codigo(uuid, text)'::regprocedure) = false,
    'registrar_carga_codigo debe ser security invoker';

  assert not has_function_privilege('anon',
    'public.guardar_archivo_editor(uuid, text, text, integer, integer)', 'execute'),
    'anon no debe poder ejecutar guardar_archivo_editor';
  assert not has_function_privilege('anon', 'public.registrar_carga_codigo(uuid, text)', 'execute'),
    'anon no debe poder ejecutar registrar_carga_codigo';
  assert has_function_privilege('authenticated',
    'public.guardar_archivo_editor(uuid, text, text, integer, integer)', 'execute'),
    'authenticated debe poder ejecutar guardar_archivo_editor';

  assert not has_table_privilege('anon', 'public.archivos_versiones', 'select'),
    'anon no debe leer archivos_versiones';
  assert has_table_privilege('authenticated', 'public.archivos_versiones', 'select'),
    'authenticated debe poder leer sus versiones';
  assert not has_table_privilege('authenticated', 'public.archivos_versiones', 'delete'),
    'authenticated no debe poder borrar versiones (el historial no se borra a mano)';
end $$;

-- --- anon no puede guardar --------------------------------------------------------------------
set local role anon;
do $$
begin
  begin
    perform public.guardar_archivo_editor('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'app.py', 'x = 9', 1, 1);
    assert false, 'anon ejecutó guardar_archivo_editor';
  exception when insufficient_privilege then
    null;
  end;
end $$;
reset role;

-- --- Ana guarda: versión nueva y copia de lo anterior ------------------------------------------
set local role authenticated;
select set_config('request.jwt.claim.sub', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', true);
do $$
declare
  v_nueva integer;
begin
  v_nueva := public.guardar_archivo_editor('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'app.py',
    E'x = 2\ny = 3', 2, 1);
  assert v_nueva = 2, 'guardar desde la versión 1 devuelve la versión 2';
  assert (select contenido from public.archivos where ruta = 'app.py') = E'x = 2\ny = 3',
    'archivos tiene el contenido nuevo';
  assert (select lineas from public.archivos where ruta = 'app.py') = 2, 'y sus líneas';
  assert (select version_codigo from public.proyectos
           where id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1') = 2, 'el proyecto sube a la versión 2';
  assert (select count(*) from public.archivos_versiones) = 1, 'hay exactamente una copia';
  assert (select (version, ruta, contenido, lineas) from public.archivos_versiones)
         = (1, 'app.py'::text, 'x = 1'::text, 1),
    'la copia es lo que había en la versión 1';

  -- Versión esperada vieja: PT409 y nada cambia.
  begin
    perform public.guardar_archivo_editor('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'app.py', 'x = 99', 1, 1);
    assert false, 'una versión esperada vieja debe dar PT409';
  exception when sqlstate 'PT409' then
    null;
  end;
  assert (select contenido from public.archivos where ruta = 'app.py') = E'x = 2\ny = 3',
    'el 409 no cambió el contenido';
  assert (select count(*) from public.archivos_versiones) = 1, 'el 409 no copió nada';

  -- Ruta que no existe: PT404 (el editor no crea archivos).
  begin
    perform public.guardar_archivo_editor('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'nuevo.py', 'z = 1', 1, 2);
    assert false, 'una ruta inexistente debe dar PT404';
  exception when sqlstate 'PT404' then
    null;
  end;

  -- El historial no se borra a mano.
  begin
    delete from public.archivos_versiones;
    assert false, 'Ana no debe poder borrar versiones';
  exception when insufficient_privilege then
    null;
  end;

  -- Carga sobre un proyecto con código: guarda el origen y sube la versión.
  assert public.registrar_carga_codigo('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', '  punto-de-venta.zip ') = 3,
    'una carga sobre código existente sube la versión';
  assert (select origen from public.proyectos
           where id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1') = 'punto-de-venta.zip',
    'el origen se guarda sin espacios';
  -- Primera carga de un proyecto vacío: la versión se queda en 1.
  assert public.registrar_carga_codigo('a2a2a2a2-a2a2-4a2a-8a2a-a2a2a2a2a2a2', repeat('x', 400)) = 1,
    'la primera carga es la versión 1';
  assert (select char_length(origen) from public.proyectos
           where id = 'a2a2a2a2-a2a2-4a2a-8a2a-a2a2a2a2a2a2') = 300,
    'un origen largo se recorta a 300';
end $$;

-- --- Beto: no ve, no guarda, no registra cargas en lo de Ana -----------------------------------
select set_config('request.jwt.claim.sub', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', true);
do $$
begin
  assert (select count(*) from public.archivos_versiones) = 0, 'Beto no ve las versiones de Ana';
  begin
    perform public.guardar_archivo_editor('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'app.py', 'robado = 1', 1, 3);
    assert false, 'Beto no debe poder guardar en el proyecto de Ana';
  exception when sqlstate 'PT404' then
    null;
  end;
  begin
    perform public.registrar_carga_codigo('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'robado.zip');
    assert false, 'Beto no debe poder registrar una carga en el proyecto de Ana';
  exception when sqlstate 'PT404' then
    null;
  end;
  -- Directo por la tabla: insertar una «versión» en el proyecto de Ana viola la política.
  begin
    insert into public.archivos_versiones (proyecto_id, owner_id, version, ruta, contenido)
    values ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 9, 'app.py', 'x');
    assert false, 'Beto no debe poder insertar versiones en el proyecto de Ana';
  exception when insufficient_privilege then
    null;
  end;
end $$;
reset role;

-- --- Negativa contando filas (como postgres): lo de Ana sigue exactamente igual -----------------
do $$
begin
  assert (select contenido from public.archivos
           where proyecto_id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1' and ruta = 'app.py') = E'x = 2\ny = 3',
    'Beto no cambió el contenido de Ana';
  assert (select version_codigo from public.proyectos
           where id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1') = 3,
    'Beto no cambió la versión de Ana';
  assert (select origen from public.proyectos
           where id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1') = 'punto-de-venta.zip',
    'Beto no cambió el origen de Ana';
  assert (select count(*) from public.archivos_versiones
           where proyecto_id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1') = 1,
    'Ana sigue con exactamente 1 copia';
  assert (select count(*) from public.archivos_versiones
           where owner_id = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb') = 0,
    'Beto no tiene ninguna versión';
  -- Borrar el proyecto se lleva su historial en cascada.
  delete from public.proyectos where id = 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1';
  assert (select count(*) from public.archivos_versiones) = 0, 'el historial se va con el proyecto';
end $$;

rollback;
