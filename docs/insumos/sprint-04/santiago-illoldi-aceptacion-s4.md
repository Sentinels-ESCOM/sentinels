# SP4-A05 · Pruebas de aceptación del motor

- **Actividad:** SP4-A05 · Pruebas de aceptación del motor (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 15 de octubre de 2026 · entrega: sábado 17-oct 20:00
- **Archivo:** `docs/insumos/sprint-04/santiago-illoldi-aceptacion-s4.md`
- **Fuente de los criterios:** `Sentinels_Sprint-02_Documento-BORRADOR.pdf`, sección 4.1.1: RF-07 a RF-12 (p. 5), RF-24 (p. 10) y RF-25 (p. 11); sección 4.2: RN-01 y RN-06 (p. 14). Los escenarios AC-S4-01 a 06 refinan las pruebas v0 PA-07 a PA-12 (sección 7.3, p. 31).
- **Lo usa:** SP4-A29 (ejecución el lunes 19-oct en la web desplegada) y la demo del martes 20-oct.

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A05.1 | Un escenario por RF-07 a RF-12, RF-24 (instrumento de cada hallazgo) y RF-25 (los conteos del tablero coinciden con la lista), con el criterio del documento citado | ✓ | Sección 3, AC-S4-01 a AC-S4-08 |
| A05.2 | Un escenario de RN-06 (el reporte dice qué reglas evaluó) y uno con un archivo de otro lenguaje (RN-01: se lista, no se analiza) | ✓ | Sección 4, AC-S4-09 y AC-S4-10 |
| A05.3 | Columna «resultado» vacía, lista para A29 | ✓ | Todas las tablas y la sección 5 |

**No incluye:** escenarios de seguridad (RF-13 a RF-17, Sprint 5); cambiar umbrales desde la web (RF-28, Sprint 9); medir el 90 % de detección sobre el corpus etiquetado, que mide Sergio en `vera-deteccion-v1.md` (SP4-A01.4) con el corpus de Mariana (SP4-A02).

**Alcance de los criterios.** Los criterios de RF-07 a RF-12 se expresan como porcentaje sobre el corpus etiquetado; esa medición es de SP4-A01.4. Estos escenarios comprueban desde la web lo que el criterio implica para un usuario: cada defecto sembrado aparece con su archivo, línea, RF, severidad e instrumento, y el archivo limpio no produce hallazgos (0 falsos positivos).

---

## 1 · El proyecto de aceptación

Se usa un proyecto propio, distinto del corpus de Mariana, para que la prueba sea independiente de los datos con los que se calibró el motor. Está en `proyecto_aceptacion_s4.zip` (contenido completo en el anexo A). Los archivos no hacen nada útil y no se ejecutan: solo se suben y se analizan como texto.

| Archivo | Qué contiene | Hallazgos esperados |
|---|---|---|
| `rf07_nombres.py` | `def CalcularTotalCompra` (l. 4) y `class cliente` (l. 9); caso frontera `__init__` (l. 12) | RF-07 en l. 4 y l. 9 |
| `rf08_docstrings.py` | Módulo sin docstring (l. 1), función `sin_documentar` sin docstring (l. 1), clase `SinDocumentar` sin docstring (l. 5); caso frontera `metodo` con docstring de una línea (l. 6) | RF-08 en l. 1 (módulo), l. 1 (función) y l. 5 |
| `rf09_formato.py` | `import math` sin usar (l. 3), variable `sin_usar` sin usar (l. 8), línea de 107 caracteres (l. 9) | RF-09 en l. 3, l. 8 y l. 9 |
| `rf10_complejidad.py` | Función `clasificar` (l. 4) con 5 `if` anidados (el quinto en l. 10) y complejidad ciclomática de 11 o más | RF-10 en `clasificar` |
| `rf11_muerto.py` | `nadie_me_llama` (l. 4) sin llamadas en el proyecto; bloque idéntico de 6 líneas en l. 11–16 y l. 21–26 | RF-11 en l. 4 y en el bloque duplicado |
| `rf12_errores.py` | `except:` sin tipo (l. 8) y `except Exception: pass` (l. 16); caso frontera `except ValueError:` (l. 24) | RF-12 en l. 8 y l. 16 |
| `limpio.py` | Sin defectos; llama a todas las funciones de los demás archivos | Ninguno |
| `utilidades.js` | Archivo de otro lenguaje (RN-01) | Ninguno; se lista como «no analizado» |

Comprobación previa (15-oct): con ruff 0.16.8 y las reglas que indica SP4-A01 (`--select N,D,E501,F401,F841`, línea de 99), el proyecto produce exactamente los 8 hallazgos de RF-07 a RF-09 de la tabla y ninguno en `limpio.py`. El zip pasa la validación de entrada (SP3-A04): 7 archivos `.py` analizables y `utilidades.js` como no analizable.

---

## 2 · Condiciones comunes para la ejecución (A29)

| Elemento | Valor |
|---|---|
| Web desplegada | https://sentinels-web-phi.vercel.app |
| API | https://sentinels-gaa7.onrender.com (`/health` debe responder antes de empezar) |
| Computadora | Distinta de la de quien programó el motor, los endpoints, el tablero o el detalle |
| Cuenta | Cuenta **A** de prueba (la misma de SP4-A30); ningún correo visible en capturas |
| Archivo | `proyecto_aceptacion_s4.zip`, subido solo desde la pestaña «Zip» |
| Captura | Una por escenario, con la barra de dirección visible: `AC-S4-xx.png` en `capturas-aceptacion-s4/` |
| Valores de «Resultado» | **Pasa** · **Falla** (qué se vio, exacto) · **No se pudo** (por qué) |

Pasos comunes (se hacen una vez, antes de AC-S4-01):

1. Entrar con la cuenta **A** y crear el proyecto `Aceptación S4` en `/proyectos` (SP4-A12).
2. En `/proyectos/[id]`, pestaña «Zip», subir `proyecto_aceptacion_s4.zip` y comprobar que la tabla de archivos lista los 8 archivos.
3. Abrir `/proyectos/[id]/analisis` (SP4-A04) y pulsar «Analizar»; esperar a que termine.
4. Tomar la captura general del tablero (`AC-S4-00.png`) con los conteos y la tabla visibles.

En todos los escenarios de RF-07 a RF-12 el resultado esperado incluye, además de lo indicado: **ningún renglón de la tabla corresponde a `limpio.py`** (0 falsos positivos en el archivo limpio).

---

## 3 · Escenarios por requerimiento funcional

### AC-S4-01 · Nombres que no siguen PEP 8

| Campo | Contenido |
|---|---|
| Id | AC-S4-01 |
| RF/RN | RF-07 · refina PA-07 |
| Criterio citado | «En el corpus de prueba detecta al menos el 90 % de los casos sembrados y 0 falsos positivos en el archivo limpio.» |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S4`.<br>2. En la tabla de hallazgos, localizar los renglones del archivo `rf07_nombres.py`.<br>3. Abrir el detalle del renglón de la línea 4. |
| Resultado esperado | Aparecen dos hallazgos RF-07 en `rf07_nombres.py`: línea 4 (`CalcularTotalCompra`, regla de origen ruff N802) y línea 9 (`cliente`, regla de origen ruff N801), los dos con severidad **baja** e instrumento ruff con su versión. No aparece hallazgo en la línea 12 (`__init__`, caso frontera). |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-01-a.jpeg](capturas-aceptacion-s4/AC-S4-01-a.jpeg)) |

### AC-S4-02 · Funciones, clases y módulos sin docstring

| Campo | Contenido |
|---|---|
| Id | AC-S4-02 |
| RF/RN | RF-08 · refina PA-08 |
| Criterio citado | RF-08: «Mismo criterio de corpus que RF-07.» → «En el corpus de prueba detecta al menos el 90 % de los casos sembrados y 0 falsos positivos en el archivo limpio.» |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S4`.<br>2. En la tabla de hallazgos, localizar los renglones del archivo `rf08_docstrings.py`. |
| Resultado esperado | Aparecen tres hallazgos RF-08 en `rf08_docstrings.py`: módulo sin docstring (línea 1, ruff D100), función `sin_documentar` (línea 1, ruff D103) y clase `SinDocumentar` (línea 5, ruff D101), con severidad **baja** e instrumento ruff. No aparece hallazgo en la línea 6 (`metodo`, que sí tiene docstring de una línea). |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-02-a.jpeg](capturas-aceptacion-s4/AC-S4-02-a.jpeg)) |

