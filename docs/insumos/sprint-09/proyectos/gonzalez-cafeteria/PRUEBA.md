# Prueba manual · Cafetería · Diego González Hernández

Web: https://sentinels-web-phi.vercel.app · Fecha y hora: (pendiente) · Computadora: laptop de Diego
(Windows 11) · Modelo: (lo que dice «Proveedor:» en la aceptación de IA)

## 0. El proyecto corre

Comando: `python demo.py` · `python -m pytest -q` → (pendiente) passed (captura: `capturas/0-corre.png`)

## 1. Clasificación del contexto

Contexto pegado: todo `DOCUMENTACION.md` (nivel C).

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien? |
|---|---|---|---|---|---|
| | | | | | |

Bien ÷ mostrados = … · Esperados encontrados ÷ esperados = … ÷ 7 (captura: `capturas/1-contexto.png`)

## 2. Regla sembrada

Regla: «Un pedido no puede llevar más de 10 artículos.» · Lo que la viola: `cafeteria/reglas.py`, línea 7
(y su uso en `cafeteria/pedidos.py`, línea 32) · ¿La señaló? sí / no / a medias (captura:
`capturas/2-regla.png`)

## 3. Defecto sembrado

Defecto: `import os` sin usar en `cafeteria/pedidos.py`, línea 3 (en la copia) · ¿Lo encontró? sí / no ·
Alternativa aplicada: …

Después de aplicarla: pytest … passed / … failed · demo igual: sí / no (capturas: `capturas/3-hallazgo.png`,
`capturas/3-despues.png`)

Conclusión (3 líneas): …

## Qué hice, con mis palabras

(Pendiente: 3 a 5 líneas escritas por Diego.)
