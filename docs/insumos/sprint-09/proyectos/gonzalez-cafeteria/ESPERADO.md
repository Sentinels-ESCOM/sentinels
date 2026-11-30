# ESPERADO: lo que se espera que Sentinels encuentre en este proyecto

Escrito **antes** de subir el proyecto a Sentinels (la hora del commit lo demuestra). Nivel de la
documentación: **C** (solo requerimientos funcionales, como los pediría el dueño de la cafetería). Todo
lo de abajo sale de `DOCUMENTACION.md`; cada fila cita la frase tal cual.

## 1. Tabla de elementos (prueba 1)

| # | Tipo correcto | Elemento | Frase de DOCUMENTACION.md de la que sale |
|---|---|---|---|
| 1 | Requerimiento funcional | Armar un pedido con productos del menú y sus piezas | «el sistema debe permitir armar un pedido escogiendo productos del menú y cuántas piezas de cada uno» |
| 2 | Requerimiento funcional | Quitar un producto del pedido antes de cobrar | «se debe poder quitar un producto del pedido antes de cobrarlo» |
| 3 | Requerimiento funcional | Avisar que un producto no está disponible | «el sistema debe avisar en el momento que no está disponible» |
| 4 | Requerimiento funcional | Marcar el pedido para comer aquí o para llevar | «Hay que poder marcar si el pedido es para comer aquí o para llevar» |
| 5 | Requerimiento funcional | Aplicar las promociones que correspondan | «el sistema debe aplicar solo las promociones que correspondan» |
| 6 | Requerimiento funcional | Descontar de las existencias lo vendido al cobrar | «el sistema debe descontar de las existencias lo que se vendió» |
| 7 | Requerimiento funcional | Imprimir el ticket con su desglose | «el sistema debe imprimir el ticket con cada producto, el subtotal, lo que se descontó por promociones, el empaque si es para llevar y el total» |
| 8 | No es ninguno (relleno) | Frase de cortesía | «Muchas gracias por tomarse el tiempo de leerlo.» |
| 9 | No es ninguno (relleno) | Frase de cortesía | «Cualquier duda, aquí estamos.» |
| 10 | No es ninguno (descripción del negocio) | Días que abre la cafetería; no lo pide al sistema ni es un límite que el código cuide | «Abrimos de lunes a domingo» |
| 11 | No es ninguno (detalle técnico, como el ejemplo de la clase) | Cómo se pasan los errores dentro del programa | «Los errores del cobro se le regresan a la función que pidió el cobro.» |
| 12 | No es ninguno (deseo sin medida; sería un requerimiento no funcional, que no es de los tres tipos) | Que sea rápido | «Nos gustaría que todo fuera rápido porque en la mañana se hace fila.» |

**Totales esperados:** 7 requerimientos funcionales, 0 reglas de negocio, 0 casos de uso y 5 frases que
no son ninguno. La documentación no dice ninguna regla de negocio aunque el código tiene 6 (están en
`cafeteria/reglas.py`): un elemento que Sentinels marque como regla de negocio salió de inventar, no de
la documentación.

**Frases dudosas:** la 4 no tiene sujeto («hay que poder…»), pero lo que pide lo hace el sistema, así que
es requerimiento. La 11 se parece a la frase que la profesora señaló en clase. La 12 es un deseo sin
número.

## 2. Regla sembrada (prueba 2)

- **Regla que el código no cumple:** «Un pedido no puede llevar más de 10 artículos.»
- **Qué la viola:** `cafeteria/reglas.py`, línea 7: `MAX_ARTICULOS_POR_PEDIDO = 15`. El límite se usa en
  `cafeteria/pedidos.py`, línea 32 (`if self.articulos() + cantidad > MAX_ARTICULOS_POR_PEDIDO:`).
- **Qué se espera:** que «Probar una regla» señale `cafeteria/reglas.py:7` o `cafeteria/pedidos.py:32`.
  «Sí» si señala cualquiera de las dos; «a medias» si señala otra parte de `pedidos.py` relacionada con
  los artículos; «no» si no señala nada o algo sin relación.

## 3. Defecto sembrado (prueba 3)

- **Dónde:** en una copia de esta carpeta fuera del repositorio, en `cafeteria/pedidos.py`, se agrega como
  línea 3 un `import os` que no se usa. `pedidos.py` lo cubren las 8 pruebas de `tests/test_pedidos.py`.
- **Qué se espera que diga Sentinels:** un hallazgo de buenas prácticas de la regla `ruff F401` (import sin
  usar) en `cafeteria/pedidos.py`, línea 3.
- **Alternativa esperada:** borrar la línea `import os`.
- **Después de aplicarla a mano:** `python -m pytest -q` sigue en 13 passed y `python demo.py` imprime lo
  mismo que antes.
