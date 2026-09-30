# Evidencia de pruebas automatizadas — SP2-A08

Responsable: Mauricio Santiago De Luis. Fecha local: 29-sep-2026. Windows y Python 3.12.8.
Ruta de ejecución: `api/`. Suite: `tests/test_ia_provider.py`.

```powershell
py -3.12 -m ruff check --target-version py312 app/ia tests/test_ia_provider.py
py -3.12 -m pytest -q
```

Salida observada:

```text
All checks passed!
...............................                                          [100%]
31 passed in 0.30s
```

Las conexiones de red se bloquean mediante un fixture; la suite borra las variables de la llave y
del proveedor antes de cada prueba. Solo usa credenciales sintéticas como `prueba`. El adaptador
Gemini se verifica con respuestas HTTP simuladas. La evidencia real está en la comparación separada.

| Grupo comprobado | Resultado |
|---|---|
| Proveedor simulado devuelve explicación con esquema válido | Pasa |
| Tope cero: no realiza ninguna consulta | Pasa |
| Proveedor que nunca responde: termina con aviso estático | Pasa |
| Esquema incorrecto y explicación mayor a 120 palabras | Se descartan |
| Archivo, línea, regla o id cambiados; contexto inventado | Se descartan |
| Presupuesto compartido por tres solicitudes concurrentes | Solo dos consultas con presupuesto para dos |
| Consulta fallida | Consume su reserva; no reintenta ni reembolsa |
| HTTP 400, 401, 403, 404, 429 y 503 | Aviso controlado, sin llave en el error |
| Respuesta vacía, sin candidatos, truncada, texto no JSON o array | Se descartan |
| Texto dividido en varias partes y parte de pensamiento | Se concatena solo el texto de respuesta |
| Variables en español y alias anteriores | Nombres de Sprint 2 prevalecen |
| Llave ausente y nombre de modelo que intenta cambiar la URL | Error de configuración |
| Llave en encabezado, temperatura 0 y tope enviado a Gemini | Correctos |
| Archivo JSON Schema y contrato utilizado por el código | Consistentes |

Comprobaciones adicionales: `git diff --check` sin errores; búsqueda de patrones de llaves Gemini en
`api/`, los insumos de Sprint 2 y la ADR con **0 archivos coincidentes**. Un control sintético con
prefijo de llave y 40 caracteres sí fue detectado. La comparación guardada se revalidó: **20 filas
únicas**, hashes coincidentes con el corpus y **11 respuestas** aceptadas nuevamente por el contrato.

Esta suite no demuestra que las explicaciones sean semánticamente correctas, que nunca haya
alucinaciones ni que Gemini siempre esté disponible. Esas propiedades requieren evaluación
independiente y supervisión. No se ejecuta el código del corpus ni se prueba aquí una ruta FastAPI.
