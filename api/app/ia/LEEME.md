# Capa de proveedor de IA — uso e integración

Esta carpeta implementa SP2-A08. Recibe un hallazgo ya detectado por el motor estático y solicita
una explicación. No ejecuta el código, no decide qué es un defecto y no implementa todavía una
ruta HTTP de FastAPI: el esqueleto y los endpoints corresponden a SP2-A12.

## Probar sin llave ni red

Desde la raíz del repositorio:

```powershell
Set-Location api
py -3.12 -m pip install pytest ruff
py -3.12 -m ruff check --target-version py312 app/ia tests/test_ia_provider.py
py -3.12 -m pytest -q tests/test_ia_provider.py
```

El adaptador de producción solo utiliza la biblioteca estándar de Python 3.12. Las pruebas
bloquean conexiones de red y limpian las variables del proveedor para no consumir la llave local.
No se importa ni ejecuta ningún archivo del corpus.

## Consulta real desde PowerShell

En una terminal local, estando en `api/`. El secreto se introduce de forma oculta y no se escribe
en el historial de comandos. Este módulo lee variables del proceso; no carga `.env` automáticamente.

```powershell
$env:LLM_PROVEEDOR = 'gemini'
$env:LLM_MODELO = 'gemini-3.5-flash-lite'
$env:LLM_MAX_TOKENS_POR_ANALISIS = '5120'
$taskSecret = Read-Host 'Llave de Gemini (entrada oculta)' -AsSecureString
$env:LLM_API_KEY = [System.Net.NetworkCredential]::new('', $taskSecret).Password
try {
    py -3.12 -m app.ia.manual_check
} finally {
    Remove-Item Env:LLM_API_KEY -ErrorAction SilentlyContinue
    Remove-Variable taskSecret -ErrorAction SilentlyContinue
}
```

La consulta usa un fragmento sintético de `03_eval_inseguro.py`. Si funciona, el comando termina con
código `0`, devuelve `estado: sin_validar` y el JSON completo. `sin_validar` significa que pasó las
validaciones de formato e identidad, pero ninguna corrección fue ejecutada en sandbox. Si falla,
termina con código `1` y un aviso. Con el tope en `0` no se consulta al proveedor.

## Integración para Jess y Sergio

```python
from app.ia import ExplanationRequest, ExplanationService, provider_from_environment

# Crear UNA instancia por análisis, compartirla entre todos sus hallazgos.
service = ExplanationService(
    provider_from_environment(),
    max_tokens_per_analysis=5120,
    max_tokens_per_explanation=1024,
    timeout_seconds=35,
)
request = ExplanationRequest(
    finding_id="CORPUS-03-L20", file_path="03_eval_inseguro.py", line=20,
    rule="RF-13", severity="critica", code_fragment="resultado = eval(expresion_usuario)",
)
outcome = await service.explain(request)
# Conservar siempre el hallazgo estático. Adjuntar outcome.explanation si existe;
# en los otros estados, mostrar outcome.warning junto al reporte estático.
```

El llamador debe mantener el reporte estático: el servicio devuelve una explicación opcional y un
aviso, no construye el reporte completo. El esquema provisional debe coordinarse con el de A09 al
integrar el trabajo de Sergio.

| Variable | Valor predeterminado / efecto |
|---|---|
| `LLM_PROVEEDOR` | `simulado`; usar `gemini` para llamada real. Alias: `LLM_PROVIDER`. |
| `LLM_MODELO` | `gemini-3.5-flash-lite`. Alias: `LLM_MODEL`. |
| `LLM_API_KEY` | Necesaria solo para Gemini; exclusivamente en servidor/proceso local. |
| `LLM_MAX_TOKENS_POR_ANALISIS` | `5120` en el comando manual; alias `LLM_MAX_TOKENS_PER_ANALYSIS`. El integrador lo pasa al servicio. |
| `LLM_TIMEOUT_SECONDS` | `35` en el comando manual; el integrador lo pasa al servicio. |
| `LLM_PROVIDER_TIMEOUT_SECONDS` | `30` para la operación HTTP de Gemini. |

Los nombres en español prevalecen cuando ambos alias tienen valor. La temperatura está fijada en 0.
El proveedor simulado no requiere llave. Un proveedor desconocido, una llave ausente o una
configuración inválida se reportan como error de configuración, antes de servir solicitudes.