### AC-S4-03 · Formato, importaciones y variables sin usar

| Campo | Contenido |
|---|---|
| Id | AC-S4-03 |
| RF/RN | RF-09 · refina PA-09 |
| Criterio citado | RF-09: «Mismo criterio de corpus; el hallazgo indica la regla de la herramienta que lo originó.» |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S4`.<br>2. En la tabla de hallazgos, localizar los renglones del archivo `rf09_formato.py`.<br>3. Revisar la columna de regla de cada renglón. |
| Resultado esperado | Aparecen tres hallazgos RF-09 en `rf09_formato.py`: línea 3 (`import math` sin usar, ruff F401), línea 8 (`sin_usar`, ruff F841) y línea 9 (línea de 107 caracteres, ruff E501), con severidad **baja**. **Cada renglón muestra la regla de ruff que lo originó** (F401, F841, E501), como pide el criterio. |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-02-a.jpeg](capturas-aceptacion-s4/AC-S4-02-a.jpeg)) |

### AC-S4-04 · Complejidad excesiva

| Campo | Contenido |
|---|---|
| Id | AC-S4-04 |
| RF/RN | RF-10 · refina PA-10 |
| Criterio citado | RF-10: «Mismo criterio de corpus; el administrador puede cambiar los umbrales.» (Cambiar umbrales desde la web es de RF-28, Sprint 9: no se prueba aquí.) |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S4`.<br>2. En la tabla de hallazgos, localizar los renglones del archivo `rf10_complejidad.py`.<br>3. Abrir el detalle del hallazgo. |
| Resultado esperado | Aparece al menos un hallazgo RF-10 en `rf10_complejidad.py` sobre la función `clasificar` (línea 4, o línea 10 si el motor marca el `if` más profundo) por anidamiento de más de 4 niveles y/o complejidad ciclomática mayor a 10, con severidad **media** e instrumento «regla propia» con la versión del motor. El mensaje dice qué umbral se superó. |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-04-a.jpeg](capturas-aceptacion-s4/AC-S4-04-a.jpeg) · [AC-S4-04-b.jpeg](capturas-aceptacion-s4/AC-S4-04-b.jpeg)) |

