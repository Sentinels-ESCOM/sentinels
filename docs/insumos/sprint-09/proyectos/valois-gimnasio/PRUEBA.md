# Prueba manual · Gimnasio: membresías, accesos y congelamientos · Juan José Valois Domínguez

Web: `https://sentinels-web-phi.vercel.app` · Fecha y hora: 21-nov-2026. La aceptación para usar
IA se otorgó a las 19:28:04 y el contexto se procesó entre las 19:28 y las 19:33 · Computadora:
laptop de Juan José (Windows 11) · Modelo: Proveedor: **gemini** (Google Gemini, capa gratuita)
(captura: `capturas/1-proveedor.png`)

Nivel de documentación: **D** (sin documento; el contexto es el texto de `ESPERADO.md`).

## 0. El proyecto corre

Comando: `python demo.py` · `python -m pytest -q` → **21 passed** in 0.17s, con el `.venv` del repo en la
laptop de Juan José (captura: `capturas/0-corre.jpg`)

## 1. Clasificación del contexto

Sentinels mostró **10 elementos**, todos como «Regla de negocio» («0 de 10 aceptados»). La lista
no se corrigió antes de contar.

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien? |
|---|---|---|---|---|---|
| E1 | No se puede inscribir a ninguna persona menor de 15 años. | Regla de negocio | Regla de negocio (esperado 1) | Sí, completa | Bien |
| E2 | Si la membresía ya venció, el socio no puede entrar al gimnasio. | Regla de negocio | Regla de negocio (esperado 2) | Sí, completa | Bien |
| E3 | Mientras la membresía está congelada, el socio no puede entrar al gimnasio. | Regla de negocio | Regla de negocio (esperado 3) | Sí, completa | Bien |
| E4 | El plan Básico solo da acceso de 6:00 a 16:00. | Regla de negocio | Regla de negocio (esperado 4, primera mitad) | Sí, un fragmento («El plan Básico solo da acceso de 6:00 a 16:00;») | Bien |
| E5 | El plan Total da acceso de 5:00 a 23:00. | Regla de negocio | Regla de negocio (esperado 4, segunda mitad) | Sí, un fragmento («el plan Total, de 5:00 a 23:00.») | Bien |
| E6 | Cada congelamiento dura como mínimo 7 días. | Regla de negocio | Regla de negocio (esperado 5, primera mitad) | Sí, un fragmento («Cada congelamiento dura como mínimo 7 días») | Bien |
| E7 | Cada congelamiento dura como máximo 30 días. | Regla de negocio | Regla de negocio (esperado 5, segunda mitad) | Sí, un fragmento («y como máximo 30.») | Bien |
| E8 | Solo se permiten 2 congelamientos por año de membresía. | Regla de negocio | Regla de negocio (esperado 6) | Sí, completa | Bien |
| E9 | Los días que la membresía estuvo congelada se suman a su fecha de vencimiento. | Regla de negocio | Regla de negocio (esperado 7) | Sí, completa | Bien |
| E10 | Si alguien renueva más de 30 días después de que se le venció la membresía, se le vuelve a cobrar la inscripción de $300. | Regla de negocio | Regla de negocio (esperado 8) | Sí, completa | Bien |

Bien ÷ mostrados = 10 ÷ 10 = **100 %** · Esperados encontrados ÷ esperados = 8 ÷ 8 = **100 %**

- La frase de relleno («Gracias por entrenar con nosotros.») **no salió**: bien.
- **Sentinels partió en dos** las reglas 4 (horario por plan) y 5 (mínimo y máximo del
  congelamiento). Por eso mostró 10 elementos y no 8. Cada mitad es una regla correcta con su frase
  de origen, así que cuentan como bien. Las 8 esperadas quedan cubiertas.
- No marcó nada como «Requerimiento» ni como «Caso de uso».

(capturas: `capturas/1-contexto-a.png` con E1 a E4, `capturas/1-contexto-b.png` con E4 a E7 y
`capturas/1-contexto-c.png` con E7 a E10)

## 2. Regla sembrada

Regla: «Un congelamiento no puede durar más de 21 días.» · Lo que la viola:
`gimnasio/congelamientos.py`, línea 8 (`DIAS_MAXIMOS = 30`) y línea 31 · Lo que espero que señale:
la línea 8 o la 31 · **¿La señaló? Sí**: su primer lugar es `gimnasio\congelamientos.py:8`.
Vercel, 21-nov-2026, 19:38, `gemini-3.5-flash-lite` (20,868 tokens, 8 archivos revisados)
(captura: `capturas/2-regla.png`)

Sentinels mostró «4 lugares donde la regla podría no cumplirse» [IA] sin validar:

| Lugar | Lo que dijo | ¿Es cierto? |
|---|---|---|
| `gimnasio\congelamientos.py:8` | `DIAS_MAXIMOS` está en 30, lo cual contradice la regla | **Sí**, es lo que esperaba |
| `demo.py:61` | La demostración intenta un congelamiento de 45 días, superando el límite de 21 | **A medias**: la demostración pide 45 días, pero el código lo **rechaza**, así que esa línea no viola la regla |
| `tests\test_congelamientos.py:29` | La prueba verifica que se rechace uno de 31 días, pero la regla pone el máximo en 21 | Relacionado: la prueba usa el límite de 30, no el de 21 |
| `tests\test_congelamientos.py:35` | La prueba usa un congelamiento de 30 días, que infringe la regla | **Sí**: esa prueba acepta 30 días |

No señaló la línea 31 (la comparación `dias > DIAS_MAXIMOS`), pero sí la constante de la línea 8,
que es de donde sale el 30.

