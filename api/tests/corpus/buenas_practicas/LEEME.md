# SP4-A02 · Corpus de prueba etiquetado v1

Responsable: Mariana Flores López · Análisis y documentación.

Este corpus sirve para evaluar el motor de buenas prácticas. Contiene seis archivos Python con 18 defectos intencionales y un archivo limpio. No incluye seguridad de Sprint 5.
Los archivos son entradas de análisis estático: **no deben ejecutarse ni importarse**.
Las llamadas escritas en ellos permiten distinguir funciones usadas de código muerto.
Analizar estos siete archivos como un proyecto aislado, sin agregar los fuentes de
la aplicación.

## Inventario y etiquetas 

`etiquetas.json` es la lista de positivos esperados. 

| Archivo | RF | Líneas | Defectos sembrados |
| --- | --- | --- | --- |
| rf07_nombres.py | RF-07 | 3, 6, 18 | Constante `tasa` fuera de UPPER_CASE, clase `cliente` fuera de CapWords y función `CalcularTotal` fuera de snake_case. |
| rf08_docstrings.py | RF-08 | 1, 2, 8 | Módulo, clase `Cliente` y función `obtener_nombre` sin docstring. El comentario inicial no documenta el módulo. |
| rf09_formato.py | RF-09 | 3, 8, 14 | Importación `os` sin uso, variable local `temporal` sin uso y línea de 158 caracteres. |
| rf10_complejidad.py | RF-10 | 4, 15, 26 | Tres funciones con cinco niveles de `if`, que superan el máximo de cuatro. |
| rf11_codigo_muerto.py | RF-11 | 4, 9, 26 | Dos funciones nunca llamadas y un par de bloques idénticos de seis instrucciones (16–21 y 26–31). |
| rf12_errores.py | RF-12 | 8, 16, 24 | Un `except:` sin tipo y dos `except Exception:` cuyo único cuerpo es `pass`. |
| limpio.py | RF-07 a RF-12 | Ninguna | Control negativo completo; se esperan cero hallazgos. |

Para RF-10 esta versión prueba el umbral de anidamiento; no pretende cubrir
todos los tipos de complejidad (ciclomática > 10 y longitud > 50 líneas).
La constante de RF-07 es un valor de configuración fijo, usado sin reasignación.

## Casos frontera

Los negativos no se incluyen en `etiquetas.json` 
Esta tabla permite auditarlos por separado; cada excepción aplica a la RF indicada.

| RF | Archivo y línea | Motivo |
| --- | --- | --- |
| RF-07 | rf07_nombres.py:9 y :13 | `__init__` y `_privada` son nombres válidos; ambos tienen docstring y se usan. |
| RF-08 | rf08_docstrings.py:12 (docstring :13) | Una docstring de una línea sí documenta la función `saludar`. |
| RF-09 | rf09_formato.py:18 | Línea de exactamente 99 caracteres, permitida por el límite > 99. |
| RF-10 | rf10_complejidad.py:37 | Función con exactamente cuatro niveles de `if`, permitidos. |
| RF-11 | rf11_codigo_muerto.py:34 (llamada :39) | `frontera_llamada` tiene una llamada explícita y no es código muerto. |
| RF-12 | rf12_errores.py:32 | `except ValueError:` maneja un tipo específico con retorno explícito. |

## Cómo contar la detección

Se comparan **los defectos sembrados y anotados en `etiquetas.json`** con los
hallazgos que devuelve el motor. Hay 18 defectos esperados, tres por cada RF.
Los siguientes ejemplos explican el conteo; no son resultados de una corrida.

### 1. Conservar la referencia antes de analizar

El corpus y las etiquetas deben quedar en un commit antes de la primera corrida
del motor, para conservar los archivos y sus números de línea. Registrar el
commit de las etiquetas y la fecha y hora de la primera corrida del motor, para
comprobar que las etiquetas se guardaron antes de ejecutarlo.

El identificador del commit y sus fechas se pueden consultar con:

```text
git log -1 --format="%H %aI %cI %s" -- api/tests/corpus/buenas_practicas/etiquetas.json
```

Al analizar, usar los umbrales del requisito: líneas de más de 99 caracteres y
anidamiento de más de cuatro niveles. La configuración general de Ruff usa 100;
para evaluar este corpus, el motor debe aplicar 99 y permitir analizar esta
carpeta, que está excluida de la revisión habitual de la API.

### 2. Revisar cada etiqueta contra los hallazgos

Por ejemplo, esta etiqueta indica un defecto de nomenclatura:

```json
{ "archivo": "rf07_nombres.py", "linea": 18, "rf": "RF-07" }
```

El motor debe señalar que `CalcularTotal`, declarada en esa línea, tiene un
nombre incorrecto para una función. Encontrar otro problema en el mismo archivo
no significa haber detectado este defecto.

