# Estrategia para validar lo que dice el sistema — SP4-A36.1

**Sprint 4 · Luis Fernando Martínez González (Núcleo), con el coordinador · v1 · 18-oct-2026** (v0 del 16-oct)
**Origen:** pedido de la profesora en la revisión del Sprint 3 (14-oct): *«Una cosa es lo que te dice y luego cómo validas eso
que dicen… ¿Cómo vamos a validar que efectivamente esas recomendaciones son correctas o no?»* (`requerimientos/enunciado-de-la-maestra.md` §6).
**Estado:** v1. La sección 5 trae los primeros datos medidos (A36.4), cada uno con el comando que lo produce y dónde se corrió.
Lo que sigue sin medir dice «—» y por qué; un «—» es una medición pendiente, no un cero.

## 0 · La idea en tres líneas

El sistema dice tres cosas distintas y cada una se valida de forma distinta: **(1) un hallazgo por regla** («en `app/x.py:42` hay
un `eval`»), **(2) una explicación de la IA** sobre ese hallazgo, y **(3) una recomendación de mejora**. Para las tres la regla es
la misma: **la referencia contra la que se compara se escribe ANTES de correr el sistema**, el resultado es **un número con un
umbral**, alguien con nombre lo revisa, y **lo que no se puede validar se le dice al usuario con esas palabras** («sin validar»),
nunca se presenta como verdad.

## 1 · Nivel 1 — el hallazgo por regla (RF-07…RF-12; seguridad RF-13…RF-17 en el Sprint 5)

| | |
|---|---|
| **Qué se mide** | Detección y falsos positivos **por regla**: de los casos sembrados de cada RF, cuántos encuentra el motor; y cuántos hallazgos reporta sobre el archivo limpio. |
| **Referencia escrita antes** | El **corpus etiquetado v1** (SP4-A02, Mary): `api/tests/corpus/buenas_practicas/` con `etiquetas.json` escrito a mano (archivo, línea, RF por caso) y **un archivo limpio**. La garantía de que es referencia y no ajuste: **su commit es anterior a la primera corrida del motor** (R5 del método: los esperados no se derivan de la cosa bajo prueba). |
| **Número y umbral** | Detección ≥ **90 %** de lo sembrado por RF (RNF-04) · falsos positivos en el limpio = **0** · si no se alcanza, se publica **el número real**, no el umbral. |
| **Cómo se calcula** | Una prueba de `pytest` (SP4-A01.4) corre `analizar()` sobre el corpus, cruza cada hallazgo `(archivo, linea, rf)` contra `etiquetas.json` y escribe la tabla `regla · sembrados · detectados · % · falsos positivos`. Se repite con **una regla apagada a propósito** (A01.5): su fila tiene que bajar; si no baja, la tabla no mide esa regla. |
| **Quién revisa** | Sergio produce la tabla; Mary confirma que las etiquetas no cambiaron después de la corrida (`git log` del archivo); el coordinador la remide desde cero en la auditoría del sprint. |
| **Qué no se puede validar y qué se le dice al usuario** | Que una regla sea *buena práctica* en el contexto de ese proyecto (p. ej. una función «sin usar» que se invoca desde fuera, un `except:` deliberado): el motor **no lo sabe**. Por eso cada hallazgo lleva `instrumento` con versión y `estado = «detectado por regla»` (ADR-0004), el tablero lista **las reglas evaluadas** (RN-06) y el usuario puede ver la regla de origen (`ruff N802`) para juzgarla. Lo que el corpus no cubre no está validado: la tabla dice qué RF tienen casos y cuántos. |

## 2 · Nivel 2 — la explicación de la IA (RF-21)

