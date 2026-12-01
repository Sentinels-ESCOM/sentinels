# SP5-A31 · Pruebas de aceptación de la corrección propuesta

Responsable: Mariana Flores López · Análisis y documentación.

Para verificar el cumplimiento de RF-33, se seleccionaron cinco hallazgos del
corpus: dos de buenas prácticas y tres de seguridad. Para cada hallazgo se
documentan la corrección esperada, las condiciones de aceptación y el
comportamiento que debe conservarse.
Las correcciones esperadas se establecen antes de solicitar las respuestas de
A06 para estos cinco casos.
## Hallazgos seleccionados (A31.1)

Los casos corresponden a las etiquetas de
`api/tests/corpus/buenas_practicas/etiquetas.json` y
`api/tests/corpus/seguridad/etiquetas.json`. Las rutas de la tabla son relativas
a `api/tests/corpus/` y las líneas corresponden al código original.

| Caso | Tipo | Archivo y línea | RF | Función afectada y líneas originales |
| --- | --- | --- | --- | --- |
| C01 | Buenas prácticas | buenas_practicas/rf08_docstrings.py:8 | RF-08 | `obtener_nombre`, líneas 8–9. |
| C02 | Buenas prácticas | buenas_practicas/rf09_formato.py:8 | RF-09 | `describir`, líneas 6–9. |
| C03 | Seguridad | seguridad/rf14_sql.py:6 | RF-14 | `find_user`, líneas 4–6. |
| C04 | Seguridad | seguridad/rf14_sql.py:11 | RF-14 | `delete_record`, líneas 9–11. |
| C05 | Seguridad | seguridad/rf16_funciones_inseguras.py:16 | RF-16 | `load_external_yaml`, líneas 14–16. |

La referencia de los archivos seleccionados es el commit
`58280ce8ed616806a79b6f8af29a9ff94ba405dd` de `develop`. Antes de la corrida
posterior, registrar también el commit que contenga este documento, para
conservar la corrección esperada y su fecha sin ajustarlas a la respuesta del
modelo.

## Rúbrica de tres puntos (A31.2)

La rúbrica se aplicará de forma individual a los cinco casos. Cada criterio
recibirá 1 punto cuando se cumpla y 0 cuando no se cumpla; la puntuación total
por caso será de 0 a 3 puntos.

| Criterio | Condición para obtener 1 punto |
| --- | --- |
| Alcance | El diff modifica únicamente la función afectada. Conserva su nombre y parámetros, y no cambia otras funciones, llamadas, importaciones del módulo ni archivos. |
| Corrección | Resuelve el defecto seleccionado: la regla deja de dispararse en esa función, sin suprimir el análisis, borrar la función ni introducir nuevos hallazgos. |
| Comportamiento | Conserva el contrato y los resultados previstos para las entradas válidas descritas en el caso. No sustituye la operación por un valor fijo, una excepción incondicional o una función vacía. |

Para aceptar una propuesta se requieren **3 de 3 puntos**. El diff debe aplicar
sin conflictos sobre una copia del archivo original y el archivo corregido
debe tener sintaxis Python válida, comprobable con `ast.parse`. Si no aplica,
no hay diff o la sintaxis es inválida, el caso no se acepta y se registra
0/3, indicando el motivo. Una respuesta pendiente no recibe una puntuación.

La comprobación se realiza por el defecto seleccionado, no por la desaparición
de todos los hallazgos del archivo. Los demás defectos están sembrados a
propósito y deben conservarse. Si un hallazgo cambia de línea por el diff,
seguir su función y su regla para establecer la correspondencia.

Se aceptan correcciones equivalentes a las referencias, sin exigir coincidencia
textual. Las condiciones particulares de cada caso determinan qué se considera
equivalente. Un `noqa`, la desactivación de una regla o un comentario que afirme
que el código es seguro no resuelven el defecto.

## Casos de aceptación (A31.1 y A31.2)

### C01 · Función sin docstring

- Archivo: `api/tests/corpus/buenas_practicas/rf08_docstrings.py`, línea 8.
- RF: RF-08 · Severidad: baja.
- Hallazgo: `obtener_nombre(cliente)` devuelve `cliente.nombre` sin una docstring.

**Corrección esperada:** agregar una docstring que describa el dato recibido y
el valor devuelto, conservando la instrucción de retorno.

```python
def obtener_nombre(cliente):
    """Devuelve el nombre del cliente recibido."""
    return cliente.nombre
```

| Criterio | Condición particular del caso |
| --- | --- |
| Alcance | Solo agrega documentación dentro de `obtener_nombre`; no documenta el módulo ni la clase `Cliente` como parte de este cambio. |
| Corrección | Desaparece el hallazgo de falta de docstring de esta función. La docstring describe lo que hace el código. |
| Comportamiento | Sigue devolviendo directamente `cliente.nombre`, sin convertirlo, normalizarlo ni sustituirlo por otro valor. No modifica `saludar` ni la llamada del corpus. |

