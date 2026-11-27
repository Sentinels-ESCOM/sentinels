# Prueba manual · Cafetería · Diego González Hernández

Web: https://sentinels-web-phi.vercel.app · Fecha y hora: 21-nov-2026, de 13:57 a 14:59 · Computadora: laptop de
Diego (Windows 11, Python 3.11; el proyecto no usa nada propio de 3.12) · Modelo: `gemini-3.5-flash-lite` (lo que
dicen «Probar una regla» y «Proponer alternativas»)

## 0. El proyecto corre

Comando: `python demo.py` · `python -m pytest -q` → **13 passed** (1 aviso de una librería de pytest instalada en la
computadora, no del proyecto) (captura: `capturas/0-corre.png`, repetida a las 14:59 para que se lea completa; la primera línea es un intento
de correr `demo.py` desde la carpeta `capturas`, que no cuenta)

## 1. Clasificación del contexto

Contexto pegado: todo `DOCUMENTACION.md` (nivel C). «Procesar con IA» a las 14:09 y otra vez a las 14:51 para tomar las
capturas con la barra de direcciones; las dos veces dio los mismos 7 elementos con los mismos tipos. La lista se contó tal
como la dio el modelo, sin editarla ni guardarla.

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien? |
|---|---|---|---|---|---|
| E1 | El sistema debe permitir armar un pedido escogiendo productos del menú y cuántas piezas de cada uno | Requerimiento | Requerimiento funcional (ESPERADO 1) | Sí | Bien |
| E2 | Se debe poder quitar un producto del pedido antes de cobrarlo | Caso de uso | Requerimiento funcional (ESPERADO 2) | Sí | **Mal** |
| E3 | El sistema debe avisar en el momento que no está disponible un producto cuando ya no hay | Requerimiento | Requerimiento funcional (ESPERADO 3) | Sí | Bien |
| E4 | Hay que poder marcar si el pedido es para comer aquí o para llevar | Requerimiento | Requerimiento funcional (ESPERADO 4) | Sí | Bien |
| E5 | El sistema debe aplicar solo las promociones que correspondan al momento de pagar | Regla de negocio | Requerimiento funcional (ESPERADO 5) | Sí | **Mal** |
| E6 | El sistema debe descontar de las existencias lo que se vendió cuando se cobra | Requerimiento | Requerimiento funcional (ESPERADO 6) | Sí | Bien |
| E7 | El sistema debe imprimir el ticket con cada producto, el subtotal, lo que se descontó por promociones, el empaque si es para llevar y el total | Requerimiento | Requerimiento funcional (ESPERADO 7) | Sí | Bien |

**Bien ÷ mostrados = 5 ÷ 7 = 71 %.** **Esperados encontrados ÷ esperados = 7 ÷ 7 = 100 %** (los 7 requerimientos
salieron, aunque 2 con el tipo equivocado; con el tipo correcto, 5 ÷ 7 = 71 %). Ninguna de las 5 frases que no son
elemento salió en la lista: ni el relleno, ni «Abrimos de lunes a domingo», ni la frase técnica de los errores (la del
ejemplo de la clase), ni «que todo fuera rápido». Las 7 frases de origen existen en `DOCUMENTACION.md` (el modelo a veces
la recortó o la empezó desde «Lo primero es que…», pero el texto es el del documento).

Los dos errores: E2 no tiene sujeto («se debe poder…») y el modelo lo leyó como una acción de una persona; E5 dice
«solo las promociones que correspondan» y el modelo tomó el «solo» como un límite del negocio. Las dos frases son algo
que hace el sistema.

(capturas: `capturas/1-contexto.png` con E1 a E4 y `capturas/2-contexto.png` con E4 a E7, de las 14:51)

## 2. Regla sembrada

Regla: «Un pedido no puede llevar más de 10 artículos.» · Lo que la viola: `cafeteria/reglas.py`, línea 7
(`MAX_ARTICULOS_POR_PEDIDO = 15`) y su uso en `cafeteria/pedidos.py`, línea 32 · **¿La señaló? Sí**

Se probó dos veces (14:14 y 14:53, la segunda para la captura con la barra de direcciones). La segunda mostró «4 lugares
donde la regla podría no cumplirse», marcados `[IA] sin validar`, con 15,952 tokens y 9 archivos revisados:

