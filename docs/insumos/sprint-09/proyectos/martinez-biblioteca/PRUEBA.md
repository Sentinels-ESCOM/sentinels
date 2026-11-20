# Prueba manual · Biblioteca · Luis Fernando Martínez González

Web: https://sentinels-web-phi.vercel.app · Fecha y hora: jueves 19-nov, 22:23 a 22:27 · Computadora: laptop de Luis (Chrome) · Modelo: «Proveedor: gemini» (gemini-3.5-flash-lite)

## 0. El proyecto corre

Comando: `py -3.12 demo.py` · `py -3.12 -m pytest -q` → **20 passed** en 0.14 s · Python 3.12 (pytest 9.2.0) · laptop de Luis, jueves 19-nov 18:49. La demostración termina sin error con sus 5 pasos (multa de 45 pesos). (captura: `capturas/0-corre.png`)

## 1. Clasificación del contexto

Contexto pegado: `DOCUMENTACION.md` completo (nivel A).

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien? |
|---|---|---|---|---|---|
| E1 | Cada socio puede tener como máximo 3 libros prestados al mismo tiempo | Regla de negocio | Regla de negocio (1) | sí | bien |
| E2 | Los préstamos duran 14 días | Regla de negocio | Regla de negocio (2) | sí | bien |
| E3 | Por cada día de retraso se cobran 5 pesos de multa | Regla de negocio | Regla de negocio (3, primera mitad) | sí | bien |
| E4 | La multa de un libro nunca pasa de 100 pesos | Regla de negocio | Regla de negocio (3, segunda mitad) | sí | bien |
| E5 | Mientras un socio tenga multas sin pagar, no puede pedir otro libro hasta que las pague | Regla de negocio | Regla de negocio (4) | sí | bien |
| E6 | Si un socio aparta un libro, ese libro no se le presta a nadie más mientras siga apartado | Regla de negocio | Regla de negocio (5) | sí | bien |
| E7 | Los libros de consulta nunca salen de la biblioteca | Regla de negocio | Regla de negocio (6) | sí | bien |
| E8 | El sistema debe permitir dar de alta libros y socios, con su código o su número, y no debe aceptar dos con el mismo | Requerimiento | Requerimiento funcional (7) | sí | bien |
| E9 | El sistema debe permitir buscar libros por una parte del título, sin importar si se escribe con mayúsculas o minúsculas | Requerimiento | Requerimiento funcional (8) | sí | bien |
| E10 | El sistema debe registrar el préstamo de un libro a un socio con su fecha límite | Requerimiento | Requerimiento funcional (9) | sí | bien |
| E11 | El sistema debe registrar la devolución de un libro y calcular la multa si llegó tarde | Requerimiento | Requerimiento funcional (10) | sí | bien |
| E12 | El sistema debe permitir apartar un libro para un socio | Requerimiento | Requerimiento funcional (11) | sí | bien |
| E13 | El sistema debe mostrar un resumen de los libros que tiene un socio y cuándo vencen | Requerimiento | Requerimiento funcional (12) | sí | bien |
| E14 | El sistema debe permitir cobrar las multas pendientes de un socio | Requerimiento | Requerimiento funcional (13) | sí | bien |
| E15 | La persona del mostrador captura el número de socio y el código del libro para prestar un libro | Caso de uso | Caso de uso (14) | sí | bien |
| E16 | La persona del mostrador captura la devolución y el sistema calcula si hay multa | Caso de uso | Caso de uso (15) | sí | bien |
| E17 | La persona del mostrador aparta un libro a nombre de un socio | Caso de uso | Caso de uso (16) | sí | bien |

Mostró 17 elementos (7 reglas, 7 requerimientos, 3 casos de uso); los 17 bien y sus 17 frases de origen existen tal cual en `DOCUMENTACION.md` (comprobado con un script que compara el texto sin saltos de línea). No marcó el relleno («Gracias por su apoyo.») ni el detalle técnico de los diccionarios. La regla esperada 3 (multa de 5 pesos con tope de 100) la separó en dos reglas, las dos correctas.

**Bien ÷ mostrados = 17 ÷ 17 = 100 %** · **Esperados encontrados ÷ esperados = 16 ÷ 16 = 100 %** · Contado antes de corregir nada; no se usó «Guardar lista». Gastó 1 consulta.

Repetición para la captura (viernes 20-nov, 16:03): los 17 elementos de la primera vez no se habían guardado, así que se volvió a procesar el mismo contexto. Salieron los mismos 17 (7 reglas, 7 requerimientos, 3 casos de uso). Esta vez sí se aceptaron los 17 y se guardó la lista; la página «Reglas de negocio» muestra las 7 reglas. Gastó 1 consulta. (captura: `capturas/1-contexto.jpg`)

