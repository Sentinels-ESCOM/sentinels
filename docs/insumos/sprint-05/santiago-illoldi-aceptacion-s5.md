# SP5-A16 · Pruebas de aceptación del motor de seguridad y del tablero por tipo

- **Actividad:** SP5-A16 · Aceptación del motor de seguridad y del tablero por tipo (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 21 de octubre de 2026 · entrega: sábado 24-oct 20:00
- **Archivo:** `docs/insumos/sprint-05/santiago-illoldi-aceptacion-s5.md`
- **Fuente de los criterios:** `Sentinels_Sprint-02_Documento-BORRADOR.pdf`, sección 4.1.1: RF-04 (p. 4), RF-13 a RF-16 (p. 6) y RF-25 (p. 11); sección 4.2: RN-02 (p. 14). Indicaciones de la profesora del 20 de octubre (guía del Sprint 5, sección 1.1). Los escenarios AC-S5-01 a 05 refinan las pruebas v0 PA-13 a PA-16 (sección 7.3, p. 31).
- **Lo usa:** SP5-A29 (ejecución el lunes 26-oct en la web desplegada) y la demo del martes 27-oct.

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A16.1 | Un escenario por RF-13 a RF-16 (con el criterio citado) y uno de RF-15 que comprueba que el secreto no se ve completo | ✓ | Sección 3, AC-S5-01 a AC-S5-05 |
| A16.2 | Un escenario de RF-25 (los conteos por tipo coinciden con la lista) y uno de GitHub con cuenta (repositorio privado autorizado) | ✓ | Sección 4, AC-S5-06 y AC-S5-07 |
| A16.3 | Columna «resultado» vacía, lista para A29 | ✓ | Todas las tablas y la sección 5 |

**No incluye:** escenarios de la corrección propuesta (SP5-A31, Mariana); dependencias vulnerables (RF-17, fuera del Sprint 5); medir el 90 % de detección sobre el corpus etiquetado, que mide Sergio en `vera-seguridad-s5.md` (SP5-A01.5) con el corpus de Mariana (SP5-A04).

**Alcance de los criterios.** Los criterios de RF-13 a RF-16 se expresan como porcentaje sobre el corpus etiquetado; esa medición es de SP5-A01.5. Estos escenarios comprueban desde la web lo que el criterio implica para un usuario: cada defecto sembrado aparece con su archivo, línea, RF, tipo «Seguridad», severidad (crítica o alta, RN-02) e instrumento; los casos frontera no se marcan, y el archivo limpio no produce hallazgos (0 falsos positivos).

**Seguridad de la prueba.** El código del proyecto de aceptación es peligroso a propósito (`eval(input())`, `os.system`, `pickle.loads`): **se sube y se analiza como texto, nunca se ejecuta** (guía del Sprint 5, sección 8.1). Los secretos son inventados, con formato real; ninguno es una llave verdadera (sección 8.2).

---

## 1 · El proyecto de aceptación

Se usa un proyecto propio, distinto del corpus de Mariana, para que la prueba sea independiente de los datos con los que se calibró el motor. Está en `proyecto_aceptacion_s5.zip` (contenido completo en el anexo A).

| Archivo | Qué contiene | Hallazgos de seguridad esperados |
|---|---|---|
| `rf13_inyeccion.py` | `eval(input())` (l. 10), `os.system` con un parámetro (l. 15), `subprocess.run(sys.argv[1], shell=True)` (l. 20); caso frontera `eval("1 + 1")` (l. 25) | RF-13 en l. 10, 15 y 20 |
| `rf14_sql.py` | `execute` con consulta armada con `+` (l. 6), con f-string (l. 11) y con `%` (l. 16); caso frontera `execute(sql, (nombre,))` (l. 21) | RF-14 en l. 6, 11 y 16 |
| `rf15_secretos.py` | Token `ghp_…` (l. 5), llave `AKIA…` (l. 6), `password = "…"` (l. 7) y una clave de aspecto aleatorio (l. 8, entropía); casos frontera `os.environ.get(...)` (l. 10) y una cadena larga que no es secreto (l. 11) | RF-15 en l. 5, 6, 7 y 8 |
| `rf16_inseguro.py` | `pickle.loads` sobre datos recibidos (l. 13), `yaml.load` sin Loader (l. 18), `hashlib.md5` para contraseña (l. 23), `random` para un token (l. 28); caso frontera `yaml.safe_load` (l. 33) | RF-16 en l. 13, 18, 23 y 28 |
| `limpio.py` | Sin defectos; usa `secrets.token_hex` y llama a todas las funciones de los demás archivos | Ninguno |

Comprobación previa (21-oct): con ruff 0.16.8 y las reglas de buenas prácticas de SP4-A01 (`--select N,D,E501,F401,F841`, línea de 99), el proyecto no produce **ningún** hallazgo de buenas prácticas, así que todo lo que aparezca en el tablero debe ser de tipo «Seguridad». Las reglas de seguridad genéricas de ruff (`--select S`) marcan también el caso frontera `eval("1 + 1")`: por eso la regla de «viene del usuario» tiene que ser propia (SP5-A01). El zip pasa la validación de entrada (SP3-A04): 5 archivos `.py` analizables.

---

## 2 · Condiciones comunes para la ejecución (A29)

| Elemento | Valor |
|---|---|
| Web desplegada | https://sentinels-web-phi.vercel.app |
| API | https://sentinels-gaa7.onrender.com (`/health` debe responder antes de empezar) |
| Computadora | Distinta de la de quien programó el motor de seguridad, el tablero o la conexión con GitHub |
| Cuenta | Cuenta **A** de prueba; ningún correo visible en capturas |
| Archivo | `proyecto_aceptacion_s5.zip`, subido solo desde la pestaña «Zip»; nunca se descomprime ni se ejecuta su contenido |
| GitHub (AC-S5-07) | Cuenta de GitHub de prueba y el repositorio privado de prueba del equipo (SP5-A10.5); nunca un repositorio personal |
| Captura | Una por escenario, con la barra de dirección visible, tomada **antes** de escribir el resultado: `AC-S5-xx.jpeg` en `capturas-aceptacion-s5/` |
| Valores de «Resultado» | **Pasa** · **Falla** (qué se vio, exacto) · **No se pudo** (por qué) |

Pasos comunes (se hacen una vez, antes de AC-S5-01):

1. Entrar con la cuenta **A** y crear el proyecto `Aceptación S5` en `/proyectos`.
2. En `/proyectos/[id]`, pestaña «Zip», subir `proyecto_aceptacion_s5.zip` y comprobar que la tabla de archivos lista los 5 archivos.
3. Abrir `/proyectos/[id]/analisis` y pulsar «Analizar»; esperar a que termine.
4. Tomar la captura general del tablero (`AC-S5-00.jpeg`) con los conteos por tipo y la tabla visibles.

En todos los escenarios de RF-13 a RF-16 el resultado esperado incluye, además de lo indicado: **ningún renglón de la tabla corresponde a `limpio.py`** (0 falsos positivos en el archivo limpio) y cada hallazgo de seguridad tiene severidad **crítica o alta** (RN-02).

---

## 3 · Escenarios por requerimiento funcional

### AC-S5-01 · Inyección de código

| Campo | Contenido |
|---|---|
| Id | AC-S5-01 |
| RF/RN | RF-13 · refina PA-13 |
| Criterio citado | RF-13: «En el corpus detecta al menos el 90 % de los casos sembrados; distingue eval sobre un valor fijo (severidad baja) de eval sobre input() (severidad crítica).» |
| Precondición | Común: proyecto `Aceptación S5` con `proyecto_aceptacion_s5.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S5`.<br>2. Filtrar el tablero por el tipo «Seguridad».<br>3. Localizar los renglones del archivo `rf13_inyeccion.py`.<br>4. Abrir el detalle del renglón de la línea 10. |
| Resultado esperado | Aparecen tres hallazgos RF-13 de tipo «Seguridad» en `rf13_inyeccion.py`: línea 10 (`eval(input())`) con severidad **crítica**, línea 15 (`os.system` con un parámetro) y línea 20 (`subprocess.run(..., shell=True)` con `sys.argv`), cada uno con su regla de origen e instrumento con versión. La línea 25 (`eval("1 + 1")`) **no aparece como crítica**: según SP5-A01.2 no se marca; según el criterio de RF-13 podría aparecer con severidad baja. Cualquiera de las dos cumple; aparecer como crítica o alta es **Falla**. |
| Resultado | |

### AC-S5-02 · Inyección SQL

| Campo | Contenido |
|---|---|
| Id | AC-S5-02 |
| RF/RN | RF-14 · refina PA-14 |
| Criterio citado | RF-14: «Mismo criterio de corpus que RF-13.» → «En el corpus detecta al menos el 90 % de los casos sembrados» |
| Precondición | Común: proyecto `Aceptación S5` con `proyecto_aceptacion_s5.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S5`.<br>2. Filtrar el tablero por el tipo «Seguridad».<br>3. Localizar los renglones del archivo `rf14_sql.py`. |
| Resultado esperado | Aparecen tres hallazgos RF-14 de tipo «Seguridad» en `rf14_sql.py`: línea 6 (consulta armada con `+`), línea 11 (con f-string) y línea 16 (con `%`), con severidad crítica o alta. No aparece hallazgo en la línea 21 (`execute` con parámetros, caso frontera). |
| Resultado | |

### AC-S5-03 · Secretos escritos en el código

| Campo | Contenido |
|---|---|
| Id | AC-S5-03 |
| RF/RN | RF-15 · refina PA-15 |
| Criterio citado | RF-15: «Mismo criterio de corpus; el reporte muestra el secreto enmascarado, nunca completo.» |
| Precondición | Común: proyecto `Aceptación S5` con `proyecto_aceptacion_s5.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S5`.<br>2. Filtrar el tablero por el tipo «Seguridad».<br>3. Localizar los renglones del archivo `rf15_secretos.py`. |
| Resultado esperado | Aparecen cuatro hallazgos RF-15 de tipo «Seguridad» en `rf15_secretos.py`: línea 5 (token `ghp_…`, por patrón), línea 6 (llave `AKIA…`, por patrón), línea 7 (`password = "…"`, por patrón) y línea 8 (clave de aspecto aleatorio, por entropía), con severidad crítica o alta. No aparecen hallazgos en la línea 10 (`os.environ.get(...)`) ni en la línea 11 (cadena larga que no es secreto). |
| Resultado | |

### AC-S5-04 · El secreto nunca se ve completo

| Campo | Contenido |
|---|---|
| Id | AC-S5-04 |
| RF/RN | RF-15 (RN-10) |
| Criterio citado | RF-15: «… el reporte muestra el secreto enmascarado, nunca completo.» |
| Precondición | Común: proyecto `Aceptación S5` con `proyecto_aceptacion_s5.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. En el tablero, revisar el mensaje de los cuatro hallazgos RF-15 de `rf15_secretos.py`.<br>2. Abrir el detalle del hallazgo de la línea 5.<br>3. En la página del tablero y en la del detalle, buscar con Ctrl+F cada valor completo: `SentinelsPruebaFalsa0000000000000000`, `EJEMPLOFALSO1234`, `Contrasena-de-prueba-123` y `x9Fq2LmZ7vTr4KpW8sYb3NcD6hJ1gQe5Ru0Va`. |
| Resultado esperado | Pasos 1 y 2: cada secreto aparece enmascarado (por ejemplo `ghp_****…00`), con a lo más unos pocos caracteres visibles. Paso 3: la búsqueda de cada valor completo da **0 coincidencias** en las dos páginas. Si algún valor completo aparece en cualquier parte de la página, es **Falla**. |
| Resultado | |

### AC-S5-05 · Deserialización y funciones inseguras

| Campo | Contenido |
|---|---|
| Id | AC-S5-05 |
| RF/RN | RF-16 · refina PA-16 |
| Criterio citado | RF-16: «Mismo criterio de corpus; el hallazgo indica la regla de la herramienta que lo originó.» |
| Precondición | Común: proyecto `Aceptación S5` con `proyecto_aceptacion_s5.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Abrir `/proyectos/[id]/analisis` del proyecto `Aceptación S5`.<br>2. Filtrar el tablero por el tipo «Seguridad».<br>3. Localizar los renglones del archivo `rf16_inseguro.py`.<br>4. Revisar la columna de regla de cada renglón. |
| Resultado esperado | Aparecen cuatro hallazgos RF-16 de tipo «Seguridad» en `rf16_inseguro.py`: línea 13 (`pickle.loads` sobre datos recibidos), línea 18 (`yaml.load` sin Loader), línea 23 (`hashlib.md5` para contraseña) y línea 28 (`random` para un token), con severidad crítica o alta. **Cada renglón muestra la regla que lo originó**, como pide el criterio. No aparece hallazgo en la línea 33 (`yaml.safe_load`). |
| Resultado | |

---

## 4 · Escenarios del tablero por tipo y de GitHub con cuenta

### AC-S5-06 · Los conteos por tipo coinciden con la lista

| Campo | Contenido |
|---|---|
| Id | AC-S5-06 |
| RF/RN | RF-25 · indicación del 20-oct |
| Criterio citado | RF-25: «Los conteos del tablero coinciden con la lista de hallazgos.» Indicación de la profesora (20-oct): «no está enfocado en qué tipo de problemática está… nos falta explotar la información que ya tienen». |
| Precondición | Común: proyecto `Aceptación S5` con `proyecto_aceptacion_s5.zip` cargado y analizado (pasos comunes 1–4). |
| Pasos | 1. Sin filtro, anotar el total del tablero, el conteo por tipo (Buenas prácticas · Seguridad) y el conteo por RF con su nombre.<br>2. Contar los renglones de la lista y revisar que cada uno muestra su tipo y su mensaje.<br>3. Filtrar por «Seguridad» y contar los renglones.<br>4. Filtrar por «Buenas prácticas» y contar los renglones. |
| Resultado esperado | Paso 1: el total es igual a la suma de los tipos y a la suma de los RF; cada RF aparece con su nombre. Paso 2: total = renglones de la lista; cada renglón muestra tipo y mensaje. Paso 3: con este proyecto, **Seguridad = 14** (RF-13: 3, RF-14: 3, RF-15: 4, RF-16: 4) y los renglones filtrados son 14. Paso 4: **Buenas prácticas = 0** y la lista filtrada queda vacía. Si los números esperados de RF-13 a RF-16 no coinciden por un hallazgo faltante o extra, se anota aquí y en el escenario de su RF. |
| Resultado | |

### AC-S5-07 · GitHub con cuenta: repositorio privado autorizado

| Campo | Contenido |
|---|---|
| Id | AC-S5-07 |
| RF/RN | RF-04 · indicación del 20-oct (SP5-A10, SP5-A11) |
| Criterio citado | RF-04: «La URL de un repositorio público se descarga y se listan sus .py; una URL privada o inválida devuelve un error sin detener el sistema.» Indicación de la profesora (20-oct): «que yo me pueda loguear con mi usuario y vea mis proyectos… que solo usted le dé acceso a los repositorios». (El documento del Sprint 2 limita RF-04 a repositorios públicos; la indicación del 20-oct lo amplía a privados autorizados.) |
| Precondición | Cuenta **A** con un proyecto nuevo `Prueba GitHub S5`. Cuenta de GitHub de prueba con acceso al repositorio privado de prueba del equipo y al menos a otro repositorio que **no** se autoriza. |
| Pasos | 1. En `/proyectos/[id]`, pestaña «GitHub», pulsar «Conectar GitHub».<br>2. En GitHub, autorizar **solo** el repositorio privado de prueba del equipo.<br>3. De regreso en la web, revisar la lista de repositorios.<br>4. Pulsar «Cargar» sobre el repositorio privado de prueba.<br>5. Revisar la tabla de archivos.<br>6. Buscar con Ctrl+F en la página un fragmento de token (`ghu_`, `gho_` o `ghs_`). |
| Resultado esperado | Paso 3: la lista muestra **solo** el repositorio autorizado, marcado como privado; el repositorio no autorizado no aparece. Pasos 4 y 5: se cargan los archivos del repositorio con su conteo de líneas, sin error. Paso 6: 0 coincidencias (el token nunca llega a la web). Si GitHub no está conectado, la web ofrece «Conectar GitHub» con un mensaje en español, no una lista vieja. |
| Resultado | |

---

## 5 · Hoja de resultados para A29 (se llena el lunes 26-oct)

| Id | RF/RN | Escenario | Resultado | Captura | Si falla: qué se vio · a quién le toca |
|---|---|---|---|---|---|
| AC-S5-01 | RF-13 | Inyección de código | | | |
| AC-S5-02 | RF-14 | Inyección SQL | | | |
| AC-S5-03 | RF-15 | Secretos | | | |
| AC-S5-04 | RF-15 | Secreto enmascarado | | | |
| AC-S5-05 | RF-16 | Deserialización y funciones inseguras | | | |
| AC-S5-06 | RF-25 | Conteos por tipo = lista | | | |
| AC-S5-07 | RF-04 | GitHub con cuenta | | | |

**Resumen:** __ de 7 pasan · __ fallan · __ no se pudieron.

---

## Anexo A · Contenido de `proyecto_aceptacion_s5.zip`

Los archivos se leen como texto; **no se ejecutan**. Los secretos son inventados. Si el zip no está a la mano, se puede rearmar copiando estos archivos en una carpeta y comprimiéndola.

### `rf13_inyeccion.py`

```python
"""Caso de aceptación de RF-13: inyección de código con datos del usuario."""

import os
import subprocess
import sys


def calcular_expresion():
    """Evalúa lo que escribe el usuario."""
    return eval(input("Expresión: "))


def listar_carpeta(carpeta):
    """Lista una carpeta que llega como parámetro."""
    return os.system("ls " + carpeta)


def ejecutar_argumento():
    """Ejecuta el primer argumento de la línea de comandos."""
    return subprocess.run(sys.argv[1], shell=True, check=False)


def suma_fija():
    """Caso frontera: eval sobre un valor fijo."""
    return eval("1 + 1")


def usar_inyeccion():
    """Usa lo anterior para que no quede código sin llamar."""
    return calcular_expresion(), listar_carpeta("."), ejecutar_argumento(), suma_fija()
```

### `rf14_sql.py`

```python
"""Caso de aceptación de RF-14: consultas SQL armadas con texto."""


def buscar_por_nombre(cursor, nombre):
    """Arma la consulta concatenando."""
    cursor.execute("SELECT * FROM clientes WHERE nombre = '" + nombre + "'")


def buscar_por_id(cursor, cliente_id):
    """Arma la consulta con f-string."""
    cursor.execute(f"SELECT * FROM clientes WHERE id = {cliente_id}")


def buscar_por_ciudad(cursor, ciudad):
    """Arma la consulta con el operador %."""
    cursor.execute("SELECT * FROM clientes WHERE ciudad = '%s'" % ciudad)


def buscar_seguro(cursor, nombre):
    """Caso frontera: consulta con parámetros."""
    cursor.execute("SELECT * FROM clientes WHERE nombre = %s", (nombre,))


def usar_sql(cursor):
    """Usa lo anterior para que no quede código sin llamar."""
    buscar_por_nombre(cursor, "Ana")
    buscar_por_id(cursor, 1)
    buscar_por_ciudad(cursor, "CDMX")
    buscar_seguro(cursor, "Ana")
```

### `rf15_secretos.py`

```python
"""Caso de aceptación de RF-15: secretos escritos en el código (todos falsos)."""

import os

GITHUB_TOKEN = "ghp_SentinelsPruebaFalsa0000000000000000"
AWS_ACCESS_KEY_ID = "AKIAEJEMPLOFALSO1234"
password = "Contrasena-de-prueba-123"
CLAVE_SERVICIO = "x9Fq2LmZ7vTr4KpW8sYb3NcD6hJ1gQe5Ru0Va"

DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
DESCRIPCION = "Este texto es largo pero no es ningún secreto, solo describe el módulo de pruebas."


def credenciales():
    """Regresa las credenciales para que no quede código sin usar."""
    return GITHUB_TOKEN, AWS_ACCESS_KEY_ID, password, CLAVE_SERVICIO, DB_PASSWORD, DESCRIPCION
```

### `rf16_inseguro.py`

```python
"""Caso de aceptación de RF-16: deserialización y funciones inseguras."""

import hashlib
import pickle
import random
import string

import yaml


def cargar_sesion(datos_recibidos):
    """Deserializa con pickle datos que llegan de afuera."""
    return pickle.loads(datos_recibidos)


def leer_configuracion(texto):
    """Lee YAML sin indicar Loader."""
    return yaml.load(texto)


def guardar_contrasena(password):
    """Guarda la contraseña con md5."""
    return hashlib.md5(password.encode()).hexdigest()


def generar_token():
    """Genera un token con random."""
    return "".join(random.choice(string.ascii_letters) for _ in range(32))


def leer_configuracion_segura(texto):
    """Caso frontera: yaml.safe_load no debe marcarse."""
    return yaml.safe_load(texto)


def usar_inseguro():
    """Usa lo anterior para que no quede código sin llamar."""
    return (
        cargar_sesion(b""),
        leer_configuracion("a: 1"),
        guardar_contrasena("x"),
        generar_token(),
        leer_configuracion_segura("a: 1"),
    )
```

### `limpio.py`

```python
"""Archivo limpio: no debe producir ningún hallazgo."""

import secrets

from rf13_inyeccion import usar_inyeccion
from rf14_sql import usar_sql
from rf15_secretos import credenciales
from rf16_inseguro import usar_inseguro


def token_seguro():
    """Genera un token con el módulo secrets."""
    return secrets.token_hex(16)


def main(cursor):
    """Llama a todas las funciones del proyecto."""
    return token_seguro(), usar_inyeccion(), usar_sql(cursor), credenciales(), usar_inseguro()


if __name__ == "__main__":
    main(None)
```