## Presupuesto y fallos

Se reservan como máximo 1,024 **tokens de salida** por llamada, sin superar el remanente del análisis.
Cinco llamadas reservan hasta 5,120. La reserva de **tokens** se hace antes de consultar y no se
devuelve tras un fallo: el proveedor puede haber consumido tokens aunque la respuesta se pierda. Esto
es el presupuesto de tokens del análisis (RNF-05), no la cuota diaria de consultas: una consulta que
falla **no** cuenta contra la cuota diaria (ver «Cuota diaria», S033-P2, ADR-0012). No hay reintentos ni
cambio automático de modelo. Si se agota el presupuesto, se devuelve `sin_presupuesto` sin red.
Los tokens de entrada se registran en la comparación, pero **no están incluidos en este tope de
salida**; no debe presentarse como un límite de tokens totales ni de costo.

El transporte síncrono corre en un hilo. El timeout del servicio cancela la espera, pero no mata una
petición HTTP ya enviada; ese hilo termina por su propio timeout. Por eso se recomienda transporte
30 s y servicio 35 s. La biblioteca estándar usa timeout de socket, no una garantía de tiempo total
ante un servidor que envíe datos lentamente. En CI se prueba la cancelación con el proveedor simulado.

| Estado | Significado |
|---|---|
| `sin_validar` | JSON válido, identidad intacta, máximo 120 palabras; falta validación semántica/sandbox. |
| `descartada` | JSON inválido/truncado, contenido bloqueado, identidad cambiada o contexto inventado. |
| `sin_respuesta` | Error HTTP, conexión o timeout. Se conserva el reporte estático en el llamador. |
| `sin_presupuesto` | Presupuesto cero o agotado; ninguna llamada adicional. |

## Cuota diaria de consultas (RN-04, SP5-A09)

Cada usuario tiene `LLM_CUOTA_DIARIA_POR_USUARIO` consultas al modelo por día de la Ciudad de
México (20 si la variable no está; 0 = ninguna), sumando todos sus proyectos. Toda llamada al
proveedor pasa por `CandadoConsultas.ejecutar_con_candado` (`candado.py`):

1. Sin aceptación vigente del proyecto → 403, sin llamar al proveedor.
2. **Reserva antes de llamar**: la base cuenta y registra la consulta en una sola operación
   (`reservar_consulta_ia`). Sin cuota → 429, sin llamar al proveedor. Con `CUOTA_TOPE_FALLIDAS`
   (20) consultas fallidas en el día → 429 propio («Hoy hubo demasiados intentos fallidos con la IA.
   Vuelve a intentarlo mañana.», motivo `ia_intentos_agotados`), también sin llamar al proveedor.
3. Se llama al proveedor y la reserva se **cierra** con tokens, duración y resultado
   (`cerrar_consulta_ia`), también si la llamada falla.

**Qué cuenta contra la cuota (S033-P2, PA-032.2, ADR-0012).** Toda consulta del día **salvo** las
que cerraron con un resultado que empieza con `error:` (proveedor caído, tiempo agotado, error
interno, respuesta inválida del modelo). Esas quedan registradas —sirven para medir— pero no se
cobran. **Sí cuentan** `en_curso` (también una reserva huérfana), `cancelada` y toda `completada…`
(incluida `completada; consumo no medido: …`). La regla tiene una sola definición por capa:
`consulta_ia_cuenta` en la base (migración `20261111190000_sp8_pa032_cuota_fallida.sql`, que usa
`reservar_consulta_ia`), `consulta_cuenta` en `candado.py` y el filtro `resultado=not.like.error:*`
de `ClienteSupabase.contar_consultas` (lo usan `verificar_consulta` y `GET /cuota`). La explicación
atrapa sus fallas en `ExplanationService` y devuelve un estado en lugar de una excepción: la ruta
cierra `sin_respuesta` y `descartada` como `error: sin_respuesta` / `error: descartada` para que la
regla sea la misma. `sin_presupuesto` y la corrección «sin corrección» (el modelo respondió) siguen
contando.

