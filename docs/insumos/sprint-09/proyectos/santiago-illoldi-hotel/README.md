# Hotel: reservaciones, cancelaciones y temporadas

Proyecto de prueba de Sentinels (SP9-A16, Francisco Javier Santiago Illoldi). Programa de terminal en Python que gestiona las reservaciones de un hotel pequeño: reservar, cancelar y calcular el precio según la temporada. Todo vive en memoria; no usa red, base de datos ni interfaz web.

Origen: escrito para esta actividad, sin copiar de ningún repositorio. Los nombres de huéspedes son inventados.

## Cómo se corre

Requiere Python 3.12 (también corre en versiones posteriores), solo biblioteca estándar. Para las pruebas se necesita pytest.

```bash

Primero (en caso de que no tengas instalado pytest, en tu terminal ejecuta) python -m pip install pytest 

python demo.py          # recorrido con reservaciones aceptadas y rechazadas
python -m pytest -q     # 21 pruebas
```

## Estructura

| Archivo | Qué contiene |
|---|---|
| `hotel/modelos.py` | Habitación, reservación, capacidades, tarifas base y el error de rechazo |
| `hotel/tarifas.py` | Temporada alta, recargo, descuento por estancia larga y total de la estancia |
| `hotel/cancelaciones.py` | Cargo por cancelar según las horas que faltan para llegar |
| `hotel/reservas.py` | Clase `Hotel` con `reservar` y `cancelar` (aquí se validan casi todas las reglas) |
| `demo.py` | Recorrido con fechas fijas |
| `tests/` | Pruebas con pytest |

Las reglas de negocio están en `DOCUMENTACION.md` (nivel B: solo reglas). `ESPERADO.md`, `PRUEBA.md` y `capturas/` son del seguimiento de la prueba y no van en el zip que se sube a Sentinels.
