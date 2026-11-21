# ESPERADO.md · Hotel · Francisco Javier Santiago Illoldi

Escrito **antes** de subir el proyecto a Sentinels. La hora del commit de este archivo es la prueba.
Commit: Documento de lo ESPERADO · Fecha y hora del commit: 21/11/2026 a las 00:50 · Hora de la primera prueba en Sentinels: ______

Nivel de documentación: **B** (solo reglas de negocio). Se pega todo `DOCUMENTACION.md` en el contexto.
 
## Prueba 1 · Lo que espero que clasifique Sentinels

| # | Tipo correcto | Elemento | Frase de DOCUMENTACION.md de la que sale |
|---|---|---|---|
| 1 | regla de negocio | Máximo 14 noches seguidas por reservación | «Nadie puede reservar más de 14 noches seguidas.» |
| 2 | regla de negocio | Un cuarto nunca tiene dos reservaciones que se traslapen (la salida de uno puede ser la llegada de otro) | «Un mismo cuarto nunca puede estar reservado por dos personas la misma noche, aunque sí puede entrar un huésped el mismo día que otro sale.» |
| 3 | regla de negocio | Capacidad: sencilla 2, doble 4, suite 5 | «En un cuarto sencillo caben como máximo 2 personas, en uno doble 4 y en la suite 5.» |
| 4 | regla de negocio | Máximo 2 reservaciones activas por huésped | «Cada huésped puede tener como máximo 2 reservaciones activas a la vez.» |
| 5 | regla de negocio | No se acepta una llegada en fecha pasada | «No se aceptan reservaciones con llegada en una fecha que ya pasó.» |
| 6 | regla de negocio | Temporada alta (15-dic a 5-ene y 1-jul a 15-ago) con 30 % de recargo | «La temporada alta va del 15 de diciembre al 5 de enero y del 1 de julio al 15 de agosto, y esas noches cuestan 30 % más.» |
| 7 | regla de negocio | Mínimo de 3 noches si alguna noche es de temporada alta | «Si alguna noche cae en temporada alta, la reservación debe ser de 3 noches como mínimo.» |
| 8 | regla de negocio | 10 % de descuento desde 7 noches | «Quien se queda 7 noches o más recibe 10 % de descuento sobre el total.» |
| 9 | regla de negocio | Cancelación gratis con 48 horas o más; si no, se cobra la primera noche | «Si se cancela con 48 horas o más de anticipación a las 15:00 del día de llegada no se cobra nada; si es con menos tiempo, se cobra la primera noche.» |
| 10 | regla de negocio | No se cancela una reservación que ya empezó o ya está cancelada | «Una reservación que ya empezó o que ya se canceló no se puede cancelar.» |
| 11 | no es ninguno | (descripción del hotel y relleno) | «Somos un hotel pequeño con tres tipos de cuartos: sencillo, doble y suite.» y «Queremos que los huéspedes se sientan como en casa y que todo sea rápido y sin complicaciones.» |
| 12 | no es ninguno | (dato de precios, no es una regla ni una acción) | «Las tarifas base son de 800 pesos la sencilla, 1 200 la doble y 2 500 la suite por noche.» |
| 13 | no es ninguno | (relleno) | «Gracias por su preferencia.» |

Total esperado: **10 reglas de negocio**, 0 requerimientos, 0 casos de uso y 3 «no es ninguno» (filas 11 a 13; la 11 reúne dos frases de relleno).

Cómo cuento: bien ÷ mostrados = elementos que Sentinels mostró con el tipo correcto ÷ elementos mostrados. Esperados encontrados ÷ esperados = de mis 10 reglas, cuántas aparecen con el tipo «Regla de negocio» ÷ 10. Si Sentinels muestra requerimientos o casos de uso, cuentan como mal.

## Prueba 2 · Regla sembrada (el código no la cumple)

Regla que escribo en «Probar regla»: «No se aceptan reservaciones con llegada en una fecha que ya pasó.» (RN de la fila 5)

Lo que la viola: `hotel/reservas.py`, método `Hotel.reservar`, líneas 41 a 44. Ahí se revisa que la salida sea posterior a la llegada y el máximo de noches, pero **nunca se compara la llegada con la fecha de hoy**. Comprobado a mano: una reservación del 1 al 3 de marzo de 2020 queda «activa».

Lo que espero de Sentinels: que señale `reservas.py` en `reservar` (líneas 41 a 54) como el lugar relacionado y diga que el código **no** la cumple. Si señala solo la validación de fechas de las líneas 43 a 44 será «sí»; si señala otra regla relacionada (por ejemplo `esta_libre`), será «a medias»; si no señala nada o dice que se cumple, será «no».

## Prueba 3 · Defecto sembrado (en una copia: `santiago-illoldi-hotel-copia`)

Defecto: un **import que no se usa**. En `hotel/cancelaciones.py` se agrega `import os` como línea 3, debajo de `from datetime import datetime, time`. El módulo lo cubren las pruebas `test_cancelar_con_48_horas_o_mas_es_gratis`, `test_cancelar_con_menos_de_48_horas_cobra_la_primera_noche` y `test_calcular_cargo_directo`.

Lo que espero: Sentinels muestra un hallazgo de import sin uso en `cancelaciones.py`, línea 3, de severidad baja, en «Buenas prácticas». Al pedir «Proponer alternativas», la alternativa es **borrar esa línea**. Dirá «no se pudo validar» porque no hay entorno aislado en lo desplegado; eso es normal.

Después de aplicarla a mano: `python -m pytest -q` da **21 passed** y la salida de `python demo.py` es idéntica a la del original (comprobado antes con el defecto: pytest también da 21 passed y la demostración es idéntica; es un defecto que no cambia el comportamiento).