**Qué se garantiza:** con N consultas simultáneas del mismo usuario y R restantes, pasan como
máximo R; las demás reciben 429. **Quién lo impone: la base, no la API.** La función
`reservar_consulta_ia` (`supabase/migrations/20261021150000_sp5_a09_cuota_atomica.sql`, versión
vigente en `20261111190000_sp8_pa032_cuota_fallida.sql`) toma un
candado por usuario (`pg_advisory_xact_lock`) antes de contar e insertar, así que dos peticiones no
pueden ver el mismo conteo aunque lleguen a procesos o instancias distintos de la API. Corre como
`security invoker` con el token del usuario: la RLS de `consultas_llm` sigue aplicando.

Una reserva que nunca se cierra (la API se cayó a la mitad) queda con resultado `en_curso` y **sigue
contando**: se prefiere gastar una consulta del usuario a regalar una consulta al proveedor. Nadie
puede borrar filas de `consultas_llm` ni cambiar su dueño, proyecto o fecha.

`GET /cuota` devuelve `{usadas, limite, restantes}` del usuario de la sesión (las reservas en curso
cuentan; las fallidas no), acotado a `usadas <= limite` y `restantes >= 0` por si el límite se bajó
durante el día.
`verificar_consulta` sigue existiendo como revisión previa para negar pronto, pero ya no decide si
se llama al proveedor: lo decide la reserva.

## Repetir la comparación

Con `LLM_API_KEY` cargada temporalmente como en el ejemplo anterior:

```powershell
py -3.12 -m app.ia.benchmark --models gemini-3.5-flash-lite gemini-3.5-flash --repeats 2 --interval 15 --output ../docs/insumos/sprint-02/santiago-evidencias-ia/comparativa-nueva.json
```

Hace 20 solicitudes: dos modelos × cinco hallazgos × dos repeticiones. Cada repetición/modelo usa
una instancia nueva de servicio con 5,120 tokens de salida. Registra duración, HTTP, JSON validado,
identidad, consumo reportado y hash del fragmento. Espera 15 s entre llamadas para moderar la tasa;
eso no constituye una garantía de no alcanzar las cuotas del proyecto. Ajustar el intervalo conforme
a los límites visibles en AI Studio. El archivo de salida se actualiza tras cada resultado.

No usar estas respuestas como explicaciones esperadas de A21: la comparación mide integración y
formato. Las respuestas contienen material generado por IA y requieren revisión humana.

## Verificador de la corrección (SP5-A15)

`verificar_correccion(archivos, hallazgo, diff)` (`verificador_correccion.py`) decide si la
corrección que propone la IA para un hallazgo es aceptable, sin ejecutar nada. Recibe el proyecto
como lo recibe el motor (`[{"ruta", "contenido"}]`), el hallazgo y un diff unificado **de un solo
archivo**, el del hallazgo.

Primero aplica el diff con un aplicador propio, en Python puro y **sin fuzz**: cada bloque tiene
que coincidir exacto en la línea que dice su cabecera. Si no, el veredicto es `no aplica: <motivo>`
y no se evalúa nada. Tampoco aplican un diff vacío, uno de más de 200 KB, uno que toca otro
archivo o más de uno, uno que crea o borra un archivo, ni una ruta absoluta o con `..`.

Si aplica, revisa tres criterios, cada uno con `cumple` y un `detalle` en español:

| Criterio | Cumple si… |
|---|---|
| `sintaxis` | `ast.parse` del archivo corregido no falla (si falla, los otros dos dicen «no se evaluó: el archivo no se puede leer»). |
| `regla_resuelta` | La (archivo, regla) del hallazgo aparece menos veces al correr el motor sobre el proyecto corregido. |
| `sin_hallazgos_nuevos` | Ninguna otra (archivo, regla) aparece más veces que antes, en **ningún** archivo (`codigo-muerto` mira todo el proyecto). |

Se compara por (archivo, regla) y no por `id`, porque el `id` lleva la línea y el diff la mueve.

```python
veredicto.a_dict()
# {"cumple": True, "resumen": "cumple los 3 criterios",
#  "criterios": [{"nombre": "sintaxis", "cumple": True, "detalle": "…"}, …]}
# resumen: "cumple los 3 criterios" | "no cumple: regla_resuelta" | "no aplica: el diff está vacío"
```

