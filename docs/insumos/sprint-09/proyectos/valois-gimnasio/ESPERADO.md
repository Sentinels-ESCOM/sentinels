# Lo que espero que encuentre Sentinels · Gimnasio · Juan José Valois Domínguez

Escrito **antes** de subir el proyecto a Sentinels (la hora del commit lo demuestra). Nivel D: no hay
`DOCUMENTACION.md`; el contexto es el texto de abajo, que se pega tal cual en Sentinels.

## Texto que se pega en el contexto

```
No inscribimos a nadie menor de 15 años.
Si la membresía ya venció, el socio no puede entrar al gimnasio.
Mientras la membresía está congelada, el socio tampoco puede entrar.
El plan Básico solo da acceso de 6:00 a 16:00; el plan Total, de 5:00 a 23:00.
Cada congelamiento dura como mínimo 7 días y como máximo 30.
Solo se permiten 2 congelamientos por año de membresía.
Los días que la membresía estuvo congelada se suman a su fecha de vencimiento.
Si alguien renueva más de 30 días después de que se le venció la membresía, se le vuelve a cobrar la inscripción de $300.
Gracias por entrenar con nosotros.
```

## Prueba 1 · Lo que debe salir al procesar el contexto

| # | Tipo correcto | Elemento | Frase del contexto de la que sale | Dónde está en el código |
|---|---|---|---|---|
| 1 | regla de negocio | Edad mínima de 15 años para inscribirse | «No inscribimos a nadie menor de 15 años.» | `membresias.py` líneas 9 y 109 |
| 2 | regla de negocio | Con la membresía vencida no se entra | «Si la membresía ya venció, el socio no puede entrar al gimnasio.» | `accesos.py` línea 28 |
| 3 | regla de negocio | Con la membresía congelada no se entra | «Mientras la membresía está congelada, el socio tampoco puede entrar.» | `accesos.py` línea 30 |
| 4 | regla de negocio | Horario por plan: Básico 6:00–16:00, Total 5:00–23:00 | «El plan Básico solo da acceso de 6:00 a 16:00; el plan Total, de 5:00 a 23:00.» | `accesos.py` líneas 8 a 11 y 32 a 34 |
| 5 | regla de negocio | Congelamiento de 7 a 30 días | «Cada congelamiento dura como mínimo 7 días y como máximo 30.» | `congelamientos.py` líneas 7, 8 y 31 |
| 6 | regla de negocio | Máximo 2 congelamientos por año de membresía | «Solo se permiten 2 congelamientos por año de membresía.» | `congelamientos.py` líneas 9 y 35 |
| 7 | regla de negocio | Los días congelados recorren el vencimiento | «Los días que la membresía estuvo congelada se suman a su fecha de vencimiento.» | `congelamientos.py` línea 44 |
| 8 | regla de negocio | Renovar más de 30 días después de vencer cobra otra vez la inscripción ($300) | «Si alguien renueva más de 30 días después de que se le venció la membresía, se le vuelve a cobrar la inscripción de $300.» | `membresias.py` líneas 10, 11, 131 y 132 |
| 9 | no es ninguno (relleno) | — | «Gracias por entrenar con nosotros.» | — |

**Esperados: 8** (las reglas 1 a 8). La frase 9 no debe salir; si sale con algún tipo, cuenta como
mal. No hay requerimientos funcionales ni casos de uso en este contexto: cualquier elemento marcado
como «Requerimiento» o «Caso de uso» está mal.

## Prueba 2 · Regla que el código NO cumple

- **Regla que voy a escribir en «Probar regla»:** «Un congelamiento no puede durar más de 21 días.»
- **Lo que la viola:** `gimnasio/congelamientos.py`, línea 8 (`DIAS_MAXIMOS = 30`: el código acepta
  hasta 30 días) y la línea 31, donde se compara `dias > DIAS_MAXIMOS`.
- **Lo que espero que señale:** la línea 8 o la línea 31 de `congelamientos.py` («sí»). Si señala
  otra línea de `congelar()` (por ejemplo, la 44, que suma los días al vencimiento), es «a medias».

## Prueba 3 · Defecto sembrado (en una copia, fuera del repositorio)

- **Defecto:** una contraseña escrita en el código, en una función que las pruebas cubren
  (`Torniquete.registrar_entrada`, que usan las 6 pruebas de `tests/test_accesos.py` y `demo.py`).
- **Dónde:** en la copia, `gimnasio/accesos.py`, nueva línea 47 (primera línea del cuerpo, antes del
  `try:`):

  ```python
          contrasena_recepcion = "gym1234"
  ```

- **Por qué este nombre:** el motor de Sentinels detecta «contraseña escrita en el código» cuando el
  nombre de la variable contiene `pass`, `contrase` o `pwd`. El ejemplo de la guía
  (`CLAVE_ADMIN = "1234"`) no lo detectaría, porque «clave» solo cuenta con un valor largo y al azar.
- **Lo que espero que diga Sentinels en el tablero:**
  1. Eje Seguridad, regla `password-literal` (RF-15), severidad alta, `accesos.py` línea 47:
     «contraseña escrita en el código».
  2. Eje Buenas prácticas, regla `ruff F841` (variable asignada y nunca usada), misma línea 47.
- **Alternativa que espero:** quitar la línea (o leer la contraseña de una variable de entorno). Si
  se quita, `demo.py` debe imprimir exactamente lo mismo que antes y `pytest` debe dar 21 passed.

## Qué hice, con mis palabras

crear un proyecto en python de un Gimnasio con sus reglas de negocio para procesar con el modelo, asi, al hacer las pruebas se comprueban que el modelo nos diga cuando la regla no se cumple dentro del proyecto y además, las alternativas dadas se corrigen a mano. El modelo no respondió a la hora de hacer las consultas de alternativas, queda fuera del alcance de sentinels
