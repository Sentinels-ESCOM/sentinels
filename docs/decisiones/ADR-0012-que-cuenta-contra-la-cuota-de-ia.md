# ADR-0012 — Qué cuenta contra la cuota de IA

- **Estado:** propuesta (la decisión la tomó Luis el 10-nov 21:13 y el 11-nov 13:11; pasa a aceptada al integrarse tras la auditoría de S033-P2)
- **Fecha:** 2026-11-11 · **Decide:** Luis Fernando Martínez González · **Consultado:** no consta (decisión tomada en la sesión del coordinador) · **Informado:** Alma Jessica Toribio Segura (contrato v0.8 y SP8-A14: código `ia_intentos_agotados`), Plataforma (la web ya muestra el 429 y el 503), equipo Sentinels

## Contexto y problema
La cuota diaria de consultas al modelo (RN-04, `LLM_CUOTA_DIARIA_POR_USUARIO`, 20) se reserva en la base **antes** de llamar
al proveedor (SP5-A09, `reservar_consulta_ia`) y la fila se cierra después con su resultado. Hasta S033 el conteo tomaba
**todas** las filas del día. Medido en la web desplegada el 10-nov 20:54: 2 de 5 resúmenes que terminaron en «El servicio
externo no respondió» bajaron la cuota (15→14, 13→12) (PA-032.2). El usuario paga por una falla que no es suya. Fuerzas en
juego: la garantía «N simultáneas, R restantes» no se puede perder; el registro de intentos sirve para medir y no se debe
borrar; si fallar sale gratis, una falla que se repite (llave inválida, proveedor caído, el agente que nunca termina) puede
llamar al proveedor sin límite; y la regla tiene que ser la misma en la base, en la API y en `GET /cuota`.

## Opciones consideradas
1. **Dejarlo como está** (todo cuenta). Simple, pero cobra al usuario las fallas del servicio.
2. **Reservar después de la llamada** (contar solo lo que salió bien). Rompe la garantía de concurrencia de SP5-A09.
3. **Borrar la fila al fallar.** Pierde el registro de intentos y obliga a dar `delete` sobre `consultas_llm`, que hoy nadie
   tiene a propósito (el usuario podría reiniciar su cuota).
4. **Reservar igual, pero no contar los cierres «error: …»**, con un tope diario de fallidas para que fallar no sea gratis.

## Decisión
Elegimos **la opción 4**, porque es la única que conserva la garantía de concurrencia y el registro, y no cobra las fallas.
- **No cuenta:** una consulta cuyo `resultado` empieza con `error:` (proveedor caído, tiempo agotado, error interno, respuesta
  inválida del modelo). La explicación, que atrapa sus fallas y devuelve un estado, las cierra como `error: sin_respuesta` y
  `error: descartada`.
- **Sí cuenta:** `en_curso` (también la reserva huérfana), `cancelada`, toda `completada…` (incluida `completada; consumo no
  medido: …`) y cualquier otro resultado (p. ej. `sin_presupuesto`, «sin corrección»).
- **Tope de fallidas:** con `CUOTA_TOPE_FALLIDAS` (20 por omisión, mínimo 1) filas `error:` en el día, la reserva no se hace,
  no se llama al proveedor y la API responde **429** «Hoy hubo demasiados intentos fallidos con la IA. Vuelve a intentarlo
  mañana.» (motivo `ia_intentos_agotados`; se propone como código del contrato v0.8). La cuota agotada se revisa primero.
- **Una sola definición por capa:** `public.consulta_ia_cuenta(text)` en la base, `consulta_cuenta` en `candado.py` y el filtro
  `resultado=not.like.error:*` de PostgREST para `verificar_consulta` y `GET /cuota`.
- El día sigue siendo el de la Ciudad de México y el límite sigue siendo 20; la tabla y sus políticas no cambian.

## Consecuencias
- Bueno: el usuario no paga las caídas del proveedor; los intentos siguen en `consultas_llm` para medir.
- Malo: una consulta fallida **sí** pudo gastar tokens del proveedor (el agente que llega al tope de pasos hace hasta 6
  llamadas). Hasta 20 fallidas al día por usuario son gratis para él y no para el proyecto.
- Malo: la API nueva necesita la migración `20261111190000_sp8_pa032_cuota_fallida.sql` aplicada **antes** de desplegarse
  (manda `p_tope_fallidas`); al revés, todas las rutas de IA darían 503. La API anterior sí funciona con la migración nueva.
- Neutro: el texto de los cierres de la explicación cambia (`sin_respuesta` → `error: sin_respuesta`); nadie más lo lee.

## Comprobación
- API (`cd api && python -m pytest -q`): `tests/test_candado.py` (`test_error_del_proveedor_deja_la_reserva_cerrada_como_error_y_no_cuenta`,
  `test_tiempo_agotado_respuesta_invalida_y_error_interno_no_cuentan`, `test_cancelada_si_cuenta`,
  `test_completada_sin_consumo_medido_si_cuenta`, `test_una_reserva_que_nunca_se_cerro_sigue_contando`,
  `test_que_cuenta_contra_la_cuota`, `test_con_20_fallidas_la_21_da_429_propio_y_no_llama_al_proveedor`,
  `test_con_19_fallidas_si_llama_al_proveedor`, `test_verificar_consulta_niega_con_el_tope_antes_de_preparar_nada`);
  por ruta, `test_proveedor_caido…_con_cuota_1_no_gasta_la_consulta` en `test_agente_ruta.py`, `test_explicacion_ruta.py`,
  `test_correccion_ruta.py`, `test_contexto_ia.py`, `test_regla_ahora_ruta.py` y
  `test_g_proveedor_que_lanza_503_sin_su_texto_y_la_consulta_no_cuenta` en `test_alternativas_ruta.py`;
  `test_con_20_fallidas_hoy_la_21_da_429_propio_sin_llamar_al_proveedor` (`test_contexto_ia.py`);
  `test_dos_completadas_y_tres_fallidas_dan_usadas_2` (`test_cuota.py`); los filtros de PostgREST en `test_supabase_aceptacion.py`.
- Base: `supabase/tests/sp8_pa032_cuota_fallida.sql` (dos usuarios, `begin … rollback`; la corre el auditor).

## Evidencia
Medición del defecto: web desplegada, 10-nov 20:54 (coordinador, PA-032.2). Inspección del código: reporte S033-P1.
Suite de la API en la laptop de Luis, 11-nov, Python 3.11.9 (`api/.venv`), `python -m pytest -q`: antes 975 pasan, 3
saltadas (Docker y la imagen del entorno aislado); después **1018 pasan, 3 saltadas (las mismas), 0 fallan** (240.86 s). Las
pruebas nuevas y reescritas fallaron antes del cambio (19 en rutas por 429 en lugar de 503, por el texto del cierre y por
`usadas` = 5 en lugar de 2; las unitarias, al importar los nombres nuevos). La prueba de la base **no se ha corrido** (no hay
Postgres en la laptop): solo se validó su sintaxis con libpg_query (pglast 8.7), con un error sembrado como control rojo.