La correspondencia se revisa por **archivo, línea y RF**, comprobando que se
trate del mismo defecto. Las líneas se cuentan desde 1. Para funciones y clases
se usa la declaración; para manejadores de errores, el encabezado de `except`;
para líneas largas, la propia línea; y para el módulo sin docstring, la línea 1.
En RF-10 se usa la declaración de la función con anidamiento excesivo. Si el
motor entrega un rango, este debe contener la línea etiquetada y describir el
mismo defecto.

### 3. Clasificar y contar una sola vez cada defecto

| Resultado | Qué significa | Ejemplo |
| --- | --- | --- |
| Verdadero positivo (VP) | El motor encontró un defecto etiquetado. | Reporta el nombre incorrecto de `CalcularTotal` en la línea 18. |
| Falso negativo (FN) | El defecto está etiquetado, pero el motor no lo encontró. | No reporta el nombre incorrecto de `CalcularTotal`. |
| Falso positivo (FP) | El motor señaló un problema que, tras revisarlo, no existe. | Marca como demasiado larga la línea frontera de 99 caracteres. |

Si dos herramientas reportan el mismo defecto, cuenta como **un solo VP**.
Cada etiqueta puede aportar como máximo un VP. Al terminar, `VP + FN` debe ser 18.

En RF-11, los bloques de las líneas 16–21 y 26–31 forman **un solo caso de
duplicación**. Su etiqueta está en la línea 26, inicio del segundo bloque.
También corresponde a esa etiqueta un hallazgo que identifica explícitamente
ambos bloques. No se cuenta cada línea repetida ni cada bloque como un defecto
adicional. Conservar la salida original y anotar qué hallazgo corresponde a
cada etiqueta si fue necesario adaptar las ubicaciones reportadas.

Un hallazgo sin etiqueta requiere revisión: podría ser una falsa alarma o un
defecto accidental del corpus. Si es un defecto real no previsto, registrarlo
aparte; no sumarlo a los 18 ni cambiar las etiquetas de v1 para ajustarlas a lo
que encontró el motor.

### 4. Calcular el porcentaje global

```text
Detección = (defectos etiquetados encontrados / defectos etiquetados totales) × 100
Detección = (VP / 18) × 100
```

Por ejemplo, si encuentra 17 defectos y omite uno:

```text
VP = 17; FN = 1
Detección = (17 / 18) × 100 = 94.44 %
```

Ese resultado cumple la meta global de al menos 90 %. Si encuentra 16, obtiene
88.89 % y no cumple. Con este corpus se necesitan **al menos 17 de 18 defectos
detectados** para alcanzar el mínimo global.

### 5. Revisar el archivo limpio y los casos frontera

En `limpio.py` se esperan **cero hallazgos**. Cualquier hallazgo en ese archivo
incumple el control negativo y debe revisarse.

Los casos frontera de la tabla anterior también deben respetarse: por ejemplo,
la línea de exactamente 99 caracteres y el `except ValueError:` son válidos
para las RF indicadas. Si el motor los marca por esas reglas, se registra un FP.

Estos casos válidos **no se suman a los 18 defectos ni al numerador de la
detección**. Se usan para comprobar que el motor no inventa errores. El
porcentaje y los falsos positivos se revisan por separado: encontrar los 18
defectos no compensa reportar un error en el archivo limpio.

### 6. Registrar el desglose por RF

Además del resultado global, calcular `detección por RF = (VP de esa RF / 3) × 100`.
Por ejemplo, encontrar tres de tres da 100 %; encontrar dos de tres da 66.67 %.
Este desglose permite identificar qué regla necesita mejorar.

Aquí se usa ≥ 90 % global como criterio de conteo de A02. La exigencia adicional
de ≥ 90 % por cada RF queda por confirmar con el equipo, porque «mismo criterio
de corpus» no aclara expresamente ese alcance. Con tres casos por RF, esa
exigencia individual requeriría tres de tres en todas las RF, es decir, 18 de 18.

Tabla sugerida para la evidencia posterior (sin resultados anticipados):

| RF | Esperados | VP | FN | Detección | FP frontera |
| --- | --- | --- | --- | --- | --- |
| RF-07 | 3 | Pendiente | Pendiente | Pendiente | Pendiente |
| RF-08 | 3 | Pendiente | Pendiente | Pendiente | Pendiente |
| RF-09 | 3 | Pendiente | Pendiente | Pendiente | Pendiente |
| RF-10 | 3 | Pendiente | Pendiente | Pendiente | Pendiente |
| RF-11 | 3 | Pendiente | Pendiente | Pendiente | Pendiente |
| RF-12 | 3 | Pendiente | Pendiente | Pendiente | Pendiente |

Registrar por separado el total de hallazgos en `limpio.py` (esperado: 0).
Si se corrige o amplía el corpus después de analizarlo, crear una nueva versión
y conservar el SHA, las etiquetas y los resultados de v1.

