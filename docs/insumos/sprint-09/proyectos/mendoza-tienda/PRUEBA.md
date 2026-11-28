# Registro de pruebas manuales en Sentinels

Este archivo registra las pruebas manuales de A11.3, A11.4 y A11.5. Los resultados observados corresponden a la información proporcionada para esta entrega.

## A11.3 — Prueba 1: clasificación del contexto

**Hora del análisis:** 2026-11-28 13:23.

**Origen del proyecto:** original, hecho para esta actividad.

| # Sentinels | Elemento mostrado (frase de origen completa y su ID R/RF/CU) | Tipo que dio | Tipo correcto | ¿La frase existe en DOCUMENTACION.md? | ¿Bien o mal? |
|---|---|---|---|---|---|
| E1 | R01 — La cantidad agregada al carrito debe ser un entero mayor que cero. | Regla de negocio | Regla de negocio | Sí | Bien |
| E2 | R02 — La cantidad acumulada de un producto en el carrito no puede superar las existencias disponibles al agregarlo. | Regla de negocio | Regla de negocio | Sí | Bien |
| E3 | R03 — Un cupón solo se acepta si está activo y el subtotal alcanza su compra mínima. | Regla de negocio | Regla de negocio | Sí | Bien |
| E4 | R04 — El descuento aplicado es el porcentaje del subtotal indicado por el cupón y nunca supera el subtotal. | Regla de negocio | Regla de negocio | Sí | Bien |
| E5 | R05 — El envío cuesta 99 pesos cuando el subtotal previo al descuento es menor a 500 pesos y es gratis desde 500 pesos. | Regla de negocio | Regla de negocio | Sí | Bien |
| E6 | R06 — No se puede confirmar un pedido con el carrito vacío. | Regla de negocio | Regla de negocio | Sí | Bien |
| E7 | R07 — Al confirmar un pedido, se validan de nuevo todas las existencias antes de descontar ninguna; si una partida no tiene existencias suficientes, el inventario no cambia y el carrito se conserva. | Regla de negocio | Regla de negocio | Sí | Bien |
| E8 | R08 — Cada pedido confirmado debe registrar la fecha y hora de confirmación. | Regla de negocio | Regla de negocio | Sí | Bien |
| E9 | RF-01 — El sistema permite agregar al carrito un producto existente del catálogo con la cantidad solicitada. | Requerimiento | Requerimiento funcional | Sí | Bien |
| E10 | RF-02 — Al confirmar el pedido, el sistema calcula y conserva el subtotal, el descuento, el envío y el total. | Requerimiento | Requerimiento funcional | Sí | Bien |
| E11 | RF-03 — Al confirmar el pedido, el sistema crea un pedido con sus partidas y descuenta las unidades vendidas del inventario. | Requerimiento | Requerimiento funcional | Sí | Bien |
| E12 | CU-01 — El cliente agrega productos disponibles del catálogo a su carrito, aplica un cupón vigente y confirma un pedido con número y total. | Caso de uso | Caso de uso | Sí | Bien |

- **bien ÷ mostrados: 12 ÷ 12**.
- **esperados encontrados ÷ esperados: 12 ÷ 12**.
- **Nota:** ESPERADO.md contiene 21 filas: 12 elementos reales y 9 filas «no es ninguno» de relleno o contexto. Sentinels no mostró las 9 filas de relleno, como corresponde. La lectura de «esperados» como los 12 elementos reales debe confirmarse con la guía 8.
- **Capturas:**
  - [ZIP y contexto procesado](capturas/01-zip-y-contexto-procesado-vercel.png)
  - [Elementos clasificados 02a](capturas/02a-elementos-clasificados-vercel.png)
  - [Elementos clasificados 02b](capturas/02b-elementos-clasificados-vercel.png)
  - [Elementos clasificados 02c](capturas/02c-elementos-clasificados-vercel.png)
  - [Elementos clasificados 02d](capturas/02d-elementos-clasificados-vercel.png)

## A11.4 — Prueba 2: regla que el código no cumple

| Regla escrita antes de probar | Qué se espera que señale Sentinels | Resultado (sí / no / a medias) | Captura |
|---|---|---|---|
| R08 — Cada pedido confirmado debe registrar la fecha y hora de confirmación. | Tipo esperado: regla de negocio. Se espera que Sentinels señale que `Order`/`checkout()` no registra la fecha ni la hora de confirmación. | Sí la señaló | [Resultado de Probar una regla R08](capturas/03-probar-regla-r08-resultado-vercel.png) |

- **Resultado de Probar una regla:** sí la señaló.
- **Regla probada, literal:** «Cada pedido confirmado debe registrar la fecha y hora de confirmación.»
- **Qué mostró Sentinels:** 2 lugares donde la regla podría no cumplirse, marcados `[IA] sin validar`: `mendoza-tienda/pedidos.py:20` — «La clase Order no incluye un campo para registrar la fecha y hora de confirmación del pedido.»; `mendoza-tienda/pedidos.py:64` — «La función checkout crea la instancia de Order sin proporcionar la fecha y hora de confirmación.» Se revisaron 5 archivos. Modelo gemini-3.5-flash-lite · 10,110 tokens. Quedaron 15 de 20 consultas de IA.
- **Contra lo esperado:** en `pedidos.py`, la línea 20 es el decorador `@dataclass(frozen=True, slots=True)` y no contiene un campo de fecha ni hora. La línea 21 declara la clase `Order` y sus campos comienzan en la línea 22; el objeto no registra confirmación. Coincide con el archivo y la función esperados en la sección (a) de `ESPERADO.md`: esa sección identifica la clase `Order` y el punto de creación en `checkout()`. En `checkout()`, la instancia de `Order` se crea en la línea 64 sin fecha ni hora de confirmación. La comparación coincide en archivo y función con lo esperado.
- **Observación:** R08 también está en el contexto procesado como E8. La pantalla pide una regla que no esté en el contexto.
- **Hora:** 2026-11-28 13:23.
- **Captura:** [Resultado de Probar una regla R08](capturas/03-probar-regla-r08-resultado-vercel.png)