### AC-S4-05 · Código muerto y duplicado

| Campo | Contenido |
|---|---|
| Id | AC-S4-05 |
| RF/RN | RF-11 · refina PA-11 |
| Criterio citado | RF-11: «Mismo criterio de corpus.» → «En el corpus de prueba detecta al menos el 90 % de los casos sembrados y 0 falsos positivos en el archivo limpio.» |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S4`.<br>2. En la tabla de hallazgos, localizar los renglones del archivo `rf11_muerto.py`. |
| Resultado esperado | Aparecen hallazgos RF-11 en `rf11_muerto.py`: la función `nadie_me_llama` (línea 4) como código muerto y el bloque duplicado de 6 líneas (líneas 11–16 y 21–26), con severidad **media** e instrumento «regla propia». No se marcan como muertas `resumen_a`, `resumen_b` ni `usar_resumenes`, que sí se llaman dentro del proyecto. |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-05-a.jpeg](capturas-aceptacion-s4/AC-S4-05-a.jpeg) · [AC-S4-05-b.jpeg](capturas-aceptacion-s4/AC-S4-05-b.jpeg) · [AC-S4-05-c.jpeg](capturas-aceptacion-s4/AC-S4-05-c.jpeg)) |

### AC-S4-06 · Manejo de errores deficiente

| Campo | Contenido |
|---|---|
| Id | AC-S4-06 |
| RF/RN | RF-12 · refina PA-12 |
| Criterio citado | RF-12: «Mismo criterio de corpus.» → «En el corpus de prueba detecta al menos el 90 % de los casos sembrados y 0 falsos positivos en el archivo limpio.» |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S4`.<br>2. En la tabla de hallazgos, localizar los renglones del archivo `rf12_errores.py`. |
| Resultado esperado | Aparecen dos hallazgos RF-12 en `rf12_errores.py`: línea 8 (`except:` sin tipo) y línea 16 (`except Exception: pass`), con severidad **media** e instrumento «regla propia». No aparece hallazgo en la línea 24 (`except ValueError:`, caso frontera). |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-06-a.jpeg](capturas-aceptacion-s4/AC-S4-06-a.jpeg) · [AC-S4-06-b.jpeg](capturas-aceptacion-s4/AC-S4-06-b.jpeg)) |