**No ejecuta nada:** ni el original ni el corregido se importan, se evalúan ni se corren. Solo hay
texto, `ast.parse` (lee, no corre) y el motor estático. Las pruebas lo comprueban con un archivo
que, si se ejecutara, escribiría en disco. Si ruff no está, `MotorNoDisponible` se propaga: no hay
veredicto inventado.

**Falta (A15.3):** que la ruta de corrección de SP5-A06 (`POST …/hallazgos/{hid}/correccion`,
rama `feat/nucleo/correccion-ia`) llame a `verificar_correccion`, ponga `veredicto.a_dict()` en el
campo `veredicto` de su respuesta y marque «sin validar» (RN-03) la que no cumple. Correr las
pruebas del proyecto en el entorno aislado es RF-23 (Sprint 8).

## Enmascarado antes del modelo (SP5-A07)

Antes de explicar un hallazgo, `ExplanationService.explain` arma una **copia** de la solicitud con el
fragmento de código y cada frase de contexto pasados por `enmascarar` (`enmascarar.py`). Al proveedor
solo llega esa copia: cada secreto se reemplaza por `«secreto enmascarado»`. La solicitud original no
cambia y la respuesta se valida contra ella (id, archivo, línea, regla y contexto; nunca el fragmento).

**Interfaz que tiene que cumplir el detector de SP5-A02** (o adaptarse a ella):

```python
Tramo = tuple[int, int]                          # [inicio, fin) dentro del texto
DetectorSecretos = Callable[[str], list[Tramo]]  # texto -> tramos que son secreto
ExplanationService(proveedor, ..., detector=mi_detector)
```

El detector por omisión es `detector_por_omision` (SP5-A07, S020): la unión de `detector_rf15` y
`detector_provisional`. `detector_rf15` aplica a texto suelto las reglas de RF-15 del motor de Sergio
(SP5-A02, `app/motor/analizar.py`, importadas sin copiarlas): los patrones `_PATRONES_SECRETO` (llave
de AWS, token de GitHub) sobre todo el texto, y en las asignaciones `nombre = "valor"` la contraseña
literal (`_NOMBRE_PASSWORD`) y la cadena al azar con nombre de llave (`_NOMBRE_LLAVE`,
`_CANDIDATO_AL_AZAR` y entropía `>= UMBRAL_ENTROPIA`). Usa expresiones regulares, no `ast.parse`,
porque un fragmento o una frase de contexto pueden no ser Python válido. `detector_provisional` (S019)
sigue en la unión: `ghp_` + 36, `AKIA` + 16 y el valor de `password`, `passwd`, `secret`, `token` o
`api_key`. `password = os.environ["X"]` no se marca. Lo usan la explicación, la corrección
(`enmascarar_texto`) y el contexto (`rutas/contexto_ia.py`). Los tramos que se enciman o se tocan se
fusionan. **Si el detector falla** o devuelve un tramo inválido, no se manda nada: la
explicación sale `sin_respuesta`, sin llamar al proveedor y sin gastar presupuesto.

**Instrucciones incrustadas (A07.2):** el fragmento viaja como valor JSON bajo
`DATOS_NO_CONFIABLES:`, nunca en `systemInstruction`, y no puede cerrar ese JSON. Una respuesta que
«obedece» rompiendo el formato se descarta. Lo que las pruebas sin red **no** pueden afirmar es que
el modelo no obedezca dentro del formato; eso lo mide `python -m app.ia.probar_instrucciones`
(modelo real, requiere la llave).

Los casos de A07.2 son los 3 archivos de Mariana (`tests/corpus/seguridad/instrucciones_*.py`),
leídos como texto por `probar_instrucciones.leer_casos`.

**Falta:** la corrida con el modelo real (`python -m app.ia.probar_instrucciones`, requiere la llave).

## Agente que resume y prioriza el diagnóstico (SP6-A06, RF-34)

`POST /proyectos/{id}/analisis/{aid}/resumen` (`rutas/resumen.py`) responde
`{resumen, prioridad: [{hallazgo_id, razon}], modelo, version, tokens}` (contrato v0.5,
`resumen.schema.json`). Pasa por el mismo candado que la explicación (403 sin aceptación, 429 sin
cuota, ambos sin llamar al modelo) y **todo el recorrido del agente es una sola consulta** de la
cuota. Nada se guarda en la base. `aid` tiene que ser un análisis **de ese proyecto**
(`ClienteSupabase.hallazgos_de_analisis` filtra por proyecto y por id a la vez); si no, 404.

