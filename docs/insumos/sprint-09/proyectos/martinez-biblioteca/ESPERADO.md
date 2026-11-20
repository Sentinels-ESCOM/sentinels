# ESPERADO: lo que se espera que Sentinels encuentre en este proyecto

Escrito **antes** de subir el proyecto a Sentinels (la hora del commit lo demuestra). Nivel de la
documentación: **A** (reglas de negocio, requerimientos funcionales y casos de uso). Todo lo de abajo
sale de `DOCUMENTACION.md`; cada fila cita la frase tal cual.

## 1. Tabla de elementos (prueba 1)

| # | Tipo correcto | Elemento | Frase de DOCUMENTACION.md de la que sale |
|---|---|---|---|
| 1 | Regla de negocio | Máximo de 3 libros prestados por socio | «Cada socio puede tener como máximo 3 libros prestados al mismo tiempo» |
| 2 | Regla de negocio | El préstamo dura 14 días | «Los préstamos duran 14 días, contados desde el día en que el socio se lleva el libro» |
| 3 | Regla de negocio | Multa de 5 pesos por día de retraso, con tope de 100 por libro | «por cada día de retraso son 5 pesos, pero la multa de un libro nunca pasa de 100 pesos» |
| 4 | Regla de negocio | Con multas sin pagar no se puede pedir prestado | «Mientras un socio tenga multas sin pagar, no puede pedir otro libro hasta que las pague» |
| 5 | Regla de negocio | Un libro apartado por otro socio no se presta | «ese libro no se le presta a nadie más mientras siga apartado» |
| 6 | Regla de negocio | Los libros de consulta nunca salen | «los libros de consulta, los de la sala, nunca salen de la biblioteca» |
| 7 | Requerimiento funcional | Dar de alta libros y socios (sin repetir) | «El sistema debe permitir dar de alta libros y socios» |
| 8 | Requerimiento funcional | Buscar libros por parte del título | «debe permitir buscar libros por una parte del título» |
| 9 | Requerimiento funcional | Registrar el préstamo con su fecha límite | «el sistema debe registrar el préstamo de un libro a un socio con su fecha límite» |
| 10 | Requerimiento funcional | Registrar la devolución y calcular la multa | «el sistema debe registrar la devolución de un libro y calcular la multa si llegó tarde» |
| 11 | Requerimiento funcional | Apartar un libro para un socio | «el sistema debe permitir apartar un libro para un socio» |
| 12 | Requerimiento funcional | Resumen de libros del socio y sus vencimientos | «el sistema debe mostrar un resumen de los libros que tiene un socio y cuándo vencen» |
| 13 | Requerimiento funcional | Cobrar las multas pendientes de un socio | «el sistema debe permitir cobrar las multas pendientes de un socio» |
| 14 | Caso de uso | Prestar un libro | «Caso de uso 1, prestar un libro: la persona del mostrador captura el número de socio y el código del libro» |
| 15 | Caso de uso | Devolver un libro | «Caso de uso 2, devolver un libro: el socio entrega el libro en el mostrador» |
| 16 | Caso de uso | Apartar un libro | «Caso de uso 3, apartar un libro: el socio pide que le guarden un libro que quiere llevarse después» |
| 17 | No es ninguno (relleno) | Frase de cortesía | «Gracias por su apoyo.» |
| 18 | No es ninguno (detalle técnico) | Dónde se guardan los datos; no es regla, requerimiento ni caso de uso | «Los datos se guardan en memoria usando diccionarios de Python y se pierden al cerrar el programa.» |

**Totales esperados:** 6 reglas de negocio, 7 requerimientos funcionales, 3 casos de uso, 2 que no son
ninguno = **18 elementos**; **16 son esperados** (los que Sentinels debería encontrar). Los 2 «no es
ninguno» cuentan como error si Sentinels los clasifica como alguno de los tres tipos.

## 2. Regla para la prueba 2 (una regla que el código no cumple)

**Regla a escribir en «Probar una regla»:** «Ningún socio puede tener más de 2 libros prestados a la vez.»

- **Qué la viola:** `biblioteca/prestamos.py` línea **9** (`MAX_LIBROS_POR_SOCIO = 3`), que se usa en la
  comparación de la línea **66** (`if len(self.activos_de(socio.numero)) >= MAX_LIBROS_POR_SOCIO:`): el
  código deja llegar a 3 libros, no a 2. La prueba `test_maximo_tres_libros_a_la_vez` lo confirma.
- **Qué espero que señale Sentinels:** que la regla **no se cumple**, citando `prestamos.py` línea 9 o 66
  y diciendo que el límite programado es 3 y no 2. Resultado aceptable: «sí la señaló». Si solo dice que
  hay un límite de libros sin notar la diferencia entre 2 y 3, cuenta como «a medias».

## 3. Defecto para la prueba 3 (se siembra **en la copia**, no en este repo)

- **Defecto de la lista cerrada:** RF-18, concatenación de cadenas dentro de un bucle.
- **Dónde:** función `resumen_socio` de `biblioteca/prestamos.py` (líneas 92 a 102 de este repo), que
  está cubierta por `test_resumen_del_socio`. En la copia, se cambia el `", ".join(...)` (líneas 98 a 101)
  por un bucle que va armando una cadena con `+=` sobre la variable `detalle`.
- **Qué espero que diga Sentinels:** un hallazgo de optimización en `prestamos.py`, en esa función, sobre
  concatenar cadenas en un bucle, con la alternativa de armar una lista y usar `", ".join(...)`.
- **Cómo se comprueba que la alternativa conserva el comportamiento:** `python demo.py` imprime la misma
  línea de resumen y `python -m pytest -q` sigue en 20 pruebas verdes.