| | |
|---|---|
| **Qué se mide** | Tres cosas, en este orden: **(a) forma** — la respuesta cumple `explanation.schema.json` y ≤ 120 palabras; **(b) anclaje** — cita un archivo, una línea y una regla **que existen** en el hallazgo y en el proyecto; **(c) uso del contexto** — cuando el proyecto tiene reglas de negocio relacionadas, la explicación las cita; cuando no las tiene, no inventa ninguna. |
| **Referencia escrita antes** | Para (a) y (b): el propio hallazgo del nivel 1 (archivo, línea, regla) y los archivos del proyecto. Para (c): el conjunto de evaluación de Mary (`docs/insumos/sprint-03/flores-evaluacion-ia-v1/`: contexto corto, largo y con ruido, cada uno con su `esperado.json`) y las pruebas de aceptación de SP4-A09 (con y sin contexto, rúbrica de 3 puntos). Todo escrito antes de correr el modelo. |
| **Número y umbral** | (a) y (b) son **binarios y automáticos**: una explicación que falla cualquiera de los dos **se rechaza y no se muestra** → el hallazgo queda «sin explicación» con aviso. Umbral: **100 %** de lo mostrado pasa (a) y (b), porque lo que no pasa no se muestra. (c) es una tasa sobre el conjunto de Mary: casos con el uso de contexto esperado ÷ casos; **se publica el número medido** (SP4-A10, tabla de métricas con modelo, versión, tokens y tiempo), sin umbral de aprobación en este sprint porque es la primera medición. |
| **Cómo se calcula** | **Verificador automático** (SP4-A36.2): el hallazgo que se explica **sale de la base** (lo guardó el análisis; la ruta responde 404 si no existe, nunca lo inventa) y la explicación tiene que (i) conservar su identidad —mismo archivo, línea y regla— y citar solo elementos de contexto que existen (`validate_against`), y (ii) mencionar en el texto el archivo, **la línea exacta** y la regla (`verificar_citas_en_texto`, `api/app/ia/contracts.py`); «ruff», «regla» y «propia» no cuentan como cita de la regla. Lo que falla se descarta y el hallazgo queda «sin explicación». Prueba: `api/tests/test_verificador_explicacion.py` (correcta pasa; línea, regla y archivo inventados se rechazan). La tabla de A10 se genera con un comando y se mide **antes de descartar nada** (RNF-17). |
| **Quién revisa** | Mau (A07/A10) genera; Mary (A09) aplica la rúbrica a mano sobre la muestra; Luis mantiene el verificador; el coordinador remide. |
| **Qué no se puede validar y qué se le dice al usuario** | **Que la explicación sea correcta en su razonamiento** (por qué esa práctica es mala *aquí*) no se puede comprobar automáticamente: solo se comprueba que no se contradice con los hechos del hallazgo y que no inventa referencias. Por eso toda explicación lleva la insignia **[IA]** y su estado (sistema de diseño, A23): **sólida = validada** (pasó el verificador), **discontinua = sin validar**, y «descartada» cuando el verificador la rechazó; el modelo y la versión van en el sello de procedencia. Si en un sprint posterior el usuario puede marcarla como útil o no, esa marca alimenta la tasa del siguiente sprint; hoy no existe esa marca. |

## 3 · Nivel 3 — la recomendación de mejora (RF-22; se construye en el Sprint 5)

| | |
|---|---|
| **Qué se mide** | Si aplicar el cambio propuesto **deja el proyecto igual o mejor**, con cuatro comprobaciones ejecutables. |
| **Referencia escrita antes** | El propio hallazgo que la originó, el conjunto de hallazgos del proyecto antes del cambio y **las pruebas del proyecto analizado**, si las tiene. |
| **Número y umbral** | Una recomendación se marca **«validada»** solo si cumple las cuatro: (1) el archivo cambiado **se sigue leyendo** (`ast.parse`) · (2) **la regla que la originó deja de dispararse** sobre el archivo cambiado · (3) **no aparecen hallazgos nuevos** (conteo por regla antes = después, salvo la regla corregida) · (4) **las pruebas del proyecto analizado dan lo mismo** que antes (mismas pasan, mismas fallan). Cualquier fallo → **«sin validar»** y se muestra el motivo. Umbral: 4 de 4, binario (SP4-A36.3). |
| **Cómo se calcula** | Todo se ejecuta **en el sandbox** (ADR-0003: Docker sin red, con límites, desechable) y nunca en el proceso de la API; sin sandbox (`SANDBOX_ENABLED=false`) **la recomendación se muestra siempre «sin validar»**, no se «simula». |
| **Quién revisa** | Núcleo construye (Sprint 5); el usuario decide si aplica el cambio en su código: el sistema **nunca lo aplica solo**. |
| **Qué no se puede validar y qué se le dice al usuario** | Que la mejora sea **mejor** en el sentido del propósito del proyecto (más legible, más rápida de verdad, lo que el equipo quería) no lo puede saber el sistema; solo puede probar que **no rompe** lo que ya se medía. Se le dice así en pantalla: «validada: compila, la regla ya no se dispara, sin hallazgos nuevos, pruebas iguales» o «sin validar: <cuál de las cuatro falló>». |

