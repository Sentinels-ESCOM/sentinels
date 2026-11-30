# Prueba manual · Hotel: reservaciones, cancelaciones y temporadas · Francisco Javier Santiago Illoldi

Web: Sentinels · Fecha y hora: 21/11/2026 a las 01:09 · Computadora: Francisco · Modelo: HP Victus Gamer («Proveedor:»)

> Plantilla de 8.10. Se llena **después** de ESPERADO.md. Las capturas llevan la barra de direcciones y no se editan. Este archivo no va en el zip.

## 0. El proyecto corre

Comando: `python demo.py` · `python -m pytest -q` → 21 passed [0-corre](capturas/0-corre.jpeg)

## 1. Clasificación del contexto

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien? |
|---|---|---|---|---|---|
| 1 | E1 | Regla de negocio | Regla de negocio | Sí | Sí |
| 2 | E2 | Regla de negocio | Regla de negocio | Sí | Sí |
| 3 | E3 | Regla de negocio | Regla de negocio | Sí | Sí |
| 4 | E4 | Regla de negocio | Regla de negocio | Sí | Sí |
| 5 | E5 | Regla de negocio | Regla de negocio | Sí | Sí |
| 6 | E6 | Regla de negocio | Regla de negocio | Sí | Sí |
| 7 | E7 | Regla de negocio | Regla de negocio | Sí | Sí |
| 8 | E8 | Regla de negocio | Regla de negocio | Sí | Sí |
| 9 | E9 | Regla de negocio | Regla de negocio | Sí | Sí |
| 10 | E10 | Regla de negocio | Regla de negocio | Sí | Sí |
| 11 | E11 | Regla de negocio | Regla de negocio | Sí | Sí |
| 12 | E12 | Regla de negocio | Regla de negocio | Sí | Sí |
| 13 | E13 | Regla de negocio | Regla de negocio | No | Sí |
| 14 | E14 | Regla de negocio | Regla de negocio | No | Sí |
| 15 | E15 | Regla de negocio | Regla de negocio | No | Sí |
| 16 | E16 | Regla de negocio | Regla de negocio | Sí | Sí |
| 17 | E17 | Regla de negocio | Regla de negocio | Sí | Sí |
| 18 | E18 | Regla de negocio | Regla de negocio | Sí | Sí |
| 19 | E19 | Regla de negocio | Regla de negocio | Sí | Sí |

Bien ÷ mostrados = 15 ÷ 19 = 0.789 % · Esperados encontrados ÷ esperados = 10 ÷ 10 = 100 %  [1-contexto](capturas/1-contexto.jpeg) [2-contexto](capturas/2-contexto.jpeg)

## 2. Regla sembrada

Regla: «No se aceptan reservaciones con llegada en una fecha que ya pasó.» · Lo que la viola: `hotel/reservas.py`, `Hotel.reservar`, líneas 41 a 44 · ¿La señaló? No  [2-regla](capturas/2-regla.jpeg)

Lo que dijo Sentinels además: "La IA no encontró lugares donde la regla deje de cumplirse. Eso no prueba que se cumpla en todo el proyecto: revisa los archivos que más importan."

## 3. Defecto sembrado

Defecto: `import os` sin uso en `hotel/cancelaciones.py`, línea 3 · ¿Lo encontró? **No** · Alternativa aplicada: **No se pudo** [1-defecto](capturas/1-defecto.jpeg) [2-defecto](capturas/2-defecto.jpeg) [3-defecto](capturas/2-defecto.jpeg)

Después de aplicarla: pytest ___ passed / ___ failed · demo igual: sí / no  (capturas: Ninguna`)

Conclusión (3 líneas): …

## Qué hice, con mis palabras

Creé un programa en Python que se asemeja a la gestión de un pequeño hotel, en el cual se puede: reservar, cancelar y calcular precios con base en la temporada. Todo este proyecto se divide en 6 archivos:
modelos.py: la habitación, la reservación, las capacidades por tipo, las tarifas base y el error de rechazo.
tarifas.py: decide si una noche es de temporada alta, aplica el recargo del 30 %, el descuento del 10 % desde 7 noches y calcula el total, noche por noche.
cancelaciones.py: calcula el cargo por cancelar según las horas que faltan para las 15:00 del día de llegada.
reservas.py: la clase Hotel, con reservar y cancelar. Aquí se validan casi todas las reglas.
demo.py: un recorrido con fechas fijas que muestra casos aceptados y rechazados.
tests/: 21 pruebas con pytest.
Así mismo preparé 3 diferentes pruebas para verificar el motor de sentinels y asegurar que detecte las trampas planteadas.
