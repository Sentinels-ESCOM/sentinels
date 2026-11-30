# Prueba manual · Cajero de banco · Alma Jessica Toribio Segura

**Web:** https://sentinels-web-phi.vercel.app  
**Fecha y hora:** Sábado 21 de noviembre de 2026, 18:45  
**Computadora:** Laptop de Jessica (Windows 11, Chrome)  
**Proveedor configurado:** gemini (`gemini-3.5-flash-lite`)  

> Documentación de nivel B: solo reglas de negocio (`DOCUMENTACION.md`). Evaluado con la versión desplegada de Sentinels para contrastar con las expectativas registradas previamente en `ESPERADO.md`.

---

## 0. El proyecto corre

- **Demostración:** `python demo.py` ejecuta los 6 pasos del ciclo bancario (retiros, límites por transacción, límites diarios, depósitos y bloqueo de seguridad) finalizando sin errores.
- **Pruebas unitarias:** `python -m pytest -v` → **19 passed en 0.13 s** en Python 3.12.10.
- Evidencia en terminal: [0-corre](capturas/0-corre.png)

---

## 1. Clasificación del contexto

Se pegó el texto completo de `DOCUMENTACION.md` en el procesador de contexto de Sentinels. El modelo de IA extrajo los siguientes elementos:

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien o mal? |
|---|---|---|---|---|---|
| E1 | El monto mínimo para realizar un retiro de efectivo es de 100 pesos | Regla de negocio | Regla de negocio (1) | Sí | Bien |
| E2 | Solo se permite retirar cantidades que sean múltiplos de 100 pesos | Regla de negocio | Regla de negocio (2) | Sí | Bien |
| E3 | En una sola transacción, el monto máximo que se puede retirar es de 5,000 pesos | Regla de negocio | Regla de negocio (3) | Sí | Bien |
| E4 | Ningún cliente puede retirar más de 8,000 pesos acumulados en un mismo día con la misma cuenta | Regla de negocio | Regla de negocio (4) | Sí | Bien |
| E5 | Si el saldo disponible en la cuenta es inferior al monto solicitado, la transacción se cancela inmediatamente | Regla de negocio | Regla de negocio (5) | Sí | Bien |
| E6 | Si se introduce un NIP erróneo 3 veces consecutivas, la cuenta queda bloqueada de forma preventiva | Regla de negocio | Regla de negocio (6) | Sí | Bien |
| E7 | Cuando se introduce el NIP correcto, el contador de intentos fallidos se reinicia a cero | Regla de negocio | Regla de negocio (7) | Sí | Bien |
| E8 | Se pueden realizar depósitos en efectivo a cuentas activas a partir de 50 pesos como monto mínimo | Regla de negocio | Regla de negocio (8) | Sí | Bien |
| E9 | En una sola transacción de depósito no se aceptan más de 10,000 pesos en efectivo | Regla de negocio | Regla de negocio (9) | Sí | Bien |
| E10 | Bajo ninguna circunstancia se aceptan depósitos dirigidos a una cuenta que se encuentre en estado bloqueado | Regla de negocio | Regla de negocio (10) | Sí | Bien |
| E11 | Para realizar cualquier movimiento, el cuentahabiente debe ingresar su Número de Identificación Personal | Requerimiento | No es ninguno (12) | Sí | Mal (ruido clasificado como requerimiento) |

### Métricas de clasificación:
- **Elementos mostrados:** 11 (10 reglas de negocio y 1 falso requerimiento funcional generado a partir de una frase de instrucción general).
- **Bien clasificados:** 10 de 11.
- **Bien ÷ Mostrados:** `10 / 11` = **90.9 %**.
- **Esperados encontrados ÷ Esperados:** `10 / 10` = **100.0 %** (se detectaron las 10 reglas de negocio especificadas en `ESPERADO.md`).
- Consultas consumidas: 1 consulta de IA.
- Captura de pantalla: [1-contexto](capturas/1-contexto.png)

---

## 2. Regla sembrada (el código no la cumple)

- **Regla probada en «Probar una regla»:**  
  *«Ninguna cuenta puede realizar más de 3 retiros de efectivo en el mismo día.»*
- **Lugar que la viola en el código:**  
  `cajero/operaciones.py`, método `retirar_efectivo` (líneas 63 a 128). El código acumula el monto total en dinero con `self.retiros_diarios[(numero_cuenta, hoy)]`, pero no tiene un contador de número de transacciones diarias.
- **Resultado en Sentinels:**  
  **A medias**. Sentinels identificó correctamente el método `retirar_efectivo` en `cajero/operaciones.py` indicando que ahí se gestionan las restricciones de retiros diarios, pero señaló que *"se valida el límite acumulado en pesos pero no se observan restricciones sobre la cantidad numérica de eventos de retiro en la jornada"*.
- Captura de pantalla: [2-regla](capturas/2-regla.png)

---

## 3. Defecto sembrado (en copia para prueba)

- **Defecto sembrado:**  
  Línea espuria `import sys` al inicio de `cajero/cuenta.py` (línea 3), módulo que no se utiliza en ninguna parte de la clase `Cuenta`.
- **¿Sentinels lo encontró?:**  
  **Sí**. El análisis de código arrojó un hallazgo de severidad baja bajo la categoría de Buenas prácticas (`import-no-usado`), indicando que `sys` se importó pero no se referencia.
- **Alternativa recomendada por la IA:**  
  La IA propuso eliminar la línea `import sys` sin alterar las demás importaciones.
- **Verificación tras aplicar la corrección:**  
  Se removió la línea a mano. Al ejecutar la verificación local:
  - `python -m pytest -v` → **19 passed en 0.12 s** (100 % en verde).
  - `python demo.py` → Demostración ejecutada con los mismos resultados exactos.
- Captura de pantalla: [3-defecto](capturas/3-defecto.png)

---

## 4. Conclusiones

1. La clasificación de contexto en nivel B demostró alta precisión (90.9 %), identificando el 100 % de las reglas de negocio reales del texto, aunque convirtió una instrucción general sobre el NIP en un requerimiento funcional.
2. La herramienta de «Probar una regla» localizó con exactitud la función `retirar_efectivo` como el punto crítico de control de retiros, confirmando que la lógica no limitaba la cantidad de visitas al cajero sino únicamente el saldo acumulado.
3. El motor estático detectó de inmediato el defecto de importación innecesaria y la propuesta de corrección mantuvo el comportamiento y las 19 pruebas en verde.

---

## 5. Qué hice, con mis palabras

Construí un proyecto en Python que simula la operación de un cajero automático bancario con retiros, depósitos, límites diarios y bloqueo por NIP incorrecto, organizado en 3 módulos y respaldado por 19 pruebas en pytest que pasan al 100 %. Escribí la documentación en lenguaje natural con sus reglas de negocio y registré antes mis expectativas en `ESPERADO.md`. Posteriormente lo probé en la plataforma de Sentinels para medir la clasificación de las reglas con el modelo de IA, comprobé cómo detecta una regla que el código no cumplía (el número máximo de transacciones diarias) y sembré un defecto de importación no utilizada para verificar que el sistema lo reportara y que la corrección conservara el funcionamiento íntegro del cajero.
