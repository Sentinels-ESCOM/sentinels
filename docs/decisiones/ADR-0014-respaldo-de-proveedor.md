# ADR-0014 — Proveedor de respaldo de la IA dentro de la aceptación del usuario

- **Estado:** propuesta (decisión de Luis el 2-dic-2026, S043-P1; pasa a aceptada al integrarse tras la auditoría)
- **Fecha:** 2026-12-02 · **Decide:** Luis Fernando Martínez González · **Consultado:** no consta (decisión tomada en la sesión del coordinador) · **Informado:** Mau (cambió el proveedor a Claude y tiene la llave de Anthropic), Plataforma (la web muestra la aceptación y el modelo), equipo Sentinels

## Contexto y problema
El 2-dic, en clase, «Generar resumen» respondió **503 `ia_no_responde` en 3,1 s, 3 de 3 veces**, con `GET /health` diciendo
`proveedor = claude`, `modelo = claude-haiku-5-5`. El log de Render solo tenía la línea de acceso: no se podía saber si la
llave era inválida, si faltaba crédito o si el modelo no existía. Además, la fábrica mandaba `LLM_API_KEY` (la de Gemini) a
Anthropic cuando `ANTHROPIC_API_KEY` estaba vacía, el 529 de Anthropic (sobrecarga) no se reintentaba y no había otro
proveedor al cual acudir. Fuerzas en juego: la presentación final es el martes 8-dic; una petición debe seguir contando como
**una** consulta de la cuota (ADR-0012); y RN-09 exige que el usuario vea a qué proveedor va su código y qué hace con él
antes de enviarlo. En la base hay **una** aceptación vigente por proyecto, ligada a **un** proveedor (índice único en
`aceptaciones_ia`), y el texto que se aceptó para Claude no menciona a Google. Al revisarlo apareció un hueco previo de RN-09:
la cabecera `X-Modelo-Preferido` podía mandar el código a cualquier proveedor de `LLM_PROVEEDORES_PERMITIDOS`, aunque la
aceptación fuera de otro.

## Opciones consideradas
1. **Sin respaldo**: solo diagnóstico (log, llave sin cruzar, 529, `/health/ia`). La demo depende de una sola llave.
2. **Respaldo con la aceptación de hoy**: rápido, pero envía código a Gemini (capa gratuita, puede usarlo para mejorar sus
   modelos) sin que el usuario lo haya aceptado. Incumple RN-09.
3. **Aceptación por proveedor** (varias vigentes por proyecto): exige cambiar el índice único de `aceptaciones_ia` (esquema).
4. **Aceptación compuesta** `principal+respaldo` en la misma columna de texto, sin esquema nuevo, reusando el flujo CU-09 C.

## Decisión
Elegimos **la opción 4**, con las condiciones de Luis:
- `LLM_PROVEEDOR_RESPALDO` (`gemini` | `claude` | `ninguno`; vacía = el otro de `LLM_PROVEEDORES_PERMITIDOS` que tenga su
  llave; nunca `simulado`). Si el principal falla con 400/401/403/404/429/5xx/529 tras su único reintento, o por tiempo
  agotado o red, la misma consulta se intenta **una vez** con el respaldo, **dentro de la misma reserva** del candado. Si
  los dos fallan, el mismo 503 `ia_no_responde`. Una respuesta inválida del modelo no pasa al respaldo.
- Una aceptación **`claude` sola vale solo para Claude**: ese proyecto no cae a Gemini. Solo **`claude+gemini`** habilita el
  respaldo. Con respaldo configurado, `GET /aceptacion-ia` ofrece la compuesta (`vigente: false` si la vigente no la cubre)
  y `POST` cierra la anterior y crea la nueva (CU-09 C). El texto nombra a los dos y dice que Gemini, capa gratuita, puede
  usar el código para mejorar sus productos y sus modelos.
- **`X-Modelo-Preferido` solo elige un proveedor que esté en la aceptación vigente**; si no, se ignora y se usa el principal.
- Claude usa solo `ANTHROPIC_API_KEY`; Gemini solo `LLM_API_KEY`. 529 se reintenta como 429/500/503.
- Cada fallo deja una línea de log con proveedor, modelo, `http_status`, el `type` del error del proveedor y la duración;
  nunca el cuerpo, el prompt ni la llave. `GET /health/ia` (solo administradores, caché 5 min, sin cuota) sondea cada
  proveedor con 8 tokens. `/health` no cambia.

## Consecuencias
- Bueno: una llave caída ya no tira la demo en proyectos con aceptación compuesta; se ve en el log y en `/health/ia` qué
  falló; se cerró el hueco de la cabecera.
- Malo: cada proyecto aceptado como `claude` debe volver a aceptar una vez para tener respaldo. La fila de `consultas_llm`
  guarda el proveedor y modelo con que se **reservó** (el principal): quién contestó va en el `modelo` de la respuesta y en
  el log, porque cerrar la consulta no puede cambiar esas columnas sin tocar la base.
- Neutro: el respaldo cuenta dentro de los topes del agente (35 s por paso, 90 s en total); si el principal agota sus 30 s,
  al respaldo le quedan pocos segundos en ese paso.

## Comprobación
`api/tests/test_respaldo_proveedor.py`, rojas sin el arreglo (mutaciones M1–M7 del reporte S043-P1):
- **Negativas de RN-09:** `test_negativa_aceptacion_solo_claude_no_cae_a_gemini` (aceptación `claude`, Claude en 401 → 503 y
  0 llamadas a Gemini) · `test_negativa_cabecera_pide_gemini_con_aceptacion_solo_claude` (aceptación `claude` + cabecera
  `gemini` → contesta Claude, 0 llamadas a Gemini) · `test_con_solo_llm_api_key_claude_queda_no_configurado_y_no_recibe_esa_llave`.
- **Respaldo:** `test_claude_401_y_gemini_200_responde_gemini_con_una_consulta_completada` ·
  `test_claude_529_dos_veces_y_gemini_200_responde_gemini` · `test_si_fallan_los_dos_es_el_503_de_hoy_y_una_consulta_fallida` ·
  `test_sin_llave_de_respaldo_es_el_comportamiento_de_hoy` · `test_generar_resumen_con_claude_en_401_lo_contesta_gemini_en_una_consulta`.

## Evidencia
Medido por el coordinador el 2-dic-2026 13:34–13:40 en el alias de producción: `POST …/resumen` → 503 `ia_no_responde` en
3,1 s (3 de 3); `GET /health` → `proveedor = claude`; el log de Render sin el código HTTP del proveedor. La causa exacta
(llave, crédito o modelo) no se pudo ver desde fuera; tras el despliegue la dice `GET /health/ia`.
