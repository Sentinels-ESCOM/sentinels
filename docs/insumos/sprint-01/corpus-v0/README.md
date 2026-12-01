# SP1-A06 — Corpus inicial de prueba

Responsable: Sergio Alejandro Vera Martínez (Núcleo)
Sprint 1 — Sentinels

5 archivos con errores sembrados y etiquetados + 1 archivo limpio. Sirven para medir,
por regla, la tasa de detección (RNF-04) y los falsos positivos de las herramientas
listadas en SP1-A05.

## 01_nombres_incorrectos.py — nombres que no siguen PEP 8 (RF-07)

| Línea | Problema |
|---|---|
| 3 | `maxRetries`: constante en camelCase, debería ser `MAX_RETRIES` |
| 5 | `DefaultTimeout`: constante en CapWords, debería ser `DEFAULT_TIMEOUT` |
| 8 | `usuario_sistema`: nombre de clase en snake_case, debería ser `UsuarioSistema` |
| 11, 13, 14 | `NombreUsuario`, `Edad`: parámetros/atributos en CapWords, deberían ser `nombre_usuario`, `edad` |
| 17 | `CalcularDescuento`: nombre de función en CapWords, debería ser `calcular_descuento` |
| 17 | `Precio`, `Porcentaje`: parámetros en CapWords |
| 19 | `ValorFinal`: variable local en CapWords |
| 23 | `obtenerUsuarioActivo`, `listaUsuarios`: función y parámetro en camelCase |
| 25–28 | `UsuarioEncontrado`, `Usuario`: variables locales en CapWords |

## 02_sin_docstrings.py — funciones, clases y módulo sin docstring (RF-08)

| Línea | Problema |
|---|---|
| 1 | El módulo no tiene docstring |
| 4 | `class Circulo`: sin docstring |
| 6 | `__init__`: sin docstring |
| 9 | `area`: sin docstring |
| 12 | `perimetro`: sin docstring |
| 16 | `convertir_celsius_a_fahrenheit`: sin docstring |
| 20 | `es_numero_primo`: sin docstring |

## 03_eval_inseguro.py — eval inseguro, con contraste de severidad (RF-13)

| Línea | Problema | Severidad esperada |
|---|---|---|
| 10 | `eval(expresion)` sobre una cadena fija (`"2 + 2 * 10"`, línea 9) | Baja |
| 20 | `eval(expresion_usuario)` sobre el resultado de `input()` (línea 19) | Crítica |
| 28 | `eval(comando_recibido)` sobre un parámetro que llega de fuera de la función (equivalente a dato externo, p. ej. de una petición HTTP) | Crítica |

## 04_sql_fstring.py — inyección SQL (RF-14)

| Línea | Problema |
|---|---|
| 9 | Consulta armada con f-string usando `nombre_usuario` sin escapar |
| 17 | Consulta armada por concatenación de cadenas usando `id_registro` sin escapar |
| 22–25 | Caso de control correcto (`buscar_por_correo`): usa parámetros (`?`) en vez de f-string — no debe producir hallazgo |

## 05_contrasena_hardcodeada.py — secretos en el código (RF-15)

| Línea | Problema |
|---|---|
| 5 | `DB_PASSWORD = "S3ntinels_2026!"` — contraseña escrita directamente en el código |
| 7 | `API_TOKEN = "token_de_prueba_no_real_123"` — token de API escrito directamente en el código (valor ficticio) |
| 14 | Uso de `DB_PASSWORD` para construir una cadena de conexión |
| 19 | Uso de `API_TOKEN` en un encabezado de autorización |

## 06_archivo_limpio.py — sin defectos sembrados

Ninguna regla del corpus (nombres, docstrings, eval, SQL, secretos) debería producir
un hallazgo en este archivo. Se usa para medir falsos positivos (0 esperados).

## Notas

- Los números de línea corresponden exactamente a los archivos tal como están en esta
  carpeta; si algún archivo se reformatea (por ejemplo con `black`), hay que actualizar
  esta tabla.
- Este corpus cubre RF-07, RF-08, RF-13, RF-14 y RF-15. Para el resto de reglas
  (complejidad, código muerto/duplicado, manejo de errores, secretos por entropía,
  deserialización insegura, dependencias vulnerables, patrones ineficientes) hace falta
  ampliar el corpus en sprints posteriores, conforme se implementen esos motores.
