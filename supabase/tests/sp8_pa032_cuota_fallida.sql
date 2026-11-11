-- Prueba de la migración 20261111190000_sp8_pa032_cuota_fallida.sql (S033-P2, PA-032.2, ADR-0012).
--
-- La corre el auditor en su Postgres; no toca Supabase. Autocontenida: todo va dentro de
-- begin ... rollback y no deja nada. Cada afirmación es un `assert` en un bloque `do`: si una falla,
-- psql se detiene con el mensaje de esa afirmación. Los esperados están escritos a mano.
--
-- Supone (igual que sp5_a09_cuota_atomica.sql):
--   * Las migraciones 20261003201138_sp2_a05, 20261007183000_sp3_a08, 20261021150000_sp5_a09 y
--     20261111190000_sp8_pa032 ya aplicadas (la de sp8_pa032 se vuelve a correr dos veces abajo
--     para comprobar que es idempotente).
--   * Los roles `authenticated` y `anon`, y un `auth.uid()` que lee `request.jwt.claim.sub`.
--   * Que se corre como un rol que puede hacer `set role` a los dos (postgres).
--
-- Uso (desde la raíz del repo):
--   psql "$DB" -v ON_ERROR_STOP=1 -f supabase/tests/sp8_pa032_cuota_fallida.sql
-- Esperado: termina en ROLLBACK sin ningún error.
--
-- Control rojo (para el auditor): con la versión de sp5 de la función (sin el filtro), el bloque
-- «Ana: sus 3 fallidas no llenan la cuota» falla en 'las fallidas de Ana no cuentan contra su
-- límite' y el de Beto falla en 'con 20 fallidas no se reserva aunque haya cuota'.

\set ON_ERROR_STOP on

begin;

-- Idempotencia: dos corridas seguidas de la migración dentro de la transacción, sin error.
\ir ../migrations/20261111190000_sp8_pa032_cuota_fallida.sql
\ir ../migrations/20261111190000_sp8_pa032_cuota_fallida.sql

-- Ana y Beto, con un proyecto cada uno (como postgres, sin RLS).
insert into auth.users (id) values
  ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),
  ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb');
