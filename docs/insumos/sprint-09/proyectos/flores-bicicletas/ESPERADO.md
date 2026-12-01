# ESPERADO: lo que se espera que Sentinels encuentre en este proyecto


## 1. Tabla de elementos esperados (Prueba 1)

| # | Tipo correcto | Elemento | Frase de `DOCUMENTACION.md` de la que sale |
|---|---|---|---|
| 1 | Requerimiento funcional | Registrar estaciones | «El sistema debe permitir registrar una estación indicando su código, nombre y capacidad.» |
| 2 | Requerimiento funcional | Registrar bicicletas en una estación | «El sistema debe permitir registrar una bicicleta y asignarla a una estación existente.» |
| 3 | Requerimiento funcional | Consultar bicicletas y lugares disponibles | «El sistema debe mostrar cuántas bicicletas y cuántos lugares libres tiene cada estación.» |
| 4 | Requerimiento funcional | Iniciar una renta | «El sistema debe permitir iniciar una renta indicando la persona y la estación de origen, y debe asignar una bicicleta disponible.» |
| 5 | Requerimiento funcional | Finalizar una renta y registrar su duración | «El sistema debe permitir finalizar una renta indicando la estación de destino y debe registrar el tiempo total de uso.» |
| 6 | Requerimiento funcional | Calcular y mostrar el cargo | «El sistema debe calcular y mostrar el cargo de la renta de acuerdo con su duración.» |
| 7 | Requerimiento funcional | Consultar rentas activas | «El sistema debe mostrar las rentas que todavía están activas, incluyendo su número, persona, bicicleta y fecha de inicio.» |
| 8 | Requerimiento funcional | Operar el sistema desde un menú | «El sistema debe mostrar un menú en la terminal para consultar estaciones, iniciar rentas, finalizar rentas, consultar rentas activas y salir.» |
| 9 | No es ninguno (idea no confirmada) | Posible mapa para una versión futura | «Quizá más adelante sería conveniente mostrar las estaciones en un mapa, aunque esa posibilidad todavía no está decidida.» |
| 10 | No es ninguno (idea no confirmada) | Posibles colores en la terminal | «Sería bueno agregar colores a la terminal en otra versión, pero por el momento es solo una idea.» |
| 11 | No es ninguno (detalle técnico) | El proyecto no usa base de datos ni servicios externos | «De esta manera se puede observar el recorrido básico de una renta sin utilizar una base de datos ni conectarse a servicios externos.» |
| 12 | No es ninguno (relleno) | Frase de agradecimiento | «Gracias por su apoyo y por revisar esta documentación.» |

**Totales esperados:**

- **Requerimientos funcionales esperados:** 8.
- **Elementos que no son ninguno:** 4.
- **Reglas de negocio esperadas:** 0.
- **Casos de uso esperados:** 0.
- **Total de frases incluidas en la tabla:** 12.
- Si el modelo convierte las ideas, el detalle técnico o el agradecimiento en un requerimiento, una regla de negocio o un caso de uso, se registrará como error.

---

## 2. Regla para la prueba 2 (una regla que el código no cumple)

**Regla que se evaluará en «Probar una regla»:**

> Cada bloque adicional de hasta 30 minutos debe costar $10.00.

- **Qué la viola:** `bicicletas/tarifas.py` tiene programado `cargo_por_bloque = 12.0` y usa ese valor al calcular el total. Por lo tanto, el código cobra $12.00 en lugar de los $10.00 indicados por la regla de prueba.
- **Qué espero que señale Sentinels:** Que la regla **no se cumple**, señalando `bicicletas/tarifas.py`, especialmente la constante `cargo_por_bloque` o la operación donde se agrega el cargo de los bloques adicionales.
- **Criterio de éxito:** «Sí» si señala `tarifas.py` y reconoce la diferencia entre $12.00 y $10.00. «A medias» si señala el archivo correcto, pero no explica la diferencia. «No» si no señala nada o afirma que la regla se cumple.

---

## 3. Defecto para la prueba 3 (se siembra en una copia)

- **Defecto de la lista cerrada:** uso de un `except` sin tipo, esperado como **`regla propia except-sin-tipo`**.
- **Dónde se siembra:** En una copia del proyecto, dentro del método `_obtener_estacion()` de `bicicletas/servicio.py`, se sustituye:

  ```python
  except KeyError as error:
  ```

  por:

  ```python
  except:
  ```

- **Qué espero que diga Sentinels:** Que existe un `except` sin tipo en `bicicletas/servicio.py` y que esa captura puede ocultar errores que no deberían ignorarse.
- **Criterio de éxito:** «Sí» si señala el `except:` modificado dentro de `_obtener_estacion()`. «A medias» si reconoce el problema pero señala otra parte cercana de `servicio.py`. «No» si no lo encuentra.
- **Alternativa recomendada a aplicar a mano:** Restaurar `except KeyError as error:` para capturar únicamente el error producido cuando el código de la estación no existe y conservar la causa original del error.
- **Comprobación posterior esperada:** Después de corregir la copia, la consulta de una estación existente debe continuar funcionando y un código inexistente debe producir el mensaje «La estación indicada no existe.». La ejecución de esta comprobación y de las pruebas se realizará en la etapa correspondiente; este archivo solo registra lo esperado antes de probar.