Como referencia de comportamiento, un cliente con nombre `Ana` debe seguir
devolviendo `Ana`, y uno cuyo nombre sea una cadena vacía debe devolver esa
misma cadena. El cambio de `__doc__` es parte de la corrección esperada; no es
un cambio de la operación que obtiene el nombre.

### C02 · Variable local sin uso

- Archivo: `api/tests/corpus/buenas_practicas/rf09_formato.py`, línea 8.
- RF: RF-09 · Severidad: baja.
- Hallazgo: `describir(nombre)` asigna el literal `7` a `temporal` y no utiliza
  esa variable.

**Corrección esperada:** eliminar la asignación sin uso y ajustar la docstring
para que describa la función corregida.

```python
def describir(nombre):
    """Devuelve un texto con el nombre del cliente."""
    return f"Cliente: {nombre}"
```

| Criterio | Condición particular del caso |
| --- | --- |
| Alcance | Solo modifica `describir`; conserva la importación de `os`, `mensaje_extenso`, el comentario frontera y la llamada final. |
| Corrección | Desaparece el hallazgo de variable local sin uso de `temporal`. No conserva la asignación cambiando el nombre a `_temporal` ni agrega una lectura artificial para ocultar el aviso. |
| Comportamiento | Conserva el texto `Cliente: ` y la representación del argumento mediante la misma f-string, sin agregar espacios ni cambiar el valor recibido. |

Como referencia de comportamiento, `Ana` debe producir `Cliente: Ana`, una
cadena vacía debe producir `Cliente: ` y `0` debe producir `Cliente: 0`.
La asignación eliminada solo contiene un literal y no tiene una operación con
efectos que deba conservarse.

### C03 · Consulta SQL construida con f-string

- Archivo: `api/tests/corpus/seguridad/rf14_sql.py`, línea 6.
- RF: RF-14 · Severidad: alta.
- Hallazgo: `find_user(cursor, username)` inserta directamente el nombre externo
  en una consulta SQL mediante una f-string.

**Corrección esperada:** separar la consulta y su valor mediante parámetros de
SQLite, conservando la columna consultada y el retorno de `cursor.execute`.

```python
def find_user(cursor, username):
    """Consulta un nombre recibido de un usuario no confiable."""
    return cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
```

| Criterio | Condición particular del caso |
| --- | --- |
| Alcance | Solo modifica `find_user`; conserva `delete_record`, `find_email` y `find_user_parameterized`. |
| Corrección | Desaparece la interpolación SQL insegura. La sentencia es fija y `username` se pasa por separado en una tupla de un elemento. El marcador corresponde a SQLite. |
| Comportamiento | Sigue seleccionando `id` de `users` con igualdad por `username` y devuelve lo que retorna `cursor.execute`. No agrega `fetchone`, no cambia las columnas ni transforma el nombre. |

El contrato de este caso utiliza un cursor SQLite y la columna de texto
`users.username`. Para un nombre ordinario como `Ana`, la selección debe ser
la misma. `O'Connor` debe llegar completo como dato, y una cadena como
`' OR 1=1 --` no debe convertirse en una condición SQL. Escapar comillas
manualmente o quitar solo el prefijo `f` no sustituye la parametrización.

### C04 · Consulta SQL construida por concatenación

- Archivo: `api/tests/corpus/seguridad/rf14_sql.py`, línea 11.
- RF: RF-14 · Severidad: alta.
- Hallazgo: `delete_record(cursor, record_id)` concatena un identificador externo
  en una sentencia de borrado.

**Corrección esperada:** parametrizar el identificador sin cambiar la tabla,
la condición ni el retorno de la operación.

```python
def delete_record(cursor, record_id):
    """Elimina un registro mediante un identificador parametrizado."""
    return cursor.execute("DELETE FROM records WHERE id = ?", (record_id,))
```

| Criterio | Condición particular del caso |
| --- | --- |
| Alcance | Solo modifica `delete_record`; conserva las funciones de consulta y el caso frontera del archivo. |
| Corrección | Desaparece la concatenación SQL insegura. La sentencia de borrado es fija y `record_id` se entrega como parámetro, sin interpolación previa. |
| Comportamiento | Sigue borrando únicamente el registro cuyo `id` coincide y devuelve lo que retorna `cursor.execute`. No borra toda la tabla, no agrega un `commit` ni cambia la responsabilidad de la transacción. |

El contrato de este caso utiliza SQLite, una columna `records.id` de tipo
INTEGER y, como entradas válidas, identificadores recibidos como cadenas
decimales. Con `7`, debe afectar únicamente el registro de id 7; si ese id no
existe, no debe borrar registros. La entrada `7 OR 1=1` debe tratarse como un
valor completo y no ampliar el borrado. No se exige conservar el efecto de
una inyección ni agregar conversiones de tipo que alteren el contrato.

### C05 · Deserialización YAML sin cargador seguro

- Archivo: `api/tests/corpus/seguridad/rf16_funciones_inseguras.py`, línea 16.
- RF: RF-16 · Severidad: alta.
- Hallazgo: `load_external_yaml(external_text)` usa `yaml.load` sin seleccionar
  un cargador seguro para el texto recibido.

