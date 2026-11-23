# Gimnasio: membresías, accesos y congelamientos

Proyecto de prueba pequeño, escrito para el proyecto Sentinels (SP9-A13). Sirve para comprobar qué
tan bien Sentinels lee el código de un sistema con reglas de negocio cuando **no hay documentación**
(nivel D): las reglas se escriben a mano en el contexto en el momento de la prueba. No es un sistema
real.

## Qué es

Un programa de Python que lleva la recepción de un gimnasio: inscribe socios con un plan (mensual,
trimestral o anual) y un tipo de acceso (Básico o Total), deja pasar o rechaza a cada socio en el
torniquete según su membresía y su horario, congela membresías unos días sin que el socio pierda esos
días y renueva membresías cobrando lo que corresponde. Los datos viven en memoria; no usa red, base
de datos ni interfaz web.

## Cómo correrlo

Requiere Python 3.12 y `pytest` (`py -3.12 -m pip install pytest`). Desde esta carpeta:

```
python demo.py
python -m pytest -q
```

En Windows, si `python` no es la 3.12, usa `py -3.12 demo.py` y `py -3.12 -m pytest -q`.

`demo.py` imprime un recorrido con fechas fijas (siempre sale igual): tres inscripciones (una
rechazada por edad), entradas dentro y fuera de horario, congelamientos aceptados y rechazados, una
entrada rechazada por membresía congelada, otra por membresía vencida y dos renovaciones (una sin
recargo y otra que vuelve a cobrar la inscripción).

## Qué contiene

- `gimnasio/membresias.py`: socios, planes, precios, inscripción, vencimiento y renovación.
- `gimnasio/accesos.py`: el torniquete; decide si un socio entra y guarda la bitácora.
- `gimnasio/congelamientos.py`: congelar una membresía y recorrer su vencimiento.
- `demo.py`: el recorrido de demostración.
- `tests/`: pruebas de `pytest` (al menos una por regla de negocio).
- `ESPERADO.md`: lo que se espera que Sentinels encuentre. Se escribió antes de subir el proyecto.
- `PRUEBA.md`: las tres pruebas en la web desplegada y sus resultados.

Para subirlo a Sentinels, el zip lleva solo `gimnasio/`, `tests/`, `demo.py` y este `README.md`
(nunca `ESPERADO.md`, `PRUEBA.md` ni `capturas/`).

## De dónde salió

Escrito para el proyecto Sentinels (ESCOM-IPN, 6BM2), sprint 9, con ayuda de un asistente de IA. No
sale de ningún repositorio público. Todos los nombres de personas son inventados.

## Qué hice, con mis palabras

<!-- 3 a 5 líneas escritas por Juan José, sin IA -->