### AC-S4-07 · Instrumento y estado de cada hallazgo

| Campo | Contenido |
|---|---|
| Id | AC-S4-07 |
| RF/RN | RF-24 (RNF-03) |
| Criterio citado | RF-24: «Una prueba automática recorre todos los resultados del corpus: 0 elementos sin instrumento o sin estado, y 0 elementos [IA] marcados «validada» sin un resultado de RF-23 que lo respalde.» |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. En el tablero, revisar la columna de instrumento en todos los renglones.<br>2. Abrir el detalle (SP4-A11) del hallazgo RF-07 de `rf07_nombres.py:4`.<br>3. Abrir el detalle del hallazgo RF-12 de `rf12_errores.py:8`.<br>4. En uno de los dos, pulsar «Explicar con IA» (si la explicación está desplegada y hay aceptación vigente). |
| Resultado esperado | Paso 1: **ningún renglón sin instrumento**. Pasos 2 y 3: el detalle muestra archivo:línea, regla, RF, severidad, instrumento con versión (ruff 0.x.y en el primero; «regla propia» con la versión del motor en el segundo) y el estado «detectado por regla». Paso 4: la explicación aparece marcada **[IA]** con el nombre y la versión del modelo y el estado «sin validar»; en ningún caso aparece «validada» (RF-23 todavía no existe). Si la explicación no está desplegada, el paso 4 se anota como «No se pudo» sin afectar los pasos 1–3. |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-07-a.jpeg](capturas-aceptacion-s4/AC-S4-07-a.jpeg) · [AC-S4-07-b.jpeg](capturas-aceptacion-s4/AC-S4-07-b.jpeg)) |

### AC-S4-08 · Los conteos del tablero coinciden con la lista

| Campo | Contenido |
|---|---|
| Id | AC-S4-08 |
| RF/RN | RF-25 |
| Criterio citado | RF-25: «Los conteos del tablero coinciden con la lista de hallazgos.» |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Anotar el total de hallazgos y el conteo por severidad que muestra el tablero.<br>2. Contar los renglones de la tabla de hallazgos.<br>3. Anotar el conteo por regla (RF) y contar los renglones de cada RF.<br>4. Recargar la página y repetir los pasos 1 y 2. |
| Resultado esperado | Total del tablero = número de renglones. Suma del conteo por severidad = total; con este proyecto, solo hay **baja** (los 8 de RF-07 a RF-09) y **media** (RF-10 a RF-12). Cada número del conteo por regla = renglones de esa regla en la tabla (RF-07: 2, RF-08: 3, RF-09: 3; RF-10 a RF-12 según lo que muestre la tabla). Después de recargar, los números no cambian. |
| Resultado | Como se puede apreciar en la captura, se cuentan con Total del tablero = 15; Suma de conteo por severidad baja = 8; Suma de conteo por severidad media = 7; dando un Total de tablero de 15. (capturas [AC-S4-08-a.jpeg](capturas-aceptacion-s4/AC-S4-08-a.jpeg))  |

---

## 4 · Escenarios de reglas de negocio

### AC-S4-09 · El reporte declara las reglas evaluadas

