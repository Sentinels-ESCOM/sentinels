## Prueba 1: El contexto (Procesar con IA)

### Tabla de elementos detectados

| Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? (sí/no) | ¿Bien? (sí/no) |
| E1: La capacidad máxima del estacionamiento es de 10 lugares. | Regla de negocio | | sí | si |
| E2: El tiempo libre de cobro es de 15 minutos. | Regla de negocio | | sí | si |
| E3: La tarifa es de $20 por hora, cobrando por hora iniciada con redondeo hacia arriba. | Regla de negocio | | sí | si |
| E4: El tope máximo de cobro diario es de $200. | Regla de negocio | | sí | si |
| E5: El sistema normaliza las placas antes de registrar la entrada. | Requerimiento | | sí | si |

### Totales

* **Precisión de clasificación (`bien ÷ mostrados`):** `5 /5 =100%`
* **Cobertura de reglas (`esperados encontrados ÷ esperados`):** `4 / 6 = 67%`

*(Adjuntar captura de pantalla con la barra de direcciones visible)*

---

## Prueba 2: La regla que el código no cumple

* **Regla elegida para probar:**
  > **Regla de descuento nocturno:** Todo vehículo que ingrese o permanezca en el estacionamiento en horario nocturno (entre las **22:00** y las **06:00 horas**) recibe un descuento del **50%** sobre la tarifa por hora o fracción calculada antes de aplicar el tope diario.

* **¿Por qué el código no la cumple?**
  En `parking.py`, el método `_calculate_raw_fee` únicamente calcula la diferencia total en minutos (`elapsed_minutes`) para aplicar los 15 minutos gratis (`FREE_MINUTES`) y multiplicar las horas o fracciones por `$20` (`HOURLY_RATE`). No existe ninguna validación sobre el rango horario de 22:00 a 06:00 ni lógica alguna que reduzca el cobro al 50%.

* **Lo que espero que Sentinels diga al respecto:**
  Espero que al evaluar esta regla contra el código fuente mediante «Probar una regla», Sentinels señale que la regla **no se cumple / no está implementada**, indicando que en `parking.py` no hay condiciones que verifiquen horarios nocturnos ni cálculos de descuentos porcentuales sobre la tarifa.

* **Resultado real en Sentinels (`sí la señaló` / `no` / `a medias`):** No se pudo. Al pulsar «Probar regla» apareció «Ya usaste tus consultas de hoy» (límite diario de consultas de IA). 1 de diciembre de 2026, 11:12. Captura: capturas/prueba2-sin-cuota.png
---

## Prueba 3: El defecto sembrado

* **Defecto introducido en la copia del proyecto:**
  En una copia independiente del proyecto, dentro de `parking.py`, se modificó la constante `DAILY_CAP: int = 200` a `DAILY_CAP: int = 500` (incumpliendo la Regla 5 del tope diario de `$200`). Evidencia: capturas/prueba3-defecto.png.

* **¿Sentinels encontró el defecto en la copia?**
  No se analizó la copia con el defecto. No se realizó esta parte.

* **Alternativa recomendada por Sentinels y aplicación manual:**
  No se realizó. No se aplicó ninguna corrección.

* **Resultado tras volver a ejecutar `python3.12 demo.py` y `python3.12 -m pytest -q`:**
  No se realizó la corrección, así que no hay una segunda corrida.

* **Conclusión:**
  No aplica. La prueba 3 quedó como NO REALIZADA: pendiente de computadora para completar el análisis de la copia, la corrección y la segunda corrida de demo.py y pytest.
