# ESPERADO.md · Cajero de banco · Alma Jessica Toribio Segura

Escrito **antes** de subir el proyecto a Sentinels. La hora del commit de este archivo en la rama `docs/proyectos/toribio` constituye la evidencia previa.
**Fecha y hora:** Sábado 21/11/2026 a las 18:35.

Nivel de documentación: **B** (solo reglas de negocio). Se ingresa el contenido íntegro de `DOCUMENTACION.md` en el módulo de procesamiento de contexto de Sentinels.

---

## Prueba 1 · Lo que espero que clasifique Sentinels

A partir del texto en lenguaje natural de `DOCUMENTACION.md`, se identifican las siguientes reglas de negocio del dominio bancario y frases informativas/de relleno:

| # | Tipo correcto | Elemento | Frase de `DOCUMENTACION.md` de la que sale |
|---|---|---|---|
| 1 | regla de negocio | Monto mínimo de retiro de 100 pesos | «El monto mínimo para realizar un retiro de efectivo es de 100 pesos.» |
| 2 | regla de negocio | Retiros únicamente en múltiplos de 100 pesos (denominaciones de 100, 200 y 500) | «Solo se permite retirar cantidades que sean múltiplos de 100 pesos, ya que el dispensador únicamente maneja billetes de 100, 200 y 500 pesos.» |
| 3 | regla de negocio | Monto máximo de 5,000 pesos por transacción de retiro individual | «En una sola transacción, el monto máximo que se puede retirar es de 5,000 pesos.» |
| 4 | regla de negocio | Límite diario acumulado de 8,000 pesos de retiro por cuenta | «Además, por seguridad de los usuarios, ningún cliente puede retirar más de 8,000 pesos acumulados en un mismo día con la misma cuenta.» |
| 5 | regla de negocio | Sin sobregiro: saldo suficiente para retiro | «Si el saldo disponible en la cuenta es inferior al monto solicitado, la transacción se cancela inmediatamente ya que no se permite sobregiro ni saldo negativo.» |
| 6 | regla de negocio | Bloqueo automático tras 3 intentos fallidos consecutivos de NIP | «Si se introduce un NIP erróneo 3 veces consecutivas, la cuenta queda bloqueada de forma preventiva y no podrá realizar retiros ni depósitos hasta que el titular acuda a su sucursal.» |
| 7 | regla de negocio | NIP correcto reinicia contador de fallos | «Cuando se introduce el NIP correcto, el contador de intentos fallidos se reinicia a cero.» |
| 8 | regla de negocio | Depósito mínimo de 50 pesos por operación | «Se pueden realizar depósitos en efectivo a cuentas activas a partir de 50 pesos como monto mínimo.» |
| 9 | regla de negocio | Depósito máximo de 10,000 pesos por operación | «En una sola transacción de depósito no se aceptan más de 10,000 pesos en efectivo.» |
| 10 | regla de negocio | Depósitos prohibidos a cuentas bloqueadas | «Bajo ninguna circunstancia se aceptan depósitos dirigidos a una cuenta que se encuentre en estado bloqueado.» |
| 11 | no es ninguno | Presentación del servicio (relleno) | «Nuestro servicio de cajero automático busca ofrecer a los cuentahabientes retiros y depósitos rápidos y seguros las 24 horas del día.» |
| 12 | no es ninguno | Requisito de captura de NIP | «Para realizar cualquier movimiento, el cuentahabiente debe ingresar su Número de Identificación Personal (NIP).» |
| 13 | no es ninguno | Despedida y agradecimiento | «Gracias por su confianza al operar con nuestra red bancaria.» |

**Resumen esperado:**
- **Reglas de negocio:** 10
- **Requerimientos funcionales:** 0 (en nivel B no hay requerimientos formales en el documento)
- **Casos de uso:** 0
- **No es ninguno / Relleno:** 3 (filas 11 a 13)

**Métrica de evaluación:**
- `Bien ÷ mostrados`: Elementos clasificados correctamente por Sentinels ÷ Total de elementos mostrados.
- `Esperados encontrados ÷ esperados`: Cuántas de las 10 reglas de negocio esperadas fueron detectadas con el tipo «Regla de negocio» ÷ 10.

---

## Prueba 2 · Regla sembrada (el código no la cumple)

- **Regla a ingresar en «Probar una regla»:**  
  *«Ninguna cuenta puede realizar más de 3 retiros de efectivo en el mismo día.»*
- **Lo que la viola en el código:**  
  En [`cajero/operaciones.py`](cajero/operaciones.py), en el método `retirar_efectivo` (líneas 63 a 128), el sistema lleva el acumulado de dinero retirado (`self.retiros_diarios[(numero_cuenta, hoy)]`), pero **nunca contabiliza la cantidad de operaciones de retiro realizadas en el día**. Un usuario puede hacer 4 o más retiros pequeños en la misma fecha sin que el cajero lo impida.
- **Lo que espero de Sentinels:**  
  Que señale el archivo `cajero/operaciones.py` dentro de la función `retirar_efectivo` como el lugar relacionado y dictamine que el código **no** la cumple o la cumple **a medias** por ausencia de contador transaccional.

---

## Prueba 3 · Defecto sembrado (en copia para análisis)

- **Defecto sembrado:**  
  Inclusión de un módulo no utilizado: `import sys` en [`cajero/cuenta.py`](cajero/cuenta.py) (línea 3).
- **Lo que espero de Sentinels:**  
  Detección de hallazgo de severidad baja perteneciente al catálogo de reglas de buenas prácticas / calidad de código (`import-no-usado` o equivalente). Al presionar «Proponer alternativas», la IA recomendará remover la línea innecesaria.
- **Verificación posterior:**  
  Aplicando la remoción recomendada, `pytest -v` debe mantener las **19 pruebas en verde** y la salida de `demo.py` debe ser completamente idéntica a la original.