insert into public.proyectos (id, owner_id, nombre) values
  ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 'Proyecto de Ana'),
  ('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 'Proyecto de Beto');

-- Historial del día, sembrado como postgres: Ana 3 fallidas; Beto 20 fallidas.
insert into public.consultas_llm (owner_id, proyecto_id, proveedor, modelo, duracion_ms, resultado)
select 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 'a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'gemini', 'g',
       5, 'error: ProviderUnavailableError'
  from generate_series(1, 3);
insert into public.consultas_llm (owner_id, proyecto_id, proveedor, modelo, duracion_ms, resultado)
select 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 'b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'gemini', 'g',
       5, 'error: TimeoutError'
  from generate_series(1, 20);

-- --- Forma de las funciones ------------------------------------------------------------------
do $$
begin
  -- La firma de 6 argumentos ya no existe (si existiera, una llamada de 6 argumentos sería ambigua).
  assert to_regprocedure(
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz)') is null,
    'la firma de 6 argumentos debe haberse borrado';
  assert to_regprocedure(
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)') is not null,
    'debe existir la firma de 7 argumentos';
  assert (select prosecdef from pg_proc where oid =
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)'::regprocedure) = false,
    'reservar_consulta_ia debe seguir siendo security invoker';
  assert (select proconfig from pg_proc where oid =
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)'::regprocedure)
    = array['search_path=""'],
    'reservar_consulta_ia debe fijar search_path vacío';
  assert (select provolatile from pg_proc where oid = 'public.consulta_ia_cuenta(text)'::regprocedure) = 'i',
    'consulta_ia_cuenta debe ser immutable';
  assert (select prosecdef from pg_proc where oid = 'public.consulta_ia_cuenta(text)'::regprocedure) = false,
    'consulta_ia_cuenta debe ser security invoker';

  assert not has_function_privilege('anon',
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)', 'execute'),
    'anon no debe poder ejecutar reservar_consulta_ia';
  assert not has_function_privilege('anon', 'public.consulta_ia_cuenta(text)', 'execute'),
    'anon no debe poder ejecutar consulta_ia_cuenta';
  assert has_function_privilege('authenticated',
    'public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)', 'execute'),
    'authenticated debe poder ejecutar reservar_consulta_ia';
  assert has_function_privilege('authenticated', 'public.consulta_ia_cuenta(text)', 'execute'),
    'authenticated debe poder ejecutar consulta_ia_cuenta';

  -- La tabla no cambió: sin delete y sin update de owner_id ni creada_en para authenticated.
  assert not has_table_privilege('authenticated', 'public.consultas_llm', 'delete'),
    'authenticated no debe poder borrar consultas';
  assert not has_column_privilege('authenticated', 'public.consultas_llm', 'creada_en', 'update'),
    'authenticated no debe poder cambiar creada_en';
end $$;

-- --- Qué cuenta (la única definición) --------------------------------------------------------
do $$
begin
  assert public.consulta_ia_cuenta('en_curso') = true, 'en_curso cuenta';
  assert public.consulta_ia_cuenta('completada') = true, 'completada cuenta';
  assert public.consulta_ia_cuenta('completada; consumo no medido: KeyError') = true,
    'completada sin consumo medido cuenta';
  assert public.consulta_ia_cuenta('cancelada') = true, 'cancelada cuenta';
  assert public.consulta_ia_cuenta('error: ProviderUnavailableError') = false, 'error: no cuenta';
  assert public.consulta_ia_cuenta('error: sin_respuesta') = false, 'error: sin_respuesta no cuenta';
  assert public.consulta_ia_cuenta('Error: X') = true, 'solo el prefijo exacto error: deja de contar';
  assert public.consulta_ia_cuenta(null) = true, 'un resultado nulo cuenta (se gasta, no se regala)';
end $$;

-- --- anon no puede ejecutar la función nueva --------------------------------------------------
set local role anon;
do $$
begin
  begin
    perform public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
      'determinista-v1', 5, now() - interval '1 hour', now() + interval '1 hour', 20);
    assert false, 'anon ejecutó reservar_consulta_ia';
  exception when insufficient_privilege then
    null;
  end;
end $$;
reset role;

-- --- Ana: sus 3 fallidas no llenan la cuota; las de Beto no le cambian nada --------------------
set local role authenticated;
select set_config('request.jwt.claim.sub', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', true);
do $$
declare
  v_primera uuid;
  v_otra    uuid;
begin
  -- RLS: Ana solo ve sus 3 filas, no las 20 de Beto.
  assert (select count(*) from public.consultas_llm) = 3, 'Ana ve solo sus 3 fallidas';

  -- Límite 1 y tope 20: sus 3 fallidas no cuentan y las 20 de Beto no son suyas.
  v_primera := public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour', 20);
  assert v_primera is not null, 'las fallidas de Ana no cuentan contra su límite';
  assert (select count(*) from public.consultas_llm) = 4, 'Ana tiene 4 filas: 3 fallidas y 1 en curso';

  -- La reserva en curso SÍ cuenta (también si la API se cae y nunca se cierra): límite 1 lleno.
  assert public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour', 20) is null,
    'una reserva en_curso cuenta contra el límite';

  -- Se cierra como completada: sigue contando; con el límite lleno de completadas no se reserva.
  assert public.cerrar_consulta_ia(v_primera, 120, 80, 0.0004, 250, 'completada') = true,
    'Ana cierra su reserva';
  assert public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour', 20) is null,
    'con el límite lleno de completadas no se reserva';

  -- Una reserva que cierra como error deja de contar: con límite 2, se vuelve a reservar.
  v_otra := public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 2, now() - interval '1 hour', now() + interval '1 hour', 20);
  assert v_otra is not null, 'con límite 2 queda una';
  assert public.cerrar_consulta_ia(v_otra, null, null, null, 30, 'error: TimeoutError') = true,
    'Ana cierra la segunda como error';
  assert public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
    'determinista-v1', 2, now() - interval '1 hour', now() + interval '1 hour', 20) is not null,
    'la que cerró como error ya no cuenta: se vuelve a reservar con límite 2';

  -- Tope inválido: error de parámetro.
  begin
    perform public.reservar_consulta_ia('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'simulado',
      'determinista-v1', 5, now() - interval '1 hour', now() + interval '1 hour', 0);
    assert false, 'un tope de 0 debe fallar';
  exception when invalid_parameter_value then
    null;
  end;
