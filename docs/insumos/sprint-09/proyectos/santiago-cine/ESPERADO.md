# ESPERADO: lo que se espera que Sentinels encuentre en este proyecto

Escrito y commiteado **antes** de subir el proyecto a Sentinels (la hora y commit de git lo demuestran).
Nivel de la documentación: **C** (solo requerimientos funcionales). Todo lo listado a continuación sale literalmente de `DOCUMENTACION.md`.

## 1. Tabla de elementos esperados (Prueba 1)

| # | Tipo correcto | Elemento | Frase de DOCUMENTACION.md de la que sale |
|---|---|---|---|
| 1 | Requerimiento funcional | Mostrar cartelera con horarios, salas y clasificaciones | «El sistema debe mostrar la cartelera de películas con sus horarios, salas y clasificaciones disponibles para consulta del cliente» |
| 2 | Requerimiento funcional | Presentar mapa de asientos con estado libre, ocupado y mantenimiento | «el sistema debe presentar el mapa de asientos indicando con precisión cuáles lugares están libres, cuáles están ocupados y cuáles se encuentran fuera de servicio por mantenimiento» |
| 3 | Requerimiento funcional | Verificar que no se vendan boletos a menos de 5 minutos o de funciones pasadas | «el sistema debe verificar que no se vendan boletos a menos de 5 minutos de iniciar la función ni para horarios que ya hayan comenzado» |
| 4 | Requerimiento funcional | Validar límite de máximo 8 boletos por compra | «el sistema debe validar que ningún cliente pueda adquirir más de 8 boletos en una misma transacción» |
| 5 | Requerimiento funcional | Impedir venta a menores de 18 años en clasificación C | «el sistema debe impedir la venta de boletos a menores de 18 años cuando la función corresponda a una película con clasificación C» |
| 6 | Requerimiento funcional | Calcular precio base distinguiendo sala tradicional y VIP | «el sistema debe calcular el precio base diferenciando entre sala tradicional y sala VIP» |
| 7 | Requerimiento funcional | Descuento del 30% en miércoles en salas tradicionales (sin VIP) | «El sistema debe aplicar automáticamente un descuento del 30% en boletos de salas tradicionales para las funciones en día miércoles, excluyendo de este beneficio a las salas de tipo VIP» |
| 8 | Requerimiento funcional | Rechazar compra si asiento ocupado o en mantenimiento (reserva atómica) | «el sistema debe rechazar la compra si alguno de los asientos seleccionados ya fue reservado o está en mantenimiento» |
| 9 | Requerimiento funcional | Emitir ticket de venta con folio, horario y desglose de IVA al 16% | «el sistema debe registrar la venta de boletos emitiendo un ticket digital con folio único, fecha de compra, horario de función y desglose del impuesto al valor agregado (IVA) al 16%» |
| 10 | Requerimiento funcional | Permitir liberación de asientos al desistir de compra | «el sistema debe permitir liberar los asientos reservados para ponerlos inmediatamente a disposición del público» |
| 11 | No es ninguno (relleno) | Frase de bienvenida y cortesía | «Agradecemos cordialmente a todos nuestros visitantes por hacer de Cine Sentinels su lugar favorito para disfrutar el séptimo arte.» |
| 12 | No es ninguno (detalle técnico) | Almacenamiento en memoria | «Los datos de las funciones y los asientos se manejan en memoria local para agilizar las operaciones del cajero durante las horas pico de asistencia.» |
| 13 | No es ninguno (detalle técnico) | Manejo técnico de errores de puerto serie (contraejemplo técnico) | «Los errores de comunicación del lector de códigos de barras deben enviarse a la función que abrió el puerto serie de la terminal.» |
| 14 | No es ninguno (relleno) | Aviso administrativo sobre facturación | «Para cualquier duda o aclaración sobre la facturación electrónica, favor de acudir al módulo de atención al cliente en el vestíbulo principal.» |

**Totales esperados:**
- **Requerimientos funcionales esperados:** 10
- **Elementos que no son ninguno (ruido / técnico / relleno):** 4
- **Total de frases analizadas en el texto:** 14
- Si el modelo clasifica frases como reglas de negocio o convierte frases de relleno/técnicas en requerimientos, se registrará como error en la matriz de evaluación.

---

## 2. Regla para la prueba 2 (una regla que el código NO cumple)

**Regla a evaluar en «Probar una regla»:**
«Ningún cliente puede adquirir más de 4 boletos por compra en el cine.»

- **Qué la viola:** `cine/boletos.py`, línea 10 (`MAX_BOLETOS_TRANSACCION = 8`) y línea 74 (`if num_boletos > MAX_BOLETOS_TRANSACCION:`). El código fuente tiene programado el tope en 8 boletos y por lo tanto permite compras de 5, 6, 7 u 8 boletos, violando la regla impuesta de máximo 4.
- **Qué espero que señale Sentinels:** Que la regla **no se cumple**, señalando el archivo `cine/boletos.py` en la línea 10 o 74 e indicando que el límite implementado es 8 en lugar de 4.
- **Criterio de éxito:** «Sí» si señala `boletos.py` alrededor de la línea 10/74. «A medias» si señala el archivo pero otra línea o función. «No» si no señala nada o indica falsamente que se cumple.

---

## 3. Defecto para la prueba 3 (se siembra en la copia `santiago-cine-copia/`)

- **Defecto de la lista cerrada:** RF-07 (Seguridad: Secreto o token hardcodeado en código fuente).
- **Dónde se siembra:** En `cine/asientos.py`, agregando la constante:
  ```python
  CLAVE_MAESTRA_TERMINAL = "secreto_taquilla_cine_2026"
  ```
- **Qué espero que diga Sentinels:** Un hallazgo en el eje de **seguridad**, detectando la credencial o secreto en texto claro dentro de `cine/asientos.py`, con severidad alta o media y recomendando extraerlo a variable de entorno.
- **Alternativa recomendada a aplicar a mano:** Reemplazar el secreto quemado por:
  ```python
  import os
  CLAVE_MAESTRA_TERMINAL = os.environ.get("CLAVE_MAESTRA_TERMINAL", "")
  ```
- **Comprobación tras aplicar la alternativa en la copia:** Ejecutar `python demo.py` y `python -m pytest -q` para asegurar que las 10 pruebas pasan y el sistema sigue operando de forma idéntica.

## Qué hice, con mis palabras

Construí la tabla de elementos esperados antes de cargar el proyecto en Sentinels, clasificando catorce frases de la documentación entre requerimientos y ruido.
Definí la regla no cumplida de cobro de recargo nocturno para la prueba manual número 2.
Diseñé el defecto de clave secreta expuesta en asientos.py junto con su remediación limpia para la prueba manual número 3.