## 2. Regla sembrada

Regla: «Ningún socio puede tener más de 2 libros prestados a la vez.» · Lo que la viola: `biblioteca/prestamos.py`,
línea 9 (`MAX_LIBROS_POR_SOCIO = 3`) y la comparación de la línea 66 · Espero que la señale como no cumplida, citando
la línea 9 o la 66.

¿La señaló? **sí**. «3 lugares donde la regla podría no cumplirse», [IA] sin validar, gemini-3.5-flash-lite, 16 832 tokens, 8 archivos revisados:
- `biblioteca/prestamos.py:9`: la constante define un máximo de 3 libros por socio, lo cual contradice la regla.
- `biblioteca/prestamos.py:66`: la validación permite hasta 3 libros en lugar de 2.
- `tests/test_prestamos.py:33`: la prueba comprueba un límite de 3 (no lo esperaba; es correcto).

Repetición para la captura (viernes 20-nov, 16:04, misma regla, ya con el contexto guardado): **sí**, esta vez «5 lugares», [IA] sin validar, 16 918 tokens, 8 archivos revisados: los mismos 3 y además `biblioteca/prestamos.py:68` (el mensaje «ya tiene 3 libros») y `tests/test_prestamos.py:38` (la prueba espera «3 libros»). Los 5 son correctos (revisados contra el código). La cantidad cambia entre una corrida y otra: el modelo no da siempre la misma lista. Gastó 1 consulta. (captura: `capturas/2-regla.jpg`)

## 3. Defecto sembrado

Defecto: concatenación de cadenas en un bucle (`+=` sobre `detalle`) en `resumen_socio`, `biblioteca/prestamos.py`
(en la copia, no en el repo) · Proyecto `martinez-biblioteca-copia`, viernes 20-nov 15:55–16:00.

¿Lo encontró? **sí**. El análisis (45 hallazgos, 23 reglas) lo marca dos veces: `biblioteca/prestamos.py:101` y `:102`,
regla propia `concatenacion-en-bucle`, RF-18, severidad baja. (captura: `capturas/3-hallazgo.jpg`)

Alternativa: «Proponer alternativas» dio **1** (gemini-3.5-flash-lite, 1 consulta; el primer intento respondió «el
proveedor no contestó» y no descontó consulta). Cambia las 5 líneas del bucle por
`partes = [f"{prestamo.codigo_libro} (vence {prestamo.fecha_limite})" for prestamo in activos]` y
`detalle = ", ".join(partes)`. Revisión de Sentinels: sintaxis bien · regla resuelta (2 → 0) · **aparece 1 hallazgo
nuevo** (`ruff E501`, la línea nueva mide 101 caracteres) · pruebas en el entorno aislado: no se pudieron correr (está
apagado en el servidor). Por eso Sentinels **no la recomienda**. (captura: `capturas/3-alternativa.jpg`)

Alternativa aplicada a mano en la copia, tal como la propuso. Después de aplicarla: `py -3.12 -m pytest -q` →
**20 passed, 0 failed** · demo igual: **sí** (las mismas 5 secciones y líneas que antes) · Python 3.12, laptop de Luis,
viernes 20-nov 16:00. (captura: `capturas/3-despues.png`)

Conclusión (3 líneas):
1. Sentinels sí encontró el defecto sembrado (`concatenacion-en-bucle` en `prestamos.py:101-102`) en el primer análisis; con el contexto completo clasificó bien los 17 elementos y señaló la regla sembrada.
2. La alternativa de la IA arregla el hallazgo y conserva el comportamiento (20 pruebas en verde y la misma demostración), pero Sentinels no la recomendó: agregó una línea demasiado larga (`E501`) y el entorno aislado está apagado. La apliqué a mano sabiendo que no era «recomendada».
3. Falta mejorar dos cosas: el motor marca como código muerto las funciones de `tests/` (21 de los 45 hallazgos), y «Probar una regla» no da siempre la misma lista (3 lugares el jueves, 5 el viernes, todos correctos).

## Qué hice, con mis palabras

Armé el proyecto Biblioteca con Claude Code: tres módulos (catálogo, préstamos y multas) con 6 reglas de negocio, una demostración de 5 pasos y 20 pruebas. Escribí la documentación completa (nivel A) y el `ESPERADO.md` antes de subirlo, para que la comparación fuera honesta. Lo subí a la web publicada y corrí las tres pruebas: la clasificación del contexto, una regla que el código no cumple (máximo 2 libros) y un defecto sembrado en una copia, que corregí con la alternativa de la IA y volví a probar con Python 3.12. Al probar encontré dos fallas de la web que impedían hacerlo (la portada con la sesión vencida y el error de la API que hacía ver un proyecto nuevo como ajeno); se corrigieron y se publicaron antes de terminar la prueba 3.
