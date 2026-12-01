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

* **Resultado real en Sentinels (`sí la señaló` / `no` / `a medias`):**
  *(Completar después de usar «Probar una regla» en la web y adjuntar captura con la barra de direcciones visible)*

---

## Prueba 3: El defecto sembrado

* **Defecto introducido en la copia del proyecto:**
  En una copia independiente del proyecto, dentro de `parking.py`, se modificó la constante `DAILY_CAP: int = 200` a `DAILY_CAP: int = 500` (incumpliendo la Regla 5 del tope diario de `$200`).

* **¿Sentinels encontró el defecto en la copia?**
  *(Completar después de subir el `.zip` de la copia a Sentinels)*

* **Alternativa recomendada por Sentinels y aplicación manual:**
  *(Anotar la sugerencia de Sentinels y confirmar su aplicación manual en `parking.py`)*

* **Resultado tras volver a ejecutar `python3.12 demo.py` y `python3.12 -m pytest -q`:**
  *(Anotar si las 6 pruebas volvieron a pasar en verde y la demo volvió a mostrar `fee=200`)*

* **Conclusión (3 líneas):**
  *(Escribe aquí tus 3 líneas de conclusión propias tras completar la Prueba 3)*

## Prueba 2 · Descuento nocturno

- Resultado: NO DETECTADA. El análisis muestra 18 hallazgos de buenas prácticas (ruff D100 a D103) y 0 de seguridad y optimización. La regla de negocio no se evalúa en Sentinels.
- Captura: capturas/prueba2-descuento-nocturno-analisis.png
- Computadora: celular, web en sentinels-web-phi.vercel.app
- Fecha y hora: 1 de diciembre de 2026, 06:10 (hora del análisis)