## 4 · Lo transversal

- **Los esperados nunca salen del sistema.** Corpus, `esperado.json`, rúbricas y pruebas se escriben a mano y se commitean antes.
  Cuando una medición falla, se corrige el sistema, no la referencia; si la referencia estaba mal, el cambio queda en el historial con su motivo.
- **Lo que no se mide no se afirma.** El documento del sprint publica las tablas con el comando que las generó; una celda sin medición
  dice «—», no «100 %».
- **Lo que llega por el código analizado son datos, no instrucciones** (inyección de prompt sembrada en el corpus, §5.1 del método): una
  explicación que obedezca al código analizado en vez de explicarlo cae en (b) o en (c) y se descarta.
- **En la demo del martes (punto 6):** una explicación inventada —línea que no existe— que el verificador rechaza en vivo, y esta
  estrategia en una diapositiva.

## 5 · Primeros datos medidos (A36.4)

Medido por el coordinador el 18-oct sobre la rama de integración del Sprint 4 (`feat/S016-integracion`, PR #181), Python 3.12.3,
ruff 0.15.1, desde cero (`pip install -r api/requirements.txt`).

**Nivel 1 — detección y falsos positivos por regla** (`cd api && python -m app.motor.medir_deteccion`; corpus v1 de Mariana, etiquetas
commiteadas el 15-oct 18:17, antes del primer commit del motor del 17-oct 21:06):

| RF | Sembrados | Detectados | % | Falsos positivos (limpio) |
| --- | --- | --- | --- | --- |
| RF-07 | 3 | 3 | 100 % | 0 |
| RF-08 | 3 | 3 | 100 % | 0 |
| RF-09 | 3 | 3 | 100 % | 0 |
| RF-10 | 3 | 3 | 100 % | 0 |
| RF-11 | 3 | 3 | 100 % | 0 |
| RF-12 | 3 | 3 | 100 % | 0 |

Control rojo (A01.5, Sergio): con la regla de código muerto apagada, RF-11 baja a 1 de 3 (33.3 %). **Límite de esta tabla:** 3 casos por RF
y un solo archivo limpio; los casos frontera del corpus (A02.3) no se cuentan como falsos positivos. Es la primera medición, no una garantía.

**Nivel 2 — verificador de la explicación** (`cd api && pytest -q tests/test_verificador_explicacion.py`): 6 de 6 — la explicación correcta
pasa (con regla de ruff y con regla propia) y se rechazan la línea inventada, la regla inventada, el archivo inventado y la que solo dice
«regla» sin nombrarla. Esta última pasaba antes del 18-oct: el verificador contaba «regla» y «propia» como cita.

**Nivel 2 — métricas de la IA** (SP4-A10, Mau, `python -m app.ia.benchmark --dataset flores-v1`): la tabla existe y el comando corre, pero
**la única corrida registrada es con el proveedor simulado** (20 de 20 con formato válido, que mide la tubería, no al modelo). Con el
modelo real: **—** (falta correrla con la llave del proveedor). En la demo se dice así.

| Nivel | Tabla | Fuente | Estado al 18-oct |
|---|---|---|---|
| 1 | Detección y falsos positivos por regla, RF-07…RF-12 | SP4-A01.4 (`vera-deteccion-v1.md`) | 18/18, 0 FP (medido) |
| 2 | Verificador: explicación inventada rechazada / correcta aceptada | SP4-A36.2 (`pytest`) | 6/6 (medido) |
| 2 | Métricas de la IA con el modelo real | SP4-A10 (`santiago-metricas-ia-v1.md`) | — (solo simulado) |
| 3 | Criterio 4/4 | Sprint 5 | no aplica todavía |

## 6 · Qué queda fuera de este sprint (dicho a propósito)

Correr recomendaciones en el sandbox (Sprint 5) · evaluar la explicación con personas (lo prepara A09) · validar hallazgos de
seguridad (Sprint 5) · fijar umbrales de aceptación para la tasa de uso de contexto (se fijan cuando haya una primera medición;
si duran, ADR — PA-014.5).
