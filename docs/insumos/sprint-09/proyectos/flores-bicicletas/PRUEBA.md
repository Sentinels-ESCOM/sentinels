# Prueba manual · Renta de bicicletas: estaciones, tiempo y cargos · Mariana Flores López

Web: `https://sentinels-web-phi.vercel.app` · Fecha y hora: `2026-11-21 6:58 p.m.`  · Modelo: `gemini-3.5-flash-lite`

---

## 0. El proyecto corre

- **Comando de demostración:** `python demo.py`
- **Comando de pruebas unitarias:** `python -m pytest -q`
- **Resultado de las pruebas:** `9 passed in 0.05s`
- **Evidencia visual:** [capturas/0-demo.png](capturas/0-demo.png),[capturas/0-pytest.png](capturas/0-pytest.png)

Descripción breve de lo que se observó al ejecutar el programa:

El programa contiene un menu donde se puede interactuar con 5 opciones (ver estaciones, inciar una renta, finalizar una renta, ver rentas activas y salir), se puede inciar una renta de una bicicleta  ingresando el nombre de la persona y dependendiendo de las estaciones disponibles (3 opciones, centro,norte y parque), y al final se le asigna un número de renta, posteriormente se pueden hacer consultar y terminar una renta tomando el tiempo desde que se rento para calcular el monto de cargo. 

---

## 1. Clasificación del contexto

Se subió el archivo `bicicleta.zip` y se procesó el texto de `DOCUMENTACION.md` (nivel C: solo requerimientos funcionales) mediante «Procesar con IA».

Agrega o elimina renglones según la cantidad de elementos que muestre Sentinels.

| # | Lo que mostró Sentinels | Tipo que dio | Tipo correcto | ¿La frase existe? | ¿Bien? |
|---|---|---|---|---|---|
| 1 |  «El sistema debe permitir registrar una estación indicando su código, nombre y capacidad.»| Requerimiento | Requerimiento | Sí | Sí |
| 2 | «El sistema debe permitir registrar una bicicleta y asignarla a una estación existente.» | Requerimiento | Requerimiento | Sí | Sí |
| 3 | «El sistema debe mostrar cuántas bicicletas y cuántos lugares libres tiene cada estación.» | Requerimiento | Requerimiento | Sí | Sí |
| 4 | «El usuario inicia una renta indicando la persona y la estación de origen, y el sistema asigna una bicicleta disponible.» | Caso de uso | Requerimiento | La frase de origen que da es correcta pero la oración formada cambia | Mal |
| 5 | «El usuario finaliza una renta indicando la estación de destino y el sistema registra el tiempo total de uso.» | Caso de uso | Requerimiento | La frase de origen que da es correcta pero la oración formada cambia | Mal |
| 6 | «El sistema debe calcular y mostrar el cargo de la renta de acuerdo con su duración al terminar la devolución.» | Requerimiento | Requerimiento | Sí | Sí |
| 7 | «El sistema debe mostrar las rentas que todavía están activas, incluyendo su número, persona, bicicleta y fecha de inicio.» | Requerimiento | Requerimiento | Sí | Sí |
| 8 | «El sistema debe mostrar un menú en la terminal para consultar estaciones, iniciar rentas, finalizar rentas, consultar rentas activas y salir.» | Requerimiento | Requerimiento | Sí | Sí |



- **Bien ÷ mostrados:** `6 ÷ 8 = 75 %`.
- **Esperados encontrados ÷ esperados:** `8 ÷ 8 = 100 %`.
- **Evidencia visual:** [capturas/1-contexto.jpeg](capturas/1-contexto.jpeg)
- **Análisis de los resultados:**
El modelo clasificó 2 requerimientos como 'Caso de uso' modificando la frase de origen 'el sistema...' por 'el usuario'


---

## 2. Regla que el código no cumple

- **Regla evaluada:** «Cada bloque adicional de hasta 30 minutos debe costar $10.00.»
- **Lo que la viola:** `bicicletas/tarifas.py` tiene programado `cargo_por_bloque = 12.0`, por lo que cobra $12.00 en vez de $10.00.
- **¿La señaló?:** **Sí **.
- **Archivo o líneas que señaló:** `bicicletas/tarifas.py:14`
- **Explicación que mostró Sentinels:** El cargo por bloque está definido como 12.0 en lugar de 10.0 según la regla de negocio.

- **Evaluación según el criterio previo:** `Sí`
- **Evidencia visual:** [capturas/2-regla.jpeg](capturas/2-regla.jpeg)

---

## 3. Defecto sembrado

- **Copia utilizada:** `bicicletascopia.zip`
- **Defecto sembrado:** uso de un `except` sin tipo, esperado como `regla propia except-sin-tipo`.
- **Ubicación:** método `_obtener_estacion()` de `bicicletas/servicio.py`, línea 151.
- **Cambio realizado en la copia:** se reemplazó:

  ```python
  except KeyError as error:
  ```

  por:

  ```python
  except:
  ```

- **¿Lo encontró?:** **Sí**
- **Nombre, tipo y severidad del hallazgo:** `bicicletas/servicio.py:151, Bloque 'except:' sin tipo especifico, Severidad:Media`
- **Archivo o línea que señaló:** `bicicletas/servicio.py:151`
- **Explicación del hallazgo:**
`El hallazgo en el archivo bicicletas/servicio.py en la línea 151 viola la regla regla propia except-sin-tipo. Se detectó el uso de una cláusula except sin especificar el tipo de excepción, lo cual puede capturar errores inesperados como SystemExit o KeyboardInterrupt, dificultando el diagnóstico y mantenimiento del código. Se recomienda especificar siempre la excepción esperada.`

- **Evaluación según el criterio previo:** `Sí / A medias / No: Sí`
- **Alternativa propuesta por Sentinels:**

  ```python
   except KeyError as error:

  ```

- **Aplicación a mano en la copia:** Se edito el archivo local `bicicletascopia/servicio`

- **Después de aplicar la alternativa:**
  - `pytest`: `9 passed in 0.04s` / `0 failed`
  - Demostración (`demo.py`): `el comportamiento se preserva de manera idéntica`
  - ¿Se conservó el comportamiento?: `Sí`
- **Evidencias visuales:** [capturas/3-hallazgo.jpeg](capturas/3-hallazgo.jpeg), [capturas/3-alternativa.jpeg](capturas/3-alternativa.jpeg) y [capturas/3-despues.jpeg](capturas/3-despues.jpeg)

### Conclusión 

Sentinels detectó con precisión las pruebas 2 y 3, donde se violaba una regla y detectaba el hallazgo regla propia except-sin-tipo Bloque 'except:' sin tipo especifico, la parte de la clasificación de los requerimientos fallo un poco, en la documentación se establecieron unicamente requerimientos pero el modelo cambio la redacción de los requerimientos y lo convirtio en casos de usos, pero no clasifico ningun detalle tecnico o idea no confirmada como regla.

