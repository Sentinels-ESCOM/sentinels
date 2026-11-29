# SP10-A11 · Tres proyectos de prueba listos para el 1 y 2 de diciembre

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `docs/insumos/sprint-10/pruebas/gonzalez` · **Padre:** `567f08c` (develop, 27-nov)
- **Proyectos:** Biblioteca (nivel A, Luis Fernando), Cafetería (nivel C, Diego) y Veterinaria (nivel D, Hannia), los
  tres del Sprint 9 (`docs/insumos/sprint-09/proyectos/`).

| Sub | Estado | Evidencia |
|---|---|---|
| A11.1 | Hecha: los tres corren desde cero con su README, demostración sin error y pytest en verde (28-nov, 18:12 a 18:16) | Sección 1 |
| A11.2 | Hecha: los tres zips en `proyectos-demo/`, sin `ESPERADO.md`, `PRUEBA.md` ni capturas | Sección 2 |
| A11.3 | Hecha: las tres pruebas de los tres proyectos repetidas el 28-nov (18:20 a 18:44) y comparadas con el Sprint 9 | Sección 3 |

## 1. Cada uno corrido desde cero con su README (A11.1)

Cada proyecto se descargó limpio desde `develop` (`git archive`, sin `__pycache__` ni archivos de otra computadora) a
una carpeta nueva, y se corrió solo con los comandos de su `README.md`. Computadora de Diego (Windows 11), Python 3.11.0,
pytest 9.2.0. En los tres sale 1 aviso (`PytestRemovedIn10Warning`) que viene del complemento `anyio` instalado en esta computadora, no del proyecto.

| Proyecto | Comandos del README | Demostración | pytest | Captura |
|---|---|---|---|---|
| Biblioteca | `python demo.py` · `python -m pytest -q` | Sin error: los 5 pasos (préstamo, libro de consulta rechazado, devolución tardía con multa de 45 pesos, rechazo por multa y préstamo después de pagar) | **20 passed** | ![biblioteca](capturas-gonzalez/a11-biblioteca.png) |
| Cafetería | `python demo.py` · `python -m pytest -q` | Sin error: los 4 casos, con los mismos totales que en el Sprint 9 (122.55, 177.55 y 123.20) y los 4 rechazos | **13 passed** | ![cafeteria](capturas-gonzalez/a11-cafeteria.png) |
| Veterinaria | `python main.py` · `python -m pytest -v` | Sin error: termina con «DEMOSTRACIÓN FINALIZADA CORRECTAMENTE» (mascotas, citas, vacunas, recordatorios y vacunas vencidas) | **10 passed** | ![veterinaria](capturas-gonzalez/a11-veterinaria.png) |

## 2. Empacados para intercambiarse (A11.2)

En `proyectos-demo/`, uno por proyecto. Cada zip trae el código, las pruebas, `README.md` (cómo correrlo) y
`DOCUMENTACION.md` (la documentación que se le pega a Sentinels como contexto). **No** trae `ESPERADO.md`, `PRUEBA.md`,
capturas ni la carpeta `Evidencias/` de Veterinaria, para que el otro equipo no vea de antemano lo que se espera que
Sentinels encuentre. Las rutas dentro del zip usan `/`, así que se abren igual en Windows, macOS y Linux.

| Zip | Contenido |
|---|---|
| [Biblioteca.zip](proyectos-demo/Biblioteca.zip) | `biblioteca/` (4 archivos), `tests/` (3), `demo.py`, `README.md`, `DOCUMENTACION.md` |
| [Cafeteria.zip](proyectos-demo/Cafeteria.zip) | `cafeteria/` (6 archivos), `tests/` (2), `demo.py`, `README.md`, `DOCUMENTACION.md` |
| [Veterinaria.zip](proyectos-demo/Veterinaria.zip) | `citas.py`, `mascotas.py`, `recordatorios.py`, `vacunas.py`, `main.py`, `test_veterinaria.py`, `README.md`, `DOCUMENTACION.md` |

No se cambió el código de ningún proyecto.

## 3. Las tres pruebas otra vez, en la versión candidata (A11.3)

En `https://sentinels-web-phi.vercel.app` (versión candidata del 26-nov). Para la prueba del defecto se usó una copia
de cada proyecto con el mismo defecto del Sprint 9, fuera del repositorio: Biblioteca con la concatenación en un bucle
en `resumen_socio` (`biblioteca/prestamos.py`), Cafetería con `import os` sin usar en `cafeteria/pedidos.py:2` y
Veterinaria con `if vigencia_dias < 0` en lugar de `<= 0` (`vacunas.py:33`).