| Campo | Contenido |
|---|---|
| Id | AC-S4-09 |
| RF/RN | RN-06 |
| Criterio citado | RN-06: «Cada reporte declara la lista de reglas evaluadas; lo que no está en la lista no se evaluó.» |
| Precondición | Común: proyecto `Aceptación S4` con `proyecto_aceptacion_s4.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. En el tablero, localizar la lista de reglas evaluadas (SP4-A04.3).<br>2. Comparar la lista con los RF que aparecen en la tabla de hallazgos. |
| Resultado esperado | La lista de reglas evaluadas se ve en el tablero e incluye RF-07 a RF-12. No incluye reglas de seguridad (RF-13 a RF-17) ni de optimización (RF-18), que no se evalúan este sprint. Todo RF que aparece en la tabla de hallazgos está en la lista. |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-09-a.jpeg](capturas-aceptacion-s4/AC-S4-09-a.jpeg) · [AC-S4-09-b.jpeg](capturas-aceptacion-s4/AC-S4-09-b.jpeg))|

### AC-S4-10 · Archivo de otro lenguaje

| Campo | Contenido |
|---|---|
| Id | AC-S4-10 |
| RF/RN | RN-01 |
| Criterio citado | RN-01: «Solo se analizan proyectos en Python. Los archivos de otros lenguajes se listan como «no analizados»; no se rechazan.» |
| Precondición | Común (pasos comunes 1 y 2). |
| Pasos | 1. En `/proyectos/[id]`, revisar la tabla de archivos después de subir el zip.<br>2. En el tablero, filtrar o buscar renglones del archivo `utilidades.js`. |
| Resultado esperado | Paso 1: el zip se acepta (no se rechaza por traer un `.js`) y `utilidades.js` aparece en la tabla de archivos como «no analizado». Paso 2: no hay ningún hallazgo de `utilidades.js`. |
| Resultado | El resultado es el mismo que el resultado esperado (capturas [AC-S4-10-a.jpeg](capturas-aceptacion-s4/AC-S4-10-a.jpeg) · [AC-S4-10-b.jpeg](capturas-aceptacion-s4/AC-S4-10-b.jpeg)) |

---

## 5 · Hoja de resultados para A29 (se llena el lunes 19-oct)

| Id | RF/RN | Escenario | Resultado | Captura | Si falla: qué se vio · a quién le toca |
|---|---|---|---|---|---|
| AC-S4-01 | RF-07 | Nombres PEP 8 | **Pasa** | (capturas [AC-S4-01-a.jpeg](capturas-aceptacion-s4/AC-S4-01-a.jpeg))  | |
| AC-S4-02 | RF-08 | Docstrings | **Pasa** | (capturas [AC-S4-02-a.jpeg](capturas-aceptacion-s4/AC-S4-02-a.jpeg)) | |
| AC-S4-03 | RF-09 | Formato e importaciones | **Pasa** | (capturas [AC-S4-02-a.jpeg](capturas-aceptacion-s4/AC-S4-02-a.jpeg)) | |
| AC-S4-04 | RF-10 | Complejidad | **Pasa** | (capturas [AC-S4-04-a.jpeg](capturas-aceptacion-s4/AC-S4-04-a.jpeg) · [AC-S4-04-b.jpeg](capturas-aceptacion-s4/AC-S4-04-b.jpeg)) | |
| AC-S4-05 | RF-11 | Código muerto y duplicado | **Pasa** | (capturas [AC-S4-05-a.jpeg](capturas-aceptacion-s4/AC-S4-05-a.jpeg) · [AC-S4-05-b.jpeg](capturas-aceptacion-s4/AC-S4-05-b.jpeg) · [AC-S4-05-c.jpeg](capturas-aceptacion-s4/AC-S4-05-c.jpeg)) | |
| AC-S4-06 | RF-12 | Manejo de errores | **Pasa** | (capturas [AC-S4-06-a.jpeg](capturas-aceptacion-s4/AC-S4-06-a.jpeg) · [AC-S4-06-b.jpeg](capturas-aceptacion-s4/AC-S4-06-b.jpeg)) | |
| AC-S4-07 | RF-24 | Instrumento y estado | **Pasa** | (capturas [AC-S4-07-a.jpeg](capturas-aceptacion-s4/AC-S4-07-a.jpeg) · [AC-S4-07-b.jpeg](capturas-aceptacion-s4/AC-S4-07-b.jpeg)) | |
| AC-S4-08 | RF-25 | Conteos = lista | **Pasa** | (capturas [AC-S4-08-a.jpeg](capturas-aceptacion-s4/AC-S4-08-a.jpeg)) | |
| AC-S4-09 | RN-06 | Reglas evaluadas | **Pasa** | (capturas [AC-S4-09-a.jpeg](capturas-aceptacion-s4/AC-S4-09-a.jpeg) · [AC-S4-09-b.jpeg](capturas-aceptacion-s4/AC-S4-09-b.jpeg)) | |
| AC-S4-10 | RN-01 | Archivo de otro lenguaje | **Pasa** | (capturas [AC-S4-10-a.jpeg](capturas-aceptacion-s4/AC-S4-10-a.jpeg) · [AC-S4-10-b.jpeg](capturas-aceptacion-s4/AC-S4-10-b.jpeg)) | |

**Resumen:** 10 de 10 pasan · 0 fallan · 0 no se pudieron.

---

## Anexo A · Contenido de `proyecto_aceptacion_s4.zip`

Los archivos se leen como texto; no se ejecutan. Si el zip no está a la mano, se puede rearmar copiando estos archivos en una carpeta y comprimiéndola.

### `rf07_nombres.py`

```python
"""Caso de aceptación de RF-07: nombres que no siguen PEP 8."""


