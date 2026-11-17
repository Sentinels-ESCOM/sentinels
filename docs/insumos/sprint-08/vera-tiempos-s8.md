# SP8-A07 · Tiempos antes y después (RF-20)

**Autor:** Sergio Alejandro Vera Martínez · **Rama:** `feat/nucleo/tiempos` (15-nov 20:54, después del corte del sábado 20:00).
**Completado por el coordinador (16-nov, S034):** A07.3 y A07.4 dependían de A13 (contrato v0.8) y de A22 (corpus de
Mariana), que estaban en ramas pero entraron a `develop` hasta el lunes 16-nov 14:53. Por decisión de Luis, lo que no
se pudo hacer por esa espera lo terminó el coordinador y **no cuenta en contra de Sergio**.

## Estado

- **A07.1 ✓** `api/app/tiempos.py` (`medir_tiempos`): corre la original y la optimizada dentro del entorno aislado
  (Docker sin red, 0.5 CPU, 256 MB, solo lectura) con la misma entrada, 5 corridas, mediana de cada una, mejora en % y
  número de corridas (commit `94f45cc`).
- **A07.2 ✓** Sin entorno aislado, sin entrada fija o con el tiempo agotado devuelve «no medido» con su razón, nunca un
  número; una prueba por caso (commit `39a8e40`).
  *Arreglo del coordinador:* en Linux la carpeta temporal nacía con permiso 0700 y el usuario sin privilegios del
  contenedor no la podía leer: toda medición salía «el contenedor no pudo medir». Se abrió a 0755/0644 como ya hacía
  `aislado.py`; con Docker encendido las 4 pruebas de `test_tiempos.py` pasan (antes 2 fallaban). Las dos que
  necesitan Docker se saltan, con su razón, si Docker no responde (como `test_aislado.py`), para que la CI no se ponga roja.
- **A07.3 ✓ (coordinador)** Las alternativas de los hallazgos de optimización (RF-18) traen `tiempos` en el formato del
  contrato v0.8 (`tiempos_contrato`, `tiempos_de_alternativa`). El código del usuario no trae una entrada fija, así que
  hoy la respuesta honesta es `{"estado": "no medido", "motivo": "sin entrada fija"}` (o «entorno aislado apagado»);
  nunca un número inventado. Pruebas: `test_tiempos.py` (4 nuevas) y `test_alternativas_servicio.py` (2 nuevas; se
  ponen rojas si se quita la línea que agrega los tiempos).
- **A07.4 ✓ (coordinador)** Tabla del corpus de tiempos de Mariana (SP8-A22), medida con `medir_tiempos`:

## A07.4 · Corpus de tiempos de Mariana

Comando: `SANDBOX_ENABLED=true python herramientas/sp08/medir_tiempos_corpus.py` (construye la entrada fija dentro del
contenedor con la función `entrada()` de cada archivo; no viaja por la línea de comandos).

**Dónde se midió:** contenedor Linux del coordinador (Linux 6.18 x86_64), Docker con imagen `python:3.12-slim`
(Python 3.12.3), `--network none --cpus 0.5 --memory 256m --read-only`, 16-nov 20:14. No es la computadora de Sergio
ni un servidor del equipo.

| Función | Original (ms) | Optimizada (ms) | Mejora | Corridas | Lo que esperaba Mariana (LEEME, escrito antes) |
|---|---|---|---|---|---|
| `f01_concatenacion_bucle` | 23.508 | 6.316 | 73.1 % (×3.7) | 5 | ×10 – ×100 |
| `f02_range_len` | 173.865 | 124.797 | 28.2 % (×1.4) | 5 | ×1.1 – ×2 |
| `f03_in_lista_bucle` | 320.729 | 1.164 | 99.6 % (×275.6) | 5 | ×10 – ×50 |
| `f04_append_bucle` | 172.552 | 117.388 | 32.0 % (×1.5) | 5 | ×1.5 – ×3 |
| `f05_bucles_anidados` | 114.060 | 0.452 | 99.6 % (×252.3) | 5 | ×20 – ×100 |

Lectura: las cinco optimizadas son más rápidas. `f02` y `f04` caen dentro de lo esperado; `f03` y `f05` mejoran más de
lo esperado (el cambio de lista a conjunto domina); `f01` mejora menos de lo esperado porque CPython optimiza el `+=`
sobre una cadena que solo tiene una referencia, así que el original no es tan cuadrático como en teoría.
La mediana es por llamada (cada corrida repite la función hasta durar al menos 1 ms).

## Lo que no se hizo

- Medir tiempos de una alternativa propuesta por la IA sobre código del usuario: falta una entrada fija (el usuario no
  la da); queda «no medido» con su razón. Posible en el Sprint 9 con entradas generadas.
- Bucles anidados como regla del motor (fuera del sprint).