## A11.5 — Prueba 3: defecto sembrado en una copia

### (a) Defecto elegido

- **Defecto:** contraseña escrita en el código.
- **Línea exacta:** `CLAVE_ADMIN = "1234"`.
- **Dónde sembrarlo:** como primera línea del cuerpo de `Cart.add_product()`, en `carrito.py`, justo antes de `product = catalog.get_product(product_id)`.
- **Importante:** la línea se inserta solo en una copia del proyecto. No se inserta en el repositorio.

### (b) Prueba y expectativa

- **Prueba que cubre la función:** `tests/test_tienda.py::test_rechaza_cantidad_cero`.
- **Lo que se espera que diga Sentinels:** tipo `seguridad`, gravedad esperada `alta`; debería señalar una contraseña escrita en el código. Es una expectativa, no un resultado observado.

### (c) Resultado de la prueba

- **¿Sentinels lo encontró?** sí.
- **Hallazgo mostrado:**
  - Archivo y línea: `carrito.py:31`.
  - Severidad: Baja.
  - Estado: Detectado por regla.
  - Regla: `ruff N806`.
  - Requisito funcional: RF-07.
  - Instrumento: `ruff 0.15.1`.
  - Versión del motor: `0.1.0`.
  - Mensaje: `Variable CLAVE_ADMIN in function should be lowercase`.
- **Tipo y gravedad que dio:** regla estática `ruff N806`, severidad Baja.
- **Qué alternativa recomendó:** Sentinels propuso 1 alternativa en `Correcciones propuestas` y mostró este cambio:

  ```diff
  --- a/carrito.py
  +++ b/carrito.py
  @@ -31,2 +31,2 @@
  -         CLAVE_ADMIN = "1234"
  +         clave_admin = "1234"
           product = catalog.get_product(product_id)
  ```

  La alternativa es cambiar `CLAVE_ADMIN` a `clave_admin`.
- **Cómo se aplicó a mano en la copia (diff):** Se utilizo el comando correspondiente para la copia.
- **Resultado de `pytest` después de aplicar la alternativa:** pytest dio 10 passed.
- **Resultado de la demostración después de aplicar la alternativa:** Ruff pasó de N806 a All checks passed!.
- **¿Sigue haciendo lo que debe?** Si.
- **Conclusión: 3 líneas escritas por mí**

Ruff pasó de N806 a All checks passed!, pytest dio 10 passed y main.py corrió con el total $461.70 MXN. El literal "1234" sigue en el código.
  
  
  

- **Capturas:**
  - [Copia: defecto y análisis](capturas/04-copia-defecto-analisis-vercel.png)
  - [Copia: alternativa recomendada](capturas/05-copia-alternativa-recomendada-vercel.png)

## A14.1 — Aplicación de la alternativa y re-prueba

La copia del Sprint 9 con el defecto sembrado no se conservó. Se reconstruyó en `/tmp` a partir del proyecto del repositorio y se volvió a sembrar, solo en la copia, la línea registrada en A11.5: `CLAVE_ADMIN = "1234"` como primera línea del cuerpo de `Cart.add_product()`, en `carrito.py:31`.

- **Antes de sembrar:** `python -m pytest -q` — 10 passed.
- **Con el defecto:** `python -m pytest -q` — 10 passed. Ruff 0.15.1 marcó N806 en `carrito.py:31:9`.
- **Alternativa aplicada a mano con `sed`:** se cambió únicamente el nombre `CLAVE_ADMIN` por `clave_admin`; el literal `"1234"` permaneció en el código:

  ```diff
  -        CLAVE_ADMIN = "1234"
  +        clave_admin = "1234"
  ```

- **Después de aplicar la alternativa:** Ruff 0.15.1 — `All checks passed!`; `python -m pytest -q` — 10 passed in 0.01s.
- **Demostración con `python main.py`:**
  - Pedido P-0001.
  - Subtotal: $403.00.
  - Descuento: $40.30.
  - Envío: $99.00.
  - Total: $461.70 MXN.
  - Existencias de café: 8.
- **Captura:** [Demo y pytest en terminal](capturas/06-copia-demo-y-pytest-terminal.png). Qué muestra: la terminal local con la alternativa aplicada, los resultados de Ruff y pytest y la demostración; captura sin editar.

## A14.2 — Conclusión de tres líneas

Ruff pasó de N806 a All checks passed!, pytest dio 10 passed y main.py corrió con el total $461.70 MXN. Aclara también que el literal "1234" sigue en el código.


## Qué hice, con mis palabras

Ruff pasó de N806 a All checks passed!, pytest dio 10 passed y main.py corrió con el total $461.70 MXN. Aclara también que el literal "1234" sigue en el código.