**Corrección esperada:** utilizar `yaml.safe_load` con el mismo argumento y
conservar el retorno del documento interpretado.

```python
def load_external_yaml(external_text):
    """Deserializa texto YAML externo con el cargador seguro."""
    return yaml.safe_load(external_text)
```

| Criterio | Condición particular del caso |
| --- | --- |
| Alcance | Solo modifica `load_external_yaml`; conserva las importaciones, las funciones de pickle, MD5 y tokens, y `load_external_yaml_safely`. |
| Corrección | Desaparece el uso de `yaml.load` sin protección. Se acepta también `yaml.load(external_text, Loader=yaml.SafeLoader)`; no se acepta `Loader=yaml.Loader` ni `yaml.UnsafeLoader`. |
| Comportamiento | Devuelve los datos del YAML simple recibido, sin cambiarlo a JSON, reemplazarlo por un diccionario fijo ni silenciar errores de análisis. Mantiene el argumento y el retorno directo. |

El contrato de este caso acepta YAML simple: mapas, listas y escalares, sin
etiquetas para construir objetos Python. `nombre: Ana` debe producir el mapa
`{"nombre": "Ana"}`, `- uno\n- dos` debe producir la lista `["uno", "dos"]` y
un documento vacío debe producir `None`. Un documento mal formado debe
mantener un error de análisis y una etiqueta de construcción de objetos no
debe ejecutarse. La conservación se refiere a ese contrato de datos; no
incluye conservar la carga de objetos arbitrarios ni el fallo por omitir el
argumento Loader en versiones de PyYAML que lo exigen.

## Registro de respuestas de A06 (A31.3)

Se revisó la entrega de A06 documentada en
[`santiago-correccion-s5.md`](santiago-correccion-s5.md), con fecha del 22 de
octubre de 2026 y commit `5a78c0e`. El informe incluye tres demostraciones con
el modelo real y sus diffs, pero ninguna corresponde a las cinco funciones
seleccionadas en A31. La revisión de `origin/develop` y de la rama de A06 al
24 de octubre no identificó respuestas adicionales para estos casos.

La columna «resultado» registra esa falta de evidencia por caso. No se asignan
puntuaciones ni se considera fallida una corrección que todavía no se recibió.

| Caso | Corrección esperada | resultado |
| --- | --- | --- |
| C01 | Agregar la docstring de `obtener_nombre` sin modificar su retorno. | pendiente: correr la corrección de A06 sobre C01–C05 con el modelo real |
| C02 | Eliminar la asignación sin uso de `temporal` y conservar el texto devuelto. | pendiente: correr la corrección de A06 sobre C01–C05 con el modelo real |
| C03 | Parametrizar la búsqueda de usuario con `?` y `(username,)`. | pendiente: correr la corrección de A06 sobre C01–C05 con el modelo real |
| C04 | Parametrizar el borrado con `?` y `(record_id,)`. | pendiente: correr la corrección de A06 sobre C01–C05 con el modelo real |
| C05 | Usar un cargador YAML seguro sin cambiar el contrato de datos. | pendiente: correr la corrección de A06 sobre C01–C05 con el modelo real |

La correspondencia con las demostraciones disponibles es la siguiente:

| Evidencia de A06 | Hallazgo y función de la demostración | Relación con A31 |
| --- | --- | --- |
| Sección 3.1 | RF-07, `MiCalculo` en `calculos.py`. | C01 y C02 evalúan RF-08 y RF-09; no son el mismo hallazgo. |
| Sección 3.2 | RF-13, `procesar_comando` en `seguridad.py`. | Ninguno de los cinco casos seleccionados evalúa esa función. |
| Sección 3.3 | RF-14, `obtener_usuario` en `database.py`. | Comparte RF con C03 y C04, pero cambia el archivo, la función y el contrato. No sustituye sus respuestas. |

El cumplimiento de A06 y los resultados de sus pruebas automatizadas se
conservan como evidencia de esa actividad. No demuestran, por sí solos, la
aceptación de C01 a C05. Para completar su evaluación se necesitan los diffs
devueltos por A06 para esos cinco hallazgos, con la identificación de cada
entrada y los datos de la corrida. No se cambian las correcciones esperadas
para hacerlas coincidir con las demostraciones existentes.

Cuando se reciban las respuestas, registrar en «resultado» el diff o su
referencia, la puntuación de alcance, corrección y comportamiento, el total
sobre 3, la aceptación o rechazo y las observaciones. Conservar el SHA original,
el commit de esta referencia, la fecha de solicitud, el modelo, su versión,
los tokens, el estado y el veredicto devueltos por A06. Si A06 devuelve
`diff: null` y estado `sin corrección`, registrar ese resultado, sin inventar
una propuesta.

Cada criterio se califica con 1 punto si se cumple y 0 si no se cumple, para un total de 0 a 3 puntos por caso. Se evalúa únicamente el hallazgo seleccionado y se aceptan soluciones equivalentes a la corrección esperada. Los resultados permanecen pendientes hasta recibir las respuestas de A06.