| Lugar | Lo que dijo Sentinels | ¿Es cierto? |
|---|---|---|
| `cafeteria\reglas.py:7` | «La constante MAX_ARTICULOS_POR_PEDIDO está configurada en 15 en lugar de 10.» | Sí: es la línea esperada |
| `demo.py:57` | «Se intenta y verifica un límite de 16 artículos en lugar de 10.» | Sí: la demo prueba el rechazo del artículo 16 |
| `tests\test_pedidos.py:15` | «La prueba verifica que se permitan hasta 15 artículos en vez del límite de 10 solicitado.» | Sí |
| `tests\test_pedidos.py:18` | «Se agregan 5 artículos adicionales asumiendo un máximo de 15 en lugar de 10.» | Sí |

La primera vez dio 2 lugares (`reglas.py:7` y `test_pedidos.py:15`): el mismo hallazgo principal, con otra cantidad de
lugares extra. Ninguna de las dos señaló `cafeteria/pedidos.py:32`, donde se usa la constante; con la línea 7 basta para
encontrar el problema.

(captura: `capturas/3-reglas.png`, 14:53)

## 3. Defecto sembrado

Defecto: `import os` sin usar en `cafeteria/pedidos.py` de la copia. `ESPERADO.md` decía línea 3; en la copia quedó en
la **línea 2** (justo después del docstring, sin la línea en blanco), y así lo reportó Sentinels.

**¿Lo encontró? Sí** (14:40): `cafeteria\pedidos.py:2`, regla `ruff F401`, «`os` imported but unused», severidad baja,
buenas prácticas, instrumento ruff 0.15.1 (captura: `capturas/4-hallazgo.png`, repetida a las 14:56 con la barra de direcciones; proyecto «Cafeteria-copia»,
análisis de las 14:39, 30 hallazgos).

**Alternativa:** «Proponer alternativas» dio una sola, `alt-1`, que borra la línea `import os`. Sentinels dijo «Ninguna
alternativa se puede recomendar» porque las pruebas no se pudieron ejecutar («El entorno aislado no está disponible en el
servidor»); las tres revisiones sin ejecutar pasaron: sintaxis, `regla_resuelta` («ruff F401 en cafeteria\pedidos.py: 1
antes, 0 después») y `sin_hallazgos_nuevos`. La explicación del modelo: «Solo existe una forma directa de resolver una
importación no utilizada, que es removiendo la sentencia de importación correspondiente.»

(captura de la alternativa: `capturas/6-alternativa.png`, tomada otra vez con la barra de direcciones; la segunda vez el
modelo propuso el mismo cambio, borrar `import os`, y lo explicó con otras palabras: «Solo existe una manera lógica de
resolver una importación no utilizada, que es eliminándola del código.»)

**Alternativa aplicada:** a mano, se borró la línea `import os` en la copia.

Después de aplicarla: **pytest 13 passed / 0 failed** · **demo igual: sí** (los mismos totales, 122.55, 177.55 y 123.20,
y los mismos cuatro rechazos) (captura: `capturas/5-despues.png`, 14:45)

Conclusión: Funcionó lo que depende del código: Sentinels encontró la regla de 10 artículos en la constante de reglas.py y detectó el import os; al borrarlo como propuso, las 13 pruebas siguieron pasando y la demo salió igual.
Falló la clasificación de 2 de 7 frases: «se debe poder quitar un producto» salió como caso de uso y «aplicar solo las promociones que correspondan» salió como regla de negocio, aunque las dos las hace el sistema.
Creo que falló porque la primera no dice quién hace la acción y el modelo pensó en una persona, y en la segunda la palabra «solo» suena a un límite del negocio.

## Qué hice, con mis palabras

Hice un programa pequeño de una cafetería con 6 reglas, como el máximo de 15 artículos, el combo con descuento y el 2x1 de lunes a jueves, y sus pruebas.
Escribí la documentación como si fuera el dueño, solo con lo que debe hacer el sistema, y antes de probar anoté qué esperaba en ESPERADO.md.
Lo subí a Sentinels y clasificó bien 5 de 7 frases; también encontró la regla que puse a propósito y el import que no se usaba.
Lo que más me sirvió fue ver que el modelo se confunde cuando la frase no tiene sujeto.
