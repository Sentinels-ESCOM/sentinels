# ADR-0011 — Cómo se elige la alternativa «recomendada» de una corrección

- **Estado:** aceptada
- **Fecha:** 2026-11-05 · **Decide:** Luis Fernando Martínez González (SP7-A13.2; decisión de la S026, 3-nov) · **Consultado:** Mauricio Santiago de Luis (validación, SP7-A12), Alma Jessica Toribio Segura (contrato v0.7, SP7-A14) · **Informado:** Jorge Samuel Mendoza Domínguez y Juan José Valois Domínguez (pantallas SP7-A16 y A17), Francisco Javier Santiago Illoldi (aceptación SP7-A25), equipo Sentinels

## Contexto y problema
El 3-nov la profesora pidió que la propuesta de corrección explique por qué es correcta, que se valide que funciona y que
haya «más de una solución si es que la hay y si es que es óptima» (`requerimientos/enunciado-de-la-maestra.md` §11; entra
como **RF-35**). Si hay varias alternativas, el usuario necesita saber cuál conviene. Fuerzas en juego: RF-24 prohíbe usar la
confianza que el modelo declara sobre sí mismo; el modelo puede afirmar que su alternativa es la mejor sin que lo sea; la
validación con pruebas (RF-23, SP7-A12) puede no estar disponible (entorno aislado apagado en el servidor, ADR-0003, o sin
pruebas generadas); y el criterio tiene que poder comprobarse con una prueba automática y explicarse en clase en una frase.

## Opciones consideradas
1. **Que el modelo diga cuál es la mejor.** Barato, pero contradice RF-24 y no se puede comprobar.
2. **Puntaje ponderado** (revisiones, líneas, rendimiento, legibilidad). Parece completo, pero los pesos son arbitrarios y el
   rendimiento (RF-20) no se mide hasta el Sprint 8.
3. **Regla de dos filtros y un desempate**, calculada por el código: pasa solo la que cumple las tres revisiones estáticas
   de RF-33 **y** cuya validación dice «conserva el comportamiento»; entre varias, la que cambia menos líneas.
4. **Ninguna marca**: mostrar las alternativas sin orden. Honesto, pero deja al usuario sin la respuesta que pidió la profesora.

## Decisión
Elegimos **la opción 3**, porque es la única que se puede comprobar con una prueba y no depende de lo que el modelo diga de
sí mismo. En detalle:
- «Recomendada» = `veredicto.cumple` (las tres revisiones de `verificador_correccion.py`) **y** `validacion.estado` =
  «conserva el comportamiento».
- Entre varias que cumplen, la de menos `lineas_cambiadas`, contadas del diff por el código. Si empatan, la primera en el
  orden en que llegaron. **A lo más una** sale recomendada.
- Si ninguna cumple, **ninguna** sale recomendada; la pantalla lo dice. Sin pruebas o con el entorno apagado la validación es
  «no se pudo validar», y por lo tanto **no hay recomendada**: sin pruebas nunca es «conserva» (RF-23).
- Cualquier marca de «recomendada» o de preferencia que venga del modelo se ignora.

## Consecuencias
- Bueno: la recomendación es reproducible y verificable; se puede mutar en una prueba (cambiar el desempate o dejar pasar la
  marca del modelo debe poner la suite en rojo).
- Malo: mientras el entorno aislado no corra en el servidor (PA-026.4, SP7-A03.4), en producción **ninguna alternativa saldrá
  recomendada**; se demuestra con el entorno local. «Menos líneas» no siempre es «mejor código».
- Neutro: «óptima» queda definida como «la más pequeña que conserva el comportamiento». Si la profesora la entiende también
  como más rápida, eso es RF-20 (Sprint 8) y se agrega como otro filtro con un ADR que supersede a este.

## Comprobación
Pruebas de SP7-A11 (`api/tests/test_alternativas_servicio.py`, prompt S027-P2): (h) el modelo marca recomendada a una que no
cumple → sale `false`; (i) dos que cumplen y conservan → recomendada solo la de menos líneas; validación apagada → ninguna.
Mutaciones exigidas: desempate invertido → (i) roja; marca del modelo aceptada → (h) roja.

## Evidencia
Sin medición previa: se decidió por diseño el 3-nov (S026) y se escribe el 5-nov. Hechos medidos que la sostienen
(clon limpio del coordinador, 5-nov 21:38, `origin/develop` = `39759c1`): el contrato v0.7 ya trae `recomendada` como
booleano obligatorio por alternativa (`api/app/ia/alternativas.schema.json`, PR #284) y `ejecutar_pruebas` distingue
«pasan» de «no se pudo validar» (`api/app/aislado.py`, PR #286). Pendiente: que la profesora ratifique qué entiende por
«óptima» (no se preguntó en la revisión del 4-nov).