| Proyecto | Prueba | Sprint 9 | Versión candidata (28-nov) | ¿Cambió? |
|---|---|---|---|---|
| Biblioteca | Clasificación | 17 elementos, los 17 bien | 18 elementos. En la captura se ven E1 a E4, las cuatro como regla de negocio (bien) y con su frase de origen tal cual. [captura](capturas-gonzalez/a11-biblioteca-clasificacion.webp) | Uno más (18 contra 17); los que se ven, igual de bien |
| Biblioteca | Regla que no se cumple («Ningún socio puede tener más de 2 libros prestados a la vez.») | Sí: `prestamos.py:9`, `:66` y `tests/test_prestamos.py:33` | Sí, «2 lugares», [IA] sin validar, 8 archivos revisados: `biblioteca/prestamos.py:9` (la constante en 3) y `tests/test_prestamos.py:33`. [captura](capturas-gonzalez/a11-biblioteca-regla.webp) | Encuentra la regla, pero esta vez no señaló la comparación de `prestamos.py:66` |
| Biblioteca | Defecto y alternativa | Sí: `concatenacion-en-bucle` en `prestamos.py:101` y `:102`; 1 alternativa, aplicada: 20 passed y demo igual | Sí: `concatenacion-en-bucle` («`detalle` crece con += dentro de un bucle»), 2 antes. 1 alternativa (lista y `", ".join`): pasa sintaxis y `regla_resuelta` (2 antes, 0 después), pero **falla `sin_hallazgos_nuevos`** porque agrega un `ruff E501` (línea larga), y el entorno aislado está apagado; Sentinels no la recomienda. [captura](capturas-gonzalez/a11-biblioteca-defecto.webp) | Igual que en el Sprint 9 (también salió el E501) |
| Cafetería | Clasificación | 7 elementos, 5 con el tipo correcto (E2 «quitar un producto» salió como caso de uso) | 7 elementos. En la captura se ven E1 a E3, los tres como requerimiento y con su frase de origen tal cual; **E2 «quitar un producto del pedido» ahora sale bien, como requerimiento**. [captura](capturas-gonzalez/a11-cafeteria-clasificacion.webp) | Mejoró en E2 |
| Cafetería | Regla que no se cumple («Un pedido no puede llevar más de 10 artículos.») | Sí: `reglas.py:7` | Sí, «3 lugares», [IA] sin validar, gemini-3.5-flash-lite, 9 archivos revisados: `cafeteria/reglas.py:7` (configurado en 15), `demo.py:57` y `tests/test_pedidos.py:15`. [captura](capturas-gonzalez/a11-cafeteria-regla.webp) | Igual; además señala la demostración y la prueba |
| Cafetería | Defecto y alternativa | Sí: `ruff F401` en `pedidos.py:2`; alternativa aplicada: 13 passed y demo igual | Sí: `ruff F401` «`os` imported but unused». 1 alternativa (borrar `import os`); pasa las tres revisiones sin ejecutar (sintaxis, `regla_resuelta` 1 antes y 0 después, sin hallazgos nuevos), pero las pruebas en el entorno aislado «No se pudo validar» porque está apagado, así que Sentinels no la recomienda. [captura](capturas-gonzalez/a11-cafeteria-defecto.webp) | Igual que en el Sprint 9 |
| Veterinaria | Clasificación | 12 elementos, los 12 bien (12 de 29 esperados) | 13 elementos. En la captura se ven E1 a E4, las cuatro como regla de negocio (bien) y con su frase de origen tal cual. [captura](capturas-gonzalez/a11-veterinaria-clasificacion.webp) | Uno más (13 contra 12); los que se ven, igual de bien |
| Veterinaria | Regla que no se cumple («El sistema debe enviar automáticamente un recordatorio por SMS…») | Sin coincidencias | «Sin coincidencias», [IA] sin validar: «La IA no encontró lugares donde la regla deje de cumplirse…». [captura](capturas-gonzalez/a11-veterinaria-regla.webp) | Igual: no señala que falta el envío por SMS |
| Veterinaria | Defecto y alternativa | No detectó el defecto de `vacunas.py` | **No detectó el defecto** (`< 0` en lugar de `<= 0`). El único hallazgo que se abrió en `vacunas.py` es otro: `complejidad-ciclomatica` («La función `__init__` tiene complejidad 12, umbral 10»). Su alternativa pasa sintaxis y `regla_resuelta`, pero agrega un `ruff E501` y el entorno aislado está apagado; Sentinels no la recomienda. [captura](capturas-gonzalez/a11-veterinaria-defecto.webp) | Igual: el defecto de la regla de vigencia sigue sin detectarse |

### Resumen de la comparación

- **Clasificación:** los tres proyectos sacan un elemento más o igual que en el Sprint 9 y los que se ven están bien clasificados. En Cafetería mejoró E2, que en el Sprint 9 salió como caso de uso.
- **Regla que no se cumple:** igual en los tres. Biblioteca y Cafetería la encuentran (Biblioteca esta vez no señaló `prestamos.py:66`); Veterinaria sigue en «Sin coincidencias» aunque el sistema no envía SMS.
- **Defecto:** Biblioteca y Cafetería lo encuentran igual que en el Sprint 9; Veterinaria sigue sin detectarlo. Ninguna alternativa se recomienda porque el entorno aislado está apagado en el servidor, y en Biblioteca y Veterinaria la alternativa agrega una línea larga (`E501`).
- **Lo que esta vez no se hizo:** aplicar la alternativa a mano en la copia y volver a correr `pytest`, como en el Sprint 9; se compararon el hallazgo y la alternativa propuesta.

## Qué hice, con mis palabras

Corrí Biblioteca, Cafetería y Veterinaria desde cero con su README y los tres pasan sus pruebas. Armé un zip de cada uno sin las respuestas esperadas para intercambiarlos con otro equipo. Repetí las tres pruebas del Sprint 9 en la versión candidata y salieron casi igual: encuentra las reglas y los defectos de Biblioteca y Cafetería, pero en Veterinaria sigue sin detectar el defecto.
