# Datos de prueba de Juan José (SP10-A31 · CU-06 y SP10-A18.3)

El plan SP9-A32 nombra HOTEL, HOTEL-COPIA, PELIGROS y LIMPIO sin dejarlos armados. Aquí están,
construidos a partir de lo que el plan espera de cada uno. Los arma
`python herramientas/sp10/datos_valois.py`, que solo copia texto y escribe zips: no ejecuta nada.
Los zips son planos (sin carpeta raíz), así que las rutas salen igual que en el plan
(`hotel/cancelaciones.py`). Ninguno lleva `ESPERADO.md`, `PRUEBA.md` ni capturas.

| Zip | Para | Qué tiene |
|---|---|---|
| `hotel-copia.zip` | T06.1, T06.2, T06.6 | HOTEL de SP9-A16 (Francisco) con su defecto sembrado: `import os` sin uso en `hotel/cancelaciones.py`, línea 3 |
| `hotel.zip` | T06.11 | HOTEL original, sin el defecto |
| `peligros.zip` | T06.7, T06.8, T06.9 | `consola.py`: `leer()` con `eval(input(...))`, `fijo()` con `eval("2 + 3")` y `CLAVE_ADMIN` con un valor **inventado** (no es una llave real) |
| `dependencia.zip` | T06.10 | `requirements.txt` con `PyYAML==5.3` y un módulo mínimo sin defectos |
| `limpio.zip` | T06.3 | `propinas.py`, sin defectos: el motor local le da **0 hallazgos** (comprobado el 28-nov-2026 con `app.motor.analizar` sobre `206c98c`) |
| `biblioteca.zip` | SP10-A05.2 | La Biblioteca de SP9 (Luis Fernando, nivel A) para la cuenta de demostración |
| `gimnasio-copia.zip` | SP10-A18.3 y A05.2 | El «Gimnasio» de SP9-A13 con el defecto de su prueba 3: `contrasena_recepcion = "gym1234"` en `gimnasio/accesos.py`, línea 47 |

Un proyecto en la web por zip, con el nombre en mayúsculas del plan: `HOTEL-COPIA`, `HOTEL`,
`PELIGROS`, `DEPENDENCIA`, `LIMPIO` y `Gimnasio copia`.
