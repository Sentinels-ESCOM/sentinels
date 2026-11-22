# Prueba manual · Gimnasio: membresías, accesos y congelamientos · Juan José Valois Domínguez

Web: `https://sentinels-web-phi.vercel.app` · Fecha y hora: 21-nov-2026. La aceptación para usar
IA se otorgó a las 19:28:04 y el contexto se procesó entre las 19:28 y las 19:33 · Computadora:
laptop de Juan José (Windows 11) · Modelo: Proveedor: **gemini** (Google Gemini, capa gratuita)
(captura: `capturas/1-proveedor.png`)

Nivel de documentación: **D** (sin documento; el contexto es el texto de `ESPERADO.md`).

## 0. El proyecto corre

Comando: `python demo.py` · `python -m pytest -q` → <N> passed (captura: `capturas/0-corre.png`)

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
la línea 8 o la 31 · ¿La señaló? sí / no / a medias (captura: `capturas/2-regla.png`)

Lo que dijo además Sentinels: …

## 3. Defecto sembrado

Defecto: contraseña escrita en el código (`contrasena_recepcion = "gym1234"`) en
`gimnasio/accesos.py`, línea 47 de la copia · ¿Lo encontró? sí / no · Alternativa aplicada: …

Después de aplicarla: pytest <N> passed / <M> failed · demo igual: sí / no
(capturas: `capturas/3-hallazgo.png`, `capturas/3-alternativa.png`, `capturas/3-despues.png`)

Conclusión (3 líneas):

<!-- escritas por Juan José -->

## Qué hice, con mis palabras

<!-- 3 a 5 líneas escritas por Juan José, sin IA -->