end $$;

-- --- Beto: con 20 fallidas no se reserva aunque haya cuota; cancelada sí cuenta ----------------
select set_config('request.jwt.claim.sub', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', true);
do $$
declare
  v_reserva uuid;
begin
  assert (select count(*) from public.consultas_llm) = 20, 'Beto ve solo sus 20 fallidas';

  -- Tope 20 alcanzado: sqlstate PT429 y no se inserta nada, aunque el límite (10) sobre.
  begin
    perform public.reservar_consulta_ia('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'simulado',
      'determinista-v1', 10, now() - interval '1 hour', now() + interval '1 hour', 20);
    assert false, 'con 20 fallidas no se reserva aunque haya cuota';
  exception when sqlstate 'PT429' then
    null;
  end;
  assert (select count(*) from public.consultas_llm) = 20, 'la reserva negada no insertó nada';

  -- Con tope 21 (19 fallidas de margen) sí reserva. Subbloque que se deshace.
  begin
    assert public.reservar_consulta_ia('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'simulado',
      'determinista-v1', 10, now() - interval '1 hour', now() + interval '1 hour', 21) is not null,
      'por debajo del tope sí se reserva';
    raise exception 'deshacer' using errcode = 'P0001';
  exception when sqlstate 'P0001' then
    null;
  end;
  assert (select count(*) from public.consultas_llm) = 20, 'el subbloque se deshizo';

  -- Sin tope (p_tope_fallidas omitido = la API anterior): reserva con la regla nueva de conteo.
  v_reserva := public.reservar_consulta_ia('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour');
  assert v_reserva is not null, 'sin tope, las 20 fallidas no llenan el límite 1';

  -- Cancelada SÍ cuenta: cerrada como cancelada, el límite 1 queda lleno.
  assert public.cerrar_consulta_ia(v_reserva, null, null, null, 10, 'cancelada') = true,
    'Beto cierra su reserva como cancelada';
  assert public.reservar_consulta_ia('b1b1b1b1-b1b1-4b1b-8b1b-b1b1b1b1b1b1', 'simulado',
    'determinista-v1', 1, now() - interval '1 hour', now() + interval '1 hour') is null,
    'una cancelada cuenta contra el límite';
end $$;

reset role;

-- --- Negativa contando filas: lo de Beto no movió nada de Ana, y al revés ----------------------
do $$
begin
  assert (select count(*) from public.consultas_llm
           where owner_id = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa') = 6,
    'Ana: 3 fallidas sembradas + completada + error + en_curso = 6';
  assert (select count(*) from public.consultas_llm
           where owner_id = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
             and public.consulta_ia_cuenta(resultado)) = 2,
    'Ana: cuentan 2 (la completada y la en_curso)';
  assert (select count(*) from public.consultas_llm
           where owner_id = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb') = 21,
    'Beto: 20 fallidas sembradas + 1 cancelada = 21';
  assert (select count(*) from public.consultas_llm
           where owner_id = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb'
             and not public.consulta_ia_cuenta(resultado)) = 20,
    'Beto: sus 20 fallidas siguen ahí (el registro de intentos se conserva)';
end $$;

rollback;