def CalcularTotalCompra(precio):
    """Suma el impuesto al precio."""
    return precio * 1.16


class cliente:
    """Cliente de la tienda."""

    def __init__(self, nombre):
        """Guarda el nombre del cliente."""
        self.nombre = nombre


def usar_nombres():
    """Usa lo anterior para que no quede código sin llamar."""
    return CalcularTotalCompra(10), cliente("Ana")
```

### `rf08_docstrings.py`

```python
def sin_documentar(a, b):
    return a + b


class SinDocumentar:
    def metodo(self):
        """Regresa uno."""
        return 1


def usar_docstrings():
    """Usa lo anterior para que no quede código sin llamar."""
    return sin_documentar(1, 2), SinDocumentar().metodo()
```

### `rf09_formato.py`

```python
"""Caso de aceptación de RF-09: formato e importaciones sin usar."""

import math


def formato():
    """Tiene una variable sin usar y una línea de más de 99 caracteres."""
    sin_usar = 5
    mensaje = "Esta cadena hace que la línea mida más de noventa y nueve caracteres en total, a propósito."
    return mensaje
```

### `rf10_complejidad.py`

```python
"""Caso de aceptación de RF-10: anidamiento de más de 4 niveles y complejidad."""


def clasificar(a, b, c, d, e):
    """Clasifica cinco valores con condiciones anidadas."""
    if a > 0:
        if b > 0:
            if c > 0:
                if d > 0:
                    if e > 0:
                        return "todos"
    if a < 0 or b < 0:
        return "negativo"
    if c == 0 and d == 0:
        return "ceros"
    if e == 1:
        return "uno"
    if e == 2:
        return "dos"
    if e == 3:
        return "tres"
    return "otro"
```

### `rf11_muerto.py`

```python
"""Caso de aceptación de RF-11: función que nadie llama y bloque duplicado."""


def nadie_me_llama():
    """No se llama desde ningún archivo del proyecto."""
    return 42


def resumen_a(datos):
    """Primer bloque."""
    total = 0
    for valor in datos:
        if valor > 0:
            total += valor
    promedio = total / len(datos)
    return round(promedio, 2)


def resumen_b(datos):
    """Segundo bloque, idéntico al primero."""
    total = 0
    for valor in datos:
        if valor > 0:
            total += valor
    promedio = total / len(datos)
    return round(promedio, 2)


def usar_resumenes():
    """Llama a los dos resúmenes."""
    return resumen_a([1, 2]), resumen_b([3, 4])
```

### `rf12_errores.py`

```python
"""Caso de aceptación de RF-12: manejo de errores deficiente."""


def leer_numero(texto):
    """Convierte a entero con un except sin tipo."""
    try:
        return int(texto)
    except:
        return 0


def dividir(a, b):
    """Divide y oculta cualquier error."""
    try:
        return a / b
    except Exception:
        pass


def convertir(texto):
    """Caso frontera: except con tipo, no debe marcarse."""
    try:
        return float(texto)
    except ValueError:
        return 0.0


def usar_errores():
    """Usa lo anterior para que no quede código sin llamar."""
    return leer_numero("1"), dividir(1, 2), convertir("3")
```

### `limpio.py`

```python
"""Archivo limpio: no debe producir ningún hallazgo."""

from rf07_nombres import usar_nombres
from rf08_docstrings import usar_docstrings
from rf09_formato import formato
from rf10_complejidad import clasificar
from rf11_muerto import usar_resumenes
from rf12_errores import usar_errores

TASA_IVA = 0.16


def _precio_con_iva(precio):
    """Calcula el precio con IVA."""
    return precio * (1 + TASA_IVA)


def main():
    """Llama a todas las funciones del proyecto."""
    return (
        _precio_con_iva(100),
        usar_nombres(),
        usar_docstrings(),
        formato(),
        clasificar(1, 1, 1, 1, 1),
        usar_resumenes(),
        usar_errores(),
    )


if __name__ == "__main__":
    main()
```

### `utilidades.js`

```javascript
// Archivo de otro lenguaje (RN-01): se lista como «no analizado».
function sumar(a, b) {
  return a + b;
}
```
