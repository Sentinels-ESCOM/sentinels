# Corpus de tiempos para RF-18 · SP8-A22

## Objetivo de la actividad

Este corpus proporciona el material necesario para que Sergio pueda medir y
comparar los tiempos de ejecución de los cinco patrones ineficientes de
RF-18 frente a sus versiones optimizadas (actividad A07).

Cada patrón incluye:

- Una función original que contiene el antipatrón.
- Una función optimizada que produce **exactamente el mismo resultado**.
- Una función `entrada()` con datos fijos y reproducibles.
- Pruebas automatizadas que verifican la equivalencia de comportamiento.

Las expectativas de rendimiento documentadas a continuación fueron escritas
**antes** de que Sergio realice las mediciones formales, para que sirvan como
hipótesis de trabajo y no como resultados experimentales.

---

## Descripción de los cinco patrones

### 1 · Concatenación en bucle — `f01_concatenacion_bucle.py`

**Antipatrón:** construir una cadena acumulando con `+=` dentro de un `for`.
Cada concatenación crea un nuevo objeto `str`, copiando toda la cadena
acumulada hasta ese punto. Para listas largas el coste crece como O(n²).

| Versión    | Función                  |
|------------|--------------------------|
| Original   | `construir_csv_lento`    |
| Optimizada | `construir_csv_rapido`   |

**Estrategia de optimización:** usar `str.join`, que recorre la lista una sola
vez y construye el resultado en un único paso de asignación de memoria.

---

### 2 · `range(len(x))` — `f02_range_len.py`

**Antipatrón:** iterar una lista con `for indice in range(len(lista))` para
acceder luego al elemento por `lista[indice]`. Es redundante cuando sólo se
necesita el par (índice, valor).

| Versión    | Función                        |
|------------|--------------------------------|
| Original   | `etiquetar_posiciones_lento`   |
| Optimizada | `etiquetar_posiciones_rapido`  |

**Estrategia de optimización:** usar `enumerate(lista, start=1)`, que entrega
directamente el par `(indice, valor)` sin calcular la longitud ni acceder por
posición.

---

### 3 · Búsqueda `in` sobre lista en bucle — `f03_in_lista_bucle.py`

**Antipatrón:** verificar `elemento in lista_permitidos` dentro de un bucle.
La pertenencia a una lista es O(n) por consulta; con m candidatos el coste
total es O(m·n).

| Versión    | Función                       |
|------------|-------------------------------|
| Original   | `filtrar_permitidos_lento`    |
| Optimizada | `filtrar_permitidos_rapido`   |

**Estrategia de optimización:** convertir la lista a `set` una sola vez (O(n))
y realizar las búsquedas en O(1) amortizado, bajando el coste total a O(m + n).

---

### 4 · `.append` en bucle — `f04_append_bucle.py`

**Antipatrón:** construir una lista resultado llamando a `.append(…)` en cada
iteración. Python resuelve el atributo `append` en cada vuelta del bucle,
añadiendo un overhead de llamada de función.

| Versión    | Función                        |
|------------|--------------------------------|
| Original   | `cuadrados_positivos_lento`    |
| Optimizada | `cuadrados_positivos_rapido`   |

**Estrategia de optimización:** reemplazar el bucle con una comprensión de
lista, que Python compila con el bytecode `LIST_APPEND` y optimiza de forma
especial, eliminando la búsqueda repetida del atributo.

---

### 5 · Bucles anidados — `f05_bucles_anidados.py`

**Antipatrón:** comparar cada elemento de la lista A con cada elemento de la
lista B mediante dos `for` anidados. El coste es O(|A|·|B|).

| Versión    | Función                   |
|------------|---------------------------|
| Original   | `valores_comunes_lento`   |
| Optimizada | `valores_comunes_rapido`  |

**Estrategia de optimización:** convertir la lista B a `set` y recorrer sólo
la lista A comprobando pertenencia en O(1), con coste total O(|A| + |B|).

---

## Entradas fijas y sus tamaños

Todas las entradas se generan con `random.Random(semilla)` para garantizar
reproducibilidad. No se usa `random` global ni entradas sin semilla.

| Archivo                   | Semilla | Descripción de la entrada                               | Tamaño aproximado              |
|---------------------------|---------|---------------------------------------------------------|-------------------------------|
| `f01_concatenacion_bucle` | 42      | Lista de 400 000 palabras cortas (3–8 caracteres)       | 400 000 cadenas               |
| `f02_range_len`           | 7       | Lista de 400 000 enteros entre 1 y 1 000                | 400 000 enteros               |
| `f03_in_lista_bucle`      | 99      | 60 000 candidatos; 500 valores permitidos               | 60 000 + 500 enteros          |
| `f04_append_bucle`        | 13      | Lista de 2 000 000 enteros entre −500 y 500             | 2 000 000 enteros             |
| `f05_bucles_anidados`     | 55      | Dos listas de 3 500 enteros entre 0 y 1 999             | 3 500 + 3 500 enteros         |

Los tamaños se eligieron para que la función original tarde entre 50 ms y
2 segundos en hardware convencional, de modo que las diferencias de tiempo
sean medibles pero la ejecución de las pruebas de equivalencia no sea lenta.

---

## Cómo ejecutar las pruebas

Las pruebas verifican equivalencia de resultados, **no** miden tiempos.

### Desde la carpeta `api/`

```bash
pytest tests/corpus/tiempos/test_equivalencia.py -v
```

> [!NOTE]
> El `pyproject.toml` del proyecto excluye `tests/corpus` del descubrimiento
> automático (`norecursedirs = ["corpus", …]`). Es necesario indicar la ruta
> explícita al archivo de pruebas, como se muestra arriba.

### Con Docker (igual que el resto del proyecto)

```bash
docker build -t sentinels-pytest api/docker/pytest
docker run --rm -v "$(pwd)/api:/app" -w /app sentinels-pytest \
    pytest tests/corpus/tiempos/test_equivalencia.py -v
```

---

## Expectativa previa sobre rendimiento

> [!IMPORTANT]
> Lo que sigue son **hipótesis fundamentadas**, no resultados medidos.
> Las mediciones formales corresponden a Sergio mediante la actividad A07.

| Patrón                         | Versión esperada como más rápida | Fundamento teórico                                              | Mejora estimada (orden de magnitud) |
|--------------------------------|----------------------------------|-----------------------------------------------------------------|-------------------------------------|
| Concatenación en bucle         | `construir_csv_rapido`           | `str.join` evita O(n²) copias intermedias                       | × 10 – × 100 para n = 400 000      |
| `range(len(x))`                | `etiquetar_posiciones_rapido`    | Elimina cálculo de longitud e indexación redundante             | Mejora modesta, × 1.1 – × 2        |
| Búsqueda `in` sobre lista      | `filtrar_permitidos_rapido`      | O(m·n) → O(m + n) por conversión a set                         | × 10 – × 50 para n = 500, m = 60 k |
| `.append` en bucle             | `cuadrados_positivos_rapido`     | Comprensión elimina la resolución de atributo en cada iteración | × 1.5 – × 3                        |
| Bucles anidados                | `valores_comunes_rapido`         | O(|A|·|B|) → O(|A| + |B|) por conversión a set                 | × 20 – × 100 para |A| = |B| = 3 500 |

La mejora esperada para los patrones que cambian de O(n²) u O(m·n) a O(n) o
O(m + n) es sustancialmente mayor que la de los patrones que sólo reducen
overhead de Python (`.append` y `range(len(x))`).

---

## Fecha de elaboración

12 de noviembre de 2026
