-- S033-P2 · PA-032.2 · ADR-0012: una consulta de IA que falla no descuenta cuota.
--
-- Decisión de Luis (10-nov 21:13 y 11-nov 13:11):
--   * NO cuenta contra la cuota diaria una consulta cuyo resultado empieza con 'error:' (proveedor
--     caído, tiempo agotado, error interno, respuesta inválida del modelo). La fila se conserva: el
--     registro de intentos sirve para medir.
--   * SÍ cuentan 'en_curso' (también la reserva huérfana: la API se cayó entre reservar y cerrar),
--     'cancelada' y toda 'completada…' (incluida 'completada; consumo no medido: …').
--   * Tope de fallidas: si el usuario ya tiene p_tope_fallidas filas 'error:' en la ventana, la
--     reserva NO se hace y no se llama al proveedor. La función levanta sqlstate PT429 (PostgREST lo
--     devuelve como HTTP 429 con "code":"PT429"); la API lo convierte en su 429 propio
--     («Hoy hubo demasiados intentos fallidos con la IA. Vuelve a intentarlo mañana.»).
--
-- La garantía de SP5-A09 se conserva: la reserva sigue antes de la llamada, bajo el mismo
-- pg_advisory_xact_lock por usuario; los dos conteos (las que cuentan y las fallidas) se toman
-- después del candado.
--
-- Firma: se añade p_tope_fallidas con default null (= sin tope) y se borra la firma de 6
-- argumentos. Por qué así y no una función nueva:
--   * queda UNA sola reservar_consulta_ia, con una sola definición de qué cuenta;
--   * la API anterior (llama con 6 argumentos con nombre) sigue funcionando contra esta función
--     durante la ventana entre aplicar la migración y desplegar la API nueva: el default cubre el
--     argumento que no manda (sin tope) y ya cuenta con la regla nueva;
--   * dejar las dos firmas haría ambigua una llamada con 6 argumentos (PGRST203 / "function is not
--     unique"), por eso la vieja se borra aquí mismo.
-- ORDEN DE DESPLIEGUE: esta migración ANTES que la API de S033-P2. La API nueva manda
-- p_tope_fallidas; contra la función vieja PostgREST respondería 404 (PGRST202) y todas las rutas
-- de IA darían 503. Render despliega solo al integrar a develop: aplicar esto antes del merge.
--
-- Depende de 20261007183000_sp3_a08_aceptaciones_consultas.sql (consultas_llm y sus políticas) y
-- de 20261021150000_sp5_a09_cuota_atomica.sql (la versión anterior de la función; cerrar_consulta_ia
-- no cambia). No toca la tabla, sus columnas, sus grants ni sus políticas.
-- Idempotente: se puede correr dos veces seguidas sin error y deja el mismo estado.

-- ---------------------------------------------------------------------------
-- consulta_ia_cuenta: ÚNICA definición en la base de «esta consulta cuenta contra la cuota».
-- La misma regla vive en app/ia/candado.py (consulta_cuenta) y en el filtro de PostgREST de
-- app/supabase.py (resultado=not.like.error:*). Un resultado nulo (la columna es not null; es
-- solo por si acaso) cuenta: ante la duda se gasta, no se regala.
-- ---------------------------------------------------------------------------
create or replace function public.consulta_ia_cuenta(p_resultado text)
returns boolean
language sql
immutable
set search_path = ''
as $$
  select coalesce(p_resultado not like 'error:%', true);
$$;

-- ---------------------------------------------------------------------------
-- reservar_consulta_ia (v2): cuenta y registra en un solo paso. Devuelve el id de la fila
-- reservada; null si el usuario ya usó p_limite consultas que cuentan con p_desde <= creada_en <
-- p_hasta; sqlstate PT429 si ya tiene p_tope_fallidas consultas 'error:' en esa ventana.
-- ---------------------------------------------------------------------------
drop function if exists public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz);

create or replace function public.reservar_consulta_ia(
  p_proyecto_id   uuid,
  p_proveedor     text,
  p_modelo        text,
  p_limite        integer,
  p_desde         timestamptz,
  p_hasta         timestamptz,
  p_tope_fallidas integer default null
)
returns uuid
language plpgsql
volatile
security invoker
set search_path = ''
as $$
declare
  v_usuario  uuid := auth.uid();
  v_usadas   integer;
  v_fallidas integer;
  v_id       uuid;
begin
  if v_usuario is null then
    raise exception 'reservar_consulta_ia requiere una sesión' using errcode = '42501';
  end if;
  if p_limite is null or p_limite < 0 then
    raise exception 'p_limite debe ser un entero mayor o igual a 0' using errcode = '22023';
  end if;
  if p_desde is null or p_hasta is null or p_desde >= p_hasta then
    raise exception 'p_desde debe ser anterior a p_hasta' using errcode = '22023';
  end if;
  if p_tope_fallidas is not null and p_tope_fallidas < 1 then
    raise exception 'p_tope_fallidas debe ser null o un entero mayor o igual a 1' using errcode = '22023';
  end if;

  -- Un candado por usuario hasta el final de la transacción: dos reservas del mismo usuario se
  -- forman; las de usuarios distintos no se esperan (salvo colisión del hash, que solo serializa).
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(v_usuario::text, 0));

  -- En read committed este conteo toma su foto después de obtener el candado: ya ve la fila que
  -- insertó (y la que cerró) la reserva anterior, porque esa transacción terminó para soltarlo.
  select count(*) filter (where public.consulta_ia_cuenta(c.resultado)),
         count(*) filter (where not public.consulta_ia_cuenta(c.resultado))
    into v_usadas, v_fallidas
    from public.consultas_llm c
   where c.owner_id = v_usuario
     and c.creada_en >= p_desde
     and c.creada_en < p_hasta;

  if v_usadas >= p_limite then
    return null;
  end if;

  if p_tope_fallidas is not null and v_fallidas >= p_tope_fallidas then
    -- PT429: PostgREST responde HTTP 429 con este sqlstate en "code". Nada se inserta.
    raise exception 'ia_intentos_agotados' using errcode = 'PT429';
  end if;

  -- La política consultas_llm_insert_dueno sigue aplicando: el proyecto debe ser del usuario.
  insert into public.consultas_llm (
    owner_id, proyecto_id, proveedor, modelo,
    tokens_entrada, tokens_salida, costo_estimado, duracion_ms, resultado
  )
  values (
    v_usuario, p_proyecto_id, p_proveedor, p_modelo,
    0, 0, 0, 0, 'en_curso'
  )
  returning id into v_id;

  return v_id;
end;
$$;

-- Solo usuarios con sesión. Supabase da execute por defecto a anon en las funciones nuevas de
-- public; se revoca explícitamente (también de public, de donde lo heredaría cualquier rol).
revoke execute on function public.consulta_ia_cuenta(text) from public, anon;
revoke execute on function public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)
  from public, anon;
grant execute on function public.consulta_ia_cuenta(text) to authenticated;
grant execute on function public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer)
  to authenticated;

-- PostgREST recarga su caché de esquema (Supabase también lo hace solo tras un DDL).
notify pgrst, 'reload schema';

-- ---------------------------------------------------------------------------
-- REVERSA (no se ejecuta): deja la base como después de SP5-A09. Revertir solo junto con la API
-- anterior a S033-P2 (la nueva manda p_tope_fallidas).
-- ---------------------------------------------------------------------------
-- drop function if exists public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz, integer);
-- drop function if exists public.consulta_ia_cuenta(text);
-- \ir 20261021150000_sp5_a09_cuota_atomica.sql   -- vuelve a crear la firma de 6 argumentos
