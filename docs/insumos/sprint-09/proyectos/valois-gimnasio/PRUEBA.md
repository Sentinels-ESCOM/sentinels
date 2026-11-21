# Prueba manual · Gimnasio: membresías, accesos y congelamientos · Juan José Valois Domínguez

Web: <dirección de Vercel> · Fecha y hora: <…> · Computadora: <…> · Modelo: <lo que dice «Proveedor:»>

Nivel de documentación: **D** (sin documento; el contexto es el texto de `ESPERADO.md`).

## 0. El proyecto corre

Comando: `python demo.py` · `python -m pytest -q` → <N> passed (captura: `capturas/0-corre.png`)

## 1. Clasificación del contexto

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien? |
|---|---|---|---|---|---|
| 1 | | | | | |

Bien ÷ mostrados = … · Esperados encontrados ÷ esperados = … ÷ 8 = …
(captura: `capturas/1-contexto.png`)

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
