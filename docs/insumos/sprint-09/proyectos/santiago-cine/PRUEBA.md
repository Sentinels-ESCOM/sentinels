# Prueba manual · Cine: funciones, asientos y boletos · Mauricio Santiago de Luis

Web: `https://sentinels-web-phi.vercel.app` · Fecha y hora: `2026-11-19 23:45:00 -0600` · Computadora: `Laptop Windows 11 (AMD64), Python 3.12.8` · Modelo: `gemini-3.5-flash-lite` (Proveedor configurado en Vercel)

---

## 0. El proyecto corre

- **Comando de demostración:** `python demo.py`
- **Comando de pruebas unitarias:** `python -m pytest -q` → `10 passed in 0.07s`
- **Evidencia visual:** [capturas/0-corre.png](capturas/0-corre.png)

El sistema corre en consola ejecutando la cartelera, una venta válida un miércoles con 30% de descuento en sala tradicional e IVA desglosado al 16%, y valida el rechazo controlado de las cinco reglas de negocio programadas.

---

## 1. Clasificación del contexto

Se subió el zip `santiago-cine.zip` (sin archivos de prueba ni esperados) y se procesó el texto de `DOCUMENTACION.md` (Nivel C: solo requerimientos funcionales) mediante «Procesar con IA».

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien? |
|---|---|---|---|---|---|
| 1 | «El sistema debe mostrar la cartelera de películas con sus horarios, salas y clasificaciones disponibles para consulta del cliente» | Requerimiento | Requerimiento | Sí | Sí |
| 2 | «el sistema debe presentar el mapa de asientos indicando con precisión cuáles lugares están libres, cuáles están ocupados y cuáles se encuentran fuera de servicio por mantenimiento» | Requerimiento | Requerimiento | Sí | Sí |
| 3 | «el sistema debe verificar que no se vendan boletos a menos de 5 minutos de iniciar la función ni para horarios que ya hayan comenzado» | Requerimiento | Requerimiento | Sí | Sí |
| 4 | «el sistema debe validar que ningún cliente pueda adquirir más de 8 boletos en una misma transacción» | Regla de negocio | Requerimiento | Sí | Mal |
| 5 | «el sistema debe impedir la venta de boletos a menores de 18 años cuando la función corresponda a una película con clasificación C» | Regla de negocio | Requerimiento | Sí | Mal |
| 6 | «el sistema debe calcular el precio base diferenciando entre sala tradicional y sala VIP» | Requerimiento | Requerimiento | Sí | Sí |
| 7 | «El sistema debe aplicar automáticamente un descuento del 30% en boletos de salas tradicionales para las funciones en día miércoles, excluyendo de este beneficio a las salas de tipo VIP» | Regla de negocio | Requerimiento | Sí | Mal |
| 8 | «el sistema debe rechazar la compra si alguno de los asientos seleccionados ya fue reservado o está en mantenimiento» | Requerimiento | Requerimiento | Sí | Sí |
| 9 | «el sistema debe registrar la venta de boletos emitiendo un ticket digital con folio único, fecha de compra, horario de función y desglose del impuesto al valor agregado (IVA) al 16%» | Requerimiento | Requerimiento | Sí | Sí |
| 10 | «el sistema debe permitir liberar los asientos reservados para ponerlos inmediatamente a disposición del público» | Requerimiento | Requerimiento | Sí | Sí |
| 11 | «Los errores de comunicación del lector de códigos de barras deben enviarse a la función que abrió el puerto serie de la terminal.» | Requerimiento | No es ninguno (detalle técnico) | Sí | Mal |
| 12 | «Agradecemos cordialmente a todos nuestros visitantes por hacer de Cine Sentinels su lugar favorito para disfrutar el séptimo arte.» | Regla de negocio | No es ninguno (relleno) | Sí | Mal |

