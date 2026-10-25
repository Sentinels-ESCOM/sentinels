-- SP5-A09.1: la cuota diaria de consultas al modelo (RN-04) se cuenta en la base en una sola
-- operación. Hasta SP3-A08 la API contaba (HEAD) y, después de llamar al proveedor, registraba
-- (POST): dos consultas simultáneas del mismo usuario pasaban las dos aunque solo quedara una.
--
-- Ahora la API llama, antes de consultar al modelo, a reservar_consulta_ia: toma un candado por
-- usuario, cuenta sus consultas del día y, si queda cuota, inserta la fila en el mismo paso. La
-- segunda petición espera el candado y ya ve la fila de la primera. Al terminar, la API cierra la
-- fila con cerrar_consulta_ia (tokens, duración y resultado).
--
-- Una fila que se queda 'en_curso' (la API se cayó entre reservar y cerrar) SIGUE CONTANDO para la
-- cuota: se prefiere gastar una consulta del usuario a regalar una consulta al proveedor.
--
-- Las dos funciones son security invoker: corren con los permisos y la RLS del usuario que llama
-- (la API usa siempre el token del usuario, nunca service_role). El límite lo pasa la API
-- (LLM_CUOTA_DIARIA_POR_USUARIO); llamar a la función directamente con otro límite solo reserva
-- filas propias, no consulta al modelo.
--
-- Depende de 20261007183000_sp3_a08_aceptaciones_consultas.sql (tabla consultas_llm).
-- Idempotente: se puede correr dos veces seguidas sin error.

-- ---------------------------------------------------------------------------
-- Cierre de una consulta reservada: solo las columnas de cierre, solo filas propias en curso.
-- Sin delete para nadie y sin update de owner_id, proyecto_id, proveedor, modelo ni creada_en
-- (si el usuario pudiera borrarlas o moverlas de día, reiniciaría su propia cuota).
-- ---------------------------------------------------------------------------
grant update (tokens_entrada, tokens_salida, costo_estimado, duracion_ms, resultado)
  on public.consultas_llm to authenticated;

drop policy if exists "consultas_llm_update_cerrar_dueno" on public.consultas_llm;
create policy "consultas_llm_update_cerrar_dueno" on public.consultas_llm
  for update to authenticated
  using ((select auth.uid()) = owner_id and resultado = 'en_curso')
  with check ((select auth.uid()) = owner_id and resultado <> 'en_curso');

-- ---------------------------------------------------------------------------
-- reservar_consulta_ia: cuenta y registra en un solo paso. Devuelve el id de la fila reservada,
-- o null si el usuario ya usó p_limite consultas con p_desde <= creada_en < p_hasta.
-- ---------------------------------------------------------------------------
create or replace function public.reservar_consulta_ia(
  p_proyecto_id uuid,
  p_proveedor   text,
  p_modelo      text,
  p_limite      integer,
  p_desde       timestamptz,
  p_hasta       timestamptz
)
returns uuid
language plpgsql
volatile
security invoker
set search_path = ''
as $$
declare
  v_usuario uuid := auth.uid();
  v_usadas  integer;
  v_id      uuid;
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

  -- Un candado por usuario hasta el final de la transacción: dos reservas del mismo usuario se
  -- forman; las de usuarios distintos no se esperan (salvo colisión del hash, que solo serializa).
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(v_usuario::text, 0));

  -- En read committed este conteo toma su foto después de obtener el candado: ya ve la fila que
  -- insertó la reserva anterior, porque esa transacción terminó para soltarlo.
  select count(*) into v_usadas
    from public.consultas_llm c
   where c.owner_id = v_usuario
     and c.creada_en >= p_desde
     and c.creada_en < p_hasta;

  if v_usadas >= p_limite then
    return null;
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

-- ---------------------------------------------------------------------------
-- cerrar_consulta_ia: anota tokens, costo, duración y resultado de una reserva propia que sigue
-- 'en_curso'. Devuelve true si cerró una fila; false si no existe, es de otro usuario o ya estaba
-- cerrada (una fila cerrada no se vuelve a cerrar).
-- ---------------------------------------------------------------------------
create or replace function public.cerrar_consulta_ia(
  p_id             uuid,
  p_tokens_entrada integer,
  p_tokens_salida  integer,
  p_costo_estimado numeric,
  p_duracion_ms    integer,
  p_resultado      text
)
returns boolean
language plpgsql
volatile
security invoker
set search_path = ''
as $$
declare
  v_usuario  uuid := auth.uid();
  v_cerradas integer;
begin
  if v_usuario is null then
    raise exception 'cerrar_consulta_ia requiere una sesión' using errcode = '42501';
  end if;
  if p_resultado is null or pg_catalog.btrim(p_resultado) = '' or p_resultado = 'en_curso' then
    raise exception 'p_resultado no puede ser vacío ni en_curso' using errcode = '22023';
  end if;

  update public.consultas_llm c
     set tokens_entrada = p_tokens_entrada,
         tokens_salida  = p_tokens_salida,
         costo_estimado = p_costo_estimado,
         duracion_ms    = p_duracion_ms,
         resultado      = p_resultado
   where c.id = p_id
     and c.owner_id = v_usuario
     and c.resultado = 'en_curso';

  get diagnostics v_cerradas = row_count;
  return v_cerradas > 0;
end;
$$;

-- Solo usuarios con sesión. Supabase da execute por defecto a anon en las funciones nuevas de
-- public; se revoca explícitamente (también de public, de donde lo heredaría cualquier rol).
revoke execute on function public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz)
  from public, anon;
revoke execute on function public.cerrar_consulta_ia(uuid, integer, integer, numeric, integer, text)
  from public, anon;
grant execute on function public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz)
  to authenticated;
grant execute on function public.cerrar_consulta_ia(uuid, integer, integer, numeric, integer, text)
  to authenticated;

-- ---------------------------------------------------------------------------
-- REVERSA (no se ejecuta): deja la base como después de SP3-A08. La API de este cambio deja de
-- funcionar sin las funciones; revertir solo junto con la API anterior.
-- ---------------------------------------------------------------------------
-- drop function if exists public.cerrar_consulta_ia(uuid, integer, integer, numeric, integer, text);
-- drop function if exists public.reservar_consulta_ia(uuid, text, text, integer, timestamptz, timestamptz);
-- drop policy if exists "consultas_llm_update_cerrar_dueno" on public.consultas_llm;
-- revoke update (tokens_entrada, tokens_salida, costo_estimado, duracion_ms, resultado)
--   on public.consultas_llm from authenticated;