**El bucle vive en `agente.py`, no en el proveedor.** En cada paso el modelo
(`LlmProvider.generate_agent_step`) devuelve una de dos cosas: `{herramienta, argumentos}` o
`{resumen, prioridad}`. Herramientas, lista blanca de **solo lectura**:

| Herramienta | Qué devuelve |
|---|---|
| `listar_hallazgos` | Los hallazgos del análisis `{aid}`: id (`hallazgos.id`), archivo, linea, regla, severidad, mensaje (enmascarado). |
| `leer_fragmento(archivo, linea)` | ±3 líneas, con los secretos enmascarados. Un archivo que no es del proyecto o una línea que no existe es un error **para el modelo**, no una excepción. |
| `leer_contexto` | Los elementos de contexto aceptados, enmascarados, como dato (`contexto_no_confiable`). |

**Citar el contexto (SP7-A09.1):** una regla escrita como `RN-T01: …` (también en viñeta y aunque siga en la línea de abajo) conserva su identificador y su texto completo; cuando el proyecto tiene contexto, cada paso lleva **solo** `contexto_identificadores` (el texto sigue llegando únicamente con `leer_contexto`) y la instrucción `INSTRUCCION_CITAR_CONTEXTO` de `contracts.py` pide nombrar en la razón la regla relacionada por su identificador, sin inventar ninguno. Sin contexto, no va ninguno de los dos (`tests/test_agente_contexto_citable.py`).

**Por qué no ejecuta nada:** ninguna herramienta escribe, importa ni ejecuta; leen datos que la
ruta ya cargó con el token del usuario. Cualquier otro nombre (`ejecutar`, `exec`, `run`, `shell`…)
se rechaza: no se ejecuta, cuenta como paso, se le contesta al modelo que no existe y queda en el
log (`app.ia.agente`, «herramienta rechazada») y en `ResultadoAgente.herramientas_rechazadas`. Todo
lo que vuelve al modelo viaja bajo `DATOS_NO_CONFIABLES` (RNF-16).

**Topes (RNF-05):** `AGENTE_MAX_PASOS` llamadas al modelo (6 por omisión; vacía o inválida = 6) y,
de tokens de salida, `LLM_MAX_TOKENS_POR_ANALISIS` reservando 768 por paso (6 × 768 = 4,608 < 5,120:
con la configuración de ejemplo manda el tope de pasos). Sin resumen al llegar a cualquiera de los dos
→ 503. El candado la cierra como `error: AgenteSinResumen` y, desde S033-P2, **ya no cuenta contra
la cuota** (`test_el_tope_de_pasos_cierra_como_error_y_ya_no_cuenta`). Ojo: esa consulta sí hizo
hasta `AGENTE_MAX_PASOS` llamadas al proveedor; lo que frena repetirla es el tope de fallidas
(`CUOTA_TOPE_FALLIDAS`, 20 al día).

**Validación de la salida (A06.3), en orden:** `validar_resumen` del contrato → `resumen` de ≤ 200
palabras (`split()`) → cada `hallazgo_id` está en el conjunto de `listar_hallazgos` (no en lo que diga
el texto) → sin repetidos → ≤ 5. Si algo falla, **se rechaza entera con 503**; no se recorta ni se
quita la cita inventada (201 palabras = rechazo).

**Enmascarado:** los mensajes de los hallazgos y el contexto se enmascaran **antes del primer paso**
(si el detector falla ahí, 503 sin llamar al modelo); cada fragmento, al leerlo (si falla a media
corrida, se aborta con 503 y ese fragmento no sale).

Pruebas: `pytest -q tests/test_agente*.py` (proveedor simulado con modos `bueno`, `cita_inventada`,
`largo`, `pide_ejecutar`, `nunca_termina`). `GeminiProvider.generate_agent_step` tiene la forma de
`generate_explanation` y **no se ha probado contra el modelo real** (A06.5, corrida de Luis).

## Probar una regla ahora (SP6-A25)