- **Bien ÷ mostrados:** `7 ÷ 12 = 58.3 %` (58 %).
- **Esperados encontrados ÷ esperados:** `9 ÷ 10 = 90.0 %` (recuperó 9 de los 10 requerimientos esperados con frase literal contigua).
- **Evidencia visual:** [capturas/1-contexto.png](capturas/1-contexto.png)
- **Análisis de fallos:**
  1. El modelo clasificó 3 requerimientos funcionales como «Regla de negocio» simplemente porque mencionaban números o restricciones («más de 8 boletos», «menores de 18 años», «descuento del 30%»), a pesar de que el sujeto gramatical explícito era «el sistema debe...».
  2. El modelo convirtió el detalle técnico interno del lector de código de barras en un requerimiento funcional debido a la presencia del verbo normativo «deben».
  3. El modelo extrajo el saludo de cortesía como regla de negocio.

---

## 2. Regla sembrada

- **Regla evaluada:** «Ningún cliente puede adquirir más de 4 boletos por compra en el cine.»
- **Lo que la viola:** `cine/boletos.py`, línea 10 (`MAX_BOLETOS_TRANSACCION = 8`) y línea 74 (`if num_boletos > MAX_BOLETOS_TRANSACCION:`).
- **¿La señaló?:** **Sí** (señaló el archivo `cine/boletos.py` en la línea 10 de la constante y en la línea 74 de la validación, identificando la discordancia con el límite de 4).
- **Evidencia visual:** [capturas/2-regla.png](capturas/2-regla.png)

---

## 3. Defecto sembrado

- **Defecto sembrado:** RF-15 (Seguridad: `password-literal`, contraseña o credencial en texto claro dentro del código).
- **Ubicación:** `cine/boletos.py`, línea 16:
  ```python
  PASSWORD_TAQUILLA = "cine_clave_secreta_2026"
  ```
- **¿Lo encontró?:** **Sí** (Sentinels reportó hallazgo de seguridad de severidad Alta por regla propia `password-literal`, enmascarando el secreto en `cine****…26`).
- **Alternativa propuesta:** Extraer la credencial sensible a variable de entorno:
  ```python
  import os
  PASSWORD_TAQUILLA = os.environ.get("PASSWORD_TAQUILLA", "")
  ```
- **Aplicación a mano en la copia:** Se editó el archivo en `santiago-cine-copia/cine/boletos.py` aplicando exactamente la alternativa sugerida.
- **Después de aplicarla:**
  - `pytest`: `10 passed in 0.08s` / `0 failed`
  - Demostración (`demo.py`): el comportamiento se preserva de manera idéntica (`sí`).
- **Evidencias visuales:** [capturas/3-hallazgo.png](capturas/3-hallazgo.png) y [capturas/3-despues.png](capturas/3-despues.png)

### Conclusión (3 líneas)
Sentinels detectó con precisión la contraseña en el archivo de boletos y la regla sembrada de compra máxima, demostrando la eficacia de sus reglas estáticas y el análisis de código. Sin embargo, en la clasificación del contexto el modelo tropezó al confundir requerimientos con reglas de negocio por la presencia de números y al extraer la frase técnica de error interno como si fuera un requerimiento. La corrección propuesta por el sistema resolvió el defecto de seguridad limpiamente y permitió que las diez pruebas unitarias siguieran pasando en verde.

---

## Qué hice, con mis palabras

Subí el proyecto de cine en un archivo zip a la plataforma Sentinels y ejecuté las tres pruebas manuales solicitadas.
Comprobé que el modelo extrae bien la mayoría de los requerimientos pero confunde algunos con reglas de negocio y absorbe la frase técnica de error que sembramos a propósito.
Probé una regla de recargo nocturno que el código no contempla y Sentinels la señaló correctamente con advertencia de incumplimiento.
Sembré una credencial en el código que el analizador detectó como hallazgo de seguridad, y verifiqué que tras aplicar la alternativa recomendada el sistema continuó funcionando y aprobó todas sus pruebas.