## 3. Defecto sembrado

Defecto: contraseña escrita en el código (`contrasena_recepcion = "gym1234"`) en
`gimnasio/accesos.py`, línea 47 de la copia · **¿Lo encontró? Sí** · Alternativa aplicada:
**ninguna, porque el modelo no respondió**

- **Hallazgo** (proyecto `Gimnasio copia`, análisis del 21-nov-2026 a las 19:39, 8 archivos):
  `gimnasio\accesos.py:47`, severidad **Alta**, tipo **Seguridad**, regla `regla propia
  password-literal`, RF-15, instrumento «regla propia 0.1.0», mensaje «contraseña escrita en el
  código: \*\*\*\*». El valor sale oculto. Es el único hallazgo de Seguridad del tablero (45 en
  total: 1 Alta, 22 Media y 22 Baja; 44 Buenas prácticas, 1 Seguridad y 0 Optimización).
  Coincide con el esperado (captura: `capturas/3-hallazgo.png`).
- **`ruff F841`** (la variable que nunca se usa, misma línea): la captura no llega hasta ese
  renglón, así que no se puede confirmar si salió.
- **Alternativas:** en ese hallazgo, «Proponer alternativas» respondió «El proveedor del modelo no
  contestó. Inténtalo de nuevo en unos minutos; lo que detectó el motor sigue disponible.» con
  «Reintentar». Se intentó **3 veces** entre las 19:40 y las 19:41, con la misma respuesta. El
  contador quedó en 17 de 20 (captura: `capturas/3-alternativa.png`).
- **Después de aplicarla:** no hubo alternativa que aplicar, así que no se corrieron `demo.py` ni
  `pytest` sobre una corrección de Sentinels. Sin la línea sembrada, la copia es igual al original,
  que da 21 passed (sección 0).


## 3. Defecto sembrado: repetida en el Sprint 10 (SP10-A18.3)

En el Sprint 9 el proveedor de IA no respondió y no hubo alternativa que aplicar. Aquí se repite
igual: misma copia, mismo defecto.

Copia: `docs/insumos/sprint-10/pruebas/datos-valois/gimnasio-copia.zip` (la arma
`herramientas/sp10/datos_valois.py`): `contrasena_recepcion = "gym1234"` en `gimnasio/accesos.py`,
línea 47.

Web: `https://sentinels-web-phi.vercel.app` · Fecha y hora: 28-nov-2026, entre las 19:20 y las
19:45 · Computadora: laptop de Juan José (Windows 11) · Proveedor y modelo: Claude,
`claude-haiku-5-5` (lo dice la ventana de «Correcciones propuestas»)

Antes de esta corrida, la cuota global de IA estaba en 0 (ver `valois-admin-s10.md`). Con la cuota
en 20 el modelo sí respondió.

- **Hallazgo:** el proyecto **Demo Gimnasio copia** quedó analizado con «0 crít. · 1 alta» (captura
  `docs/insumos/sprint-10/capturas-demo/a05-2-cuenta-lista.jpg`). El único Alta del Sprint 9 era la
  contraseña sembrada; esta corrida no tiene captura del hallazgo abierto.
- **Alternativas:** «Proponer alternativas» se pidió sobre el hallazgo `regla propia codigo-muerto`
  («La funcion 'test_r2_membresia_vencida_no_entra' no se llama en ningun lugar del proyecto»), no
  sobre la contraseña. La IA propuso **1** alternativa para `tests/test_accesos.py`:
  - **Revisión sin ejecutar:** sintaxis bien y sin hallazgos nuevos, pero **regla resuelta: no**
    («codigo-muerto sigue en tests\test_accesos.py: 6 antes, 6 después»).
  - **Pruebas en el entorno aislado:** «No se pudo validar» (no hay entorno aislado en el servidor).
  - **Resultado:** «Ninguna alternativa se puede recomendar».
  - Captura: [`a18-alternativa-gim.jpg`](../../../sprint-10/capturas-valois-a18/a18-alternativa-gim.jpg).
- **Aplicada a mano** en una carpeta aparte (descomprimir `gimnasio-copia.zip` fuera del
  repositorio y cambiar solo lo que dice la alternativa recomendada):
  - La copia se abrió en `Downloads\gimnasio-copia` (fuera del repositorio), con la función
    `test_r2_membresia_vencida_no_entra` (líneas 20 a 25) de `tests/test_accesos.py`.
  - `python demo.py`: la captura muestra la sección «4. Vencimiento y renovación», igual que el
    original (S001 no entra con la membresía vencida y renueva con cobro de $450 y de $750).
  - `python -m pytest -q`: **no aparece en la captura**.
  - Captura: [`a18-alternativa-codigo.jpg`](../../../sprint-10/capturas-valois-a18/a18-alternativa-codigo.jpg).

**Conclusión (tres líneas):**

1. El defecto que el motor debe detectar con regla es la contraseña sembrada, pero la alternativa se pidió sobre otro hallazgo: código muerto en una función de prueba, que es el falso positivo conocido del motor (PA-036.5, SP10-A01.1).
2. La IA no inventó un cambio: dijo que no había una corrección clara y la revisión de Sentinels lo confirmó (6 antes, 6 después). Por eso no se recomendó.
3. La demostración sigue igual en la sección capturada; la corrida de `pytest` no quedó en la captura.


## Qué hice, con mis palabras

El proyecto gimnasio se realizó con el rpopósito de encontrar hallazgos de todo tipo, como se seguridad dejando contraseñas al descubierto, asi se puede probar de manera local y posteriormente pasarlo por el analizador de codigo.