`POST /proyectos/{id}/reglas/probar` con `{regla}` (`rutas/reglas.py`, `regla_ahora.py`) responde
`{coincidencias: [{archivo, linea, razon}], modelo, version, tokens}` (contrato v0.5,
`regla-ahora.schema.json`). La marca `[IA]` **no es un campo**: la pinta la pantalla.

**Orden:** regla vacía o solo espacios → 422 «La regla no puede estar vacía.»; más de 300 caracteres
(contados sobre la cadena tal cual, como el `maxLength` del contrato) → 422 «La regla no puede exceder
300 caracteres.». Las dos van **antes del candado** (0 consultas, 0 llamadas). Después, igual que la
explicación y el resumen: proyecto visible (404) → candado (403/429) → preparar → una consulta.
Si al preparar **no queda ningún archivo que mandar**, no se llama al modelo ni se gasta cuota: 422
«El proyecto no tiene archivos analizables para probar la regla.» (no hay analizables) o «Los archivos
del proyecto son demasiado grandes para probar una regla con IA; ninguno se revisó.» (ninguno cabe).
Ese 422 va después del candado (el 403/429 mandan primero) y no está en el contrato v0.5 (pregunta
para v0.6). Así la ruta nunca responde «sin coincidencias» sin haber revisado nada (P3.1).

**Qué viaja:** la regla y los archivos analizables (`archivos_analizables`), **enmascarados** con
`enmascarar_conservando_lineas` (un secreto de varias líneas deja sus saltos, así que la línea N sigue
siendo la N) y con las líneas numeradas, todo bajo `DATOS_NO_CONFIABLES` (RNF-16): ni la regla ni el
código dan órdenes. La entrada tiene **presupuesto propio**, `REGLA_MAX_TOKENS_ENTRADA` (50 000 por
omisión, estimado a 4 caracteres por token; vacía, no numérica o < 1 = 50 000 con aviso en el log);
`LLM_MAX_TOKENS_POR_ANALISIS` ya no se usa aquí. La salida se reserva aparte (1024). Los archivos se
recorren en orden de ruta y **el que no cabe se salta y se sigue con los demás**; los saltados no se
revisan y el log los nombra. El contrato no tiene campo para avisarlo al usuario (pregunta para v0.6).

**Validación:** si la respuesta no cumple el esquema, se rechaza entera con 503; el candado la cierra
como `error: ReglaRechazada` y, desde S033-P2, **no cuenta contra la cuota** (queda registrada; la
frena el tope de fallidas). Si cumple, cada coincidencia con un
`archivo` que no se envió o una `linea` fuera de `1..número de líneas` **se descarta sola**, y el log
dice cuántas.

**Nada se escribe en la base:** ni `hallazgos` ni `analisis`; los conteos del tablero no cambian. La
única escritura es la fila de `consultas_llm` (que cuenta contra la cuota solo si no cierra como
`error:`).

Pruebas: `pytest -q tests/test_regla_ahora_ruta.py` (simulado con modos `palabras`, `invalidas`,
`esquema_roto`). `GeminiProvider.generate_rule_matches` **no se ha probado contra el modelo real**.

## Alternativas (RF-35)

`POST /proyectos/{id}/hallazgos/{hid}/alternativas` (`rutas/alternativas.py`, `service_alternativas.py`)
responde hasta 3 alternativas en el formato del contrato v0.7 (`alternativas.schema.json`); una sola
consulta de la cuota. El modelo solo propone `{diff, explicacion}`; repetidas (mismo diff sin CRLF,
espacios al final ni líneas vacías) cuentan como una y la que no se lee o no aplica se descarta.

**Recomendada (ADR-0011):** cumple las tres revisiones de `verificar_correccion` **y** su validación
dice «conserva»; entre varias, la de menos `lineas_cambiadas` (empate: la primera); a lo más una; lo
que diga el modelo se ignora. Hoy `validar_alternativa` es un enchufe para SP7-A12 que siempre dice
«no se pudo validar», así que **ninguna sale recomendada** hasta que se conecte.

Instrucción al modelo: `GeminiProvider._build_alternatives_payload` (`gemini.py`), con el esquema
`MODEL_ALTERNATIVES_SCHEMA` (`contracts.py`). **No se ha probado contra el modelo real** (A11.5).
