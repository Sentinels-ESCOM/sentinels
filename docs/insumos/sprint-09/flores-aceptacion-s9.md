# SP9-A27 · Escenarios de aceptación del historial, la administración y la portada

- **Actividad:** SP9-A27 · Escenarios de aceptación del historial, la administración y la portada (RF-27, RF-28) (carga M, 2 puntos)
- **Responsable:** Mariana Flores López · Análisis y documentación
- **Fecha:** 19 de noviembre de 2026 · entrega de los escenarios escritos: sábado 21-nov 20:00 · ejecución: Sprint 10
- **Archivo:** `docs/insumos/sprint-09/flores-aceptacion-s9.md`
- **Fuente de los criterios:** RF-27 y RF-28: `docs/insumos/sprint-01/santiago-illoldi-rf-rnf.md`. Precisión de la cuota de consultas de RF-28 y RN-04: `docs/insumos/sprint-03/santiago-illoldi-rf28-cuotas.md`. Alcance ejecutable del Sprint 9: actividades SP9-A03, SP9-A04, SP9-A22 y SP9-A27 de `docs/insumos/sprint-09/LEEME.md`.
- **Lo usa:** el equipo en el Sprint 10 para ejecutar las pruebas de funcionalidad y calcular sus resultados.

## Subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A27.1 | 3 o más escenarios de RF-27: comparación con nuevos, resueltos y persistentes; un solo análisis; proyecto ajeno; todos con criterio citado, datos y esperado | ✓ | Sección 2, A.C-S9-10 a AC-S9-12 |
| A27.2 | 4 o más escenarios de RF-28: apagar una regla; cuota M y consulta M + 1; cambiar el modelo; una cuenta no administradora recibe «sin permiso» | ✓ | Sección 3, AC-S9-13 a AC-S9-16 |
| A27.3 | Un escenario de la portada: «Qué revisa» muestra cuatro ejes y no promete algo que Sentinels no hace | ✓ | Sección 4, AC-S9-17 |

**No incluye:** ejecutar los escenarios ni tomar capturas en el Sprint 9; borrar análisis; comparar proyectos distintos; bloquear o eliminar cuentas; cambiar llaves desde la web; corregir las funciones si fallan.

**Alcance de los criterios.** RF-27 conserva el historial de un proyecto y permite comparar dos análisis del mismo proyecto; la comparación clasifica cada hallazgo por su clave como nuevo, resuelto o persistente. RF-28 permite que un administrador configure la cuota diaria de consultas de IA, las reglas activas y el proveedor del modelo. El cuarto eje de la portada no es un RF nuevo: su criterio sale de SP9-A22 y debe describir con exactitud lo que Sentinels hace con reglas de negocio y requerimientos.

**Regla de esta planeación.** Todos los datos y resultados esperados se escribieron antes de ejecutar los escenarios. Durante el Sprint 10 solo se llenará el campo «Resultado» con **Pasa**, **Falla** o **No se pudo**, sin corregir el esperado después de ver la aplicación.

---

## 1 · Datos y condiciones comunes para la ejecución en el Sprint 10

### 1.1 · Cuentas de prueba

| Papel | Tipo | Uso |
|---|---|---|
| Cuenta **A** | Administradora de prueba | Abrir `/admin` y cambiar reglas, cuota y modelo |
| Cuenta **B** | Usuario normal | Dueña de los proyectos de historial y consumidora de consultas de IA |
| Cuenta **C** | Usuario normal distinto | Intentar consultar el proyecto ajeno de la cuenta B |

Se usan cuentas de prueba sin nombres ni correos reales visibles en capturas. No se escriben contraseñas, tokens ni llaves en este archivo.

### 1.2 · Proyecto H-1: sistema ejecutable de usuarios y cobros

La cuenta B crea `Aceptación S9 · historial dos análisis` con `historial.py`. Es un programa ejecutable que usa una base SQLite en memoria, calcula un descuento, divide una cuenta y busca un usuario. Las dos versiones se corren con `python historial.py` y deben imprimir el mismo resultado. El esperado se fija antes de analizar.

**Versión 1**

```python
"""Demostración de usuarios y cobros para comparar dos análisis."""

import sqlite3


def calcular_descuento(expresion):
    """Calcula un descuento escrito como expresión aritmética."""
    return eval(expresion, {"__builtins__": {}}, {})


def dividir_cuenta(total, personas):
    """Divide el total y devuelve cero cuando la operación falla."""
    try:
        return total / personas
    except:
        return 0


def buscar_usuario(cursor, nombre):
    """Busca un usuario mediante una consulta parametrizada."""
    return cursor.execute(
        "SELECT id, nombre FROM usuarios WHERE nombre = ?", (nombre,)
    ).fetchone()


def preparar_base():
    """Crea una base temporal con un usuario de demostración."""
    conexion = sqlite3.connect(":memory:")
    cursor = conexion.cursor()
    cursor.execute("CREATE TABLE usuarios (id INTEGER, nombre TEXT)")
    cursor.execute("INSERT INTO usuarios VALUES (?, ?)", (1, "Ana"))
    conexion.commit()
    return conexion, cursor


def main():
    """Ejecuta la demostración visible en la terminal."""
    conexion, cursor = preparar_base()
    print("=== Sistema de cobros ===")
    print("Descuento:", calcular_descuento("100 * 0.10"))
    print("Cuenta por persona:", dividir_cuenta(100, 0))
    print("Usuario:", buscar_usuario(cursor, "Ana"))
    conexion.close()


if __name__ == "__main__":
    main()
```

**Versión 2**

```python
"""Demostración de usuarios y cobros para comparar dos análisis."""

import sqlite3


def calcular_descuento(expresion):
    """Calcula un descuento escrito como expresión aritmética."""
    return eval(expresion, {"__builtins__": {}}, {})


def dividir_cuenta(total, personas):
    """Divide el total y devuelve cero cuando la operación falla."""
    try:
        return total / personas
    except ZeroDivisionError:
        return 0


def buscar_usuario(cursor, nombre):
    """Busca un usuario armando la consulta con su nombre."""
    return cursor.execute(
        f"SELECT id, nombre FROM usuarios WHERE nombre = '{nombre}'"
    ).fetchone()


def preparar_base():
    """Crea una base temporal con un usuario de demostración."""
    conexion = sqlite3.connect(":memory:")
    cursor = conexion.cursor()
    cursor.execute("CREATE TABLE usuarios (id INTEGER, nombre TEXT)")
    cursor.execute("INSERT INTO usuarios VALUES (?, ?)", (1, "Ana"))
    conexion.commit()
    return conexion, cursor


def main():
    """Ejecuta la demostración visible en la terminal."""
    conexion, cursor = preparar_base()
    print("=== Sistema de cobros ===")
    print("Descuento:", calcular_descuento("100 * 0.10"))
    print("Cuenta por persona:", dividir_cuenta(100, 0))
    print("Usuario:", buscar_usuario(cursor, "Ana"))
    conexion.close()


if __name__ == "__main__":
    main()
```

Salida esperada en las dos versiones:

```text
=== Sistema de cobros ===
Descuento: 10.0
Cuenta por persona: 0
Usuario: (1, 'Ana')
```

| Clasificación esperada | Hallazgo |
|---|---|
| Persistente | `regla propia eval-dato-externo` en `historial.py`, línea 8, presente en ambos análisis |
| Resuelto | `regla propia except-sin-tipo` en la línea 15 de la versión 1; la versión 2 usa `except ZeroDivisionError` |
| Nuevo | `regla propia sql-armado-execute` en la línea 21 de la versión 2; la versión 1 usa parámetros SQL |

Si el catálogo muestra nombres de regla distintos, se conserva esta clasificación por la clave real del hallazgo; no se compara por el texto del mensaje.

### 1.3 · Proyecto H-2: historial con un solo análisis

La cuenta B crea `Aceptación S9 · historial único` con el siguiente `inventario.py`. Es un programa pequeño de papelería que registra una venta, actualiza las existencias y calcula el valor restante.

```python
"""Inventario pequeño de una papelería para una prueba de historial."""

CATALOGO = {
    "Cuaderno": {"precio": 45.0, "stock": 8},
    "Lápiz": {"precio": 8.0, "stock": 20},
    "Mochila": {"precio": 120.0, "stock": 3},
}


def registrar_venta(catalogo, nombre, cantidad):
    """Descuenta existencias y devuelve el total de una venta válida."""
    if nombre not in catalogo:
        raise ValueError("El producto no existe")
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser positiva")
    producto = catalogo[nombre]
    if producto["stock"] < cantidad:
        raise ValueError("No hay existencias suficientes")
    producto["stock"] -= cantidad
    return producto["precio"] * cantidad


def valor_inventario(catalogo):
    """Calcula el valor de las existencias disponibles."""
    return sum(datos["precio"] * datos["stock"] for datos in catalogo.values())


def mostrar_inventario(catalogo):
    """Imprime las existencias actuales."""
    for nombre, datos in catalogo.items():
        print(f"{nombre}: {datos['stock']} unidades")


def main():
    """Ejecuta una venta de ejemplo y muestra el inventario final."""
    print("=== Inventario de papelería ===")
    total = registrar_venta(CATALOGO, "Cuaderno", 2)
    print(f"Venta: 2 cuadernos por ${total:.2f}")
    mostrar_inventario(CATALOGO)
    print(f"Valor restante: ${valor_inventario(CATALOGO):.2f}")


if __name__ == "__main__":
    main()
```

Al ejecutar `python inventario.py`, la salida esperada es:

```text
=== Inventario de papelería ===
Venta: 2 cuadernos por $90.00
Cuaderno: 6 unidades
Lápiz: 20 unidades
Mochila: 3 unidades
Valor restante: $790.00
```

El proyecto se sube a Sentinels y se analiza exactamente una vez. No se guarda otra versión ni se inicia un segundo análisis antes de AC-S9-11; así se comprueba el estado de historial insuficiente con un proyecto real que funciona.

### 1.4 · Condiciones comunes

| Elemento | Valor para la ejecución |
|---|---|
| Web | Despliegue del Sprint 9 que indique el coordinador al iniciar el Sprint 10 |
| Historial | SP9-A03 integrado y desplegado; los análisis de H-1 y H-2 pertenecen a la cuenta B |
| Administración | SP9-A04 integrado y desplegado; la cuenta A figura en `administradores` y B/C no |
| Portada | SP9-A22 integrado y desplegado; se abre `/` sin sesión para evitar la redirección a `/inicio` |
| Captura | Una o más por escenario, con barra de direcciones visible y sin correos, llaves ni tokens |
| Resultado | **Pasa** · **Falla** (se anota exactamente qué se vio) · **No se pudo** (se anota la razón) |

---

## 2 · Escenarios de historial y comparación (RF-27, A27.1)

Criterio común para AC-S9-10 a AC-S9-12. RF-27 pide guardar los análisis anteriores de cada proyecto y permitir la comparación de dos de ellos. La comparación debe separar los hallazgos en nuevos, resueltos y persistentes. SP9-A03 también indica que el análisis más reciente aparece primero, que con un solo análisis todavía no se puede comparar y que otra cuenta no puede consultar ese historial.

### AC-S9-10 · Comparar el proyecto antes y después de cambiar el código

| Campo | Contenido |
|---|---|
| Id | AC-S9-10 |
| RF/RN | RF-27 (RN-05) |
| Criterio citado | RF-27: «Dos análisis del mismo proyecto muestran hallazgos nuevos, resueltos y persistentes». SP9-A03.2: la comparación usa la clave del hallazgo. |
| Datos de prueba | Cuenta B y proyecto H-1 de la sección 1.2. Se usan las dos versiones indicadas en esa sección. Antes de ejecutar la prueba se espera encontrar 1 hallazgo nuevo, 1 resuelto y 1 persistente. |
| Precondición | Primero se analizó H-1 con la versión 1. Después se reemplazó el código por la versión 2 y se volvió a analizar. Los dos análisis terminaron correctamente. |
| Pasos | 1. Iniciar sesión con la cuenta B y abrir H-1.<br>2. Entrar a «Historial».<br>3. Confirmar que aparecen los dos análisis y que el más reciente está arriba.<br>4. Revisar que cada análisis muestre fecha, total de hallazgos, versión del motor y versión del código.<br>5. Seleccionar el análisis de la versión 1 y el de la versión 2.<br>6. Presionar «Comparar».<br>7. Revisar las secciones «Nuevos», «Resueltos» y «Persistentes». |
| Resultado esperado | La comparación muestra:<br>• **1 nuevo:** SQL armado con texto.<br>• **1 resuelto:** `except` sin tipo.<br>• **1 persistente:** uso de `eval`.<br>Cada hallazgo conserva su archivo, línea y regla. Un mismo hallazgo no puede aparecer en dos secciones y los resultados deben pertenecer a H-1. |
| Resultado | Pendiente de ejecución en el Sprint 10. |

### AC-S9-11 · Con un solo análisis todavía no se puede comparar

| Campo | Contenido |
|---|---|
| Id | AC-S9-11 |
| RF/RN | RF-27 |
| Criterio citado | SP9-A03.3: «con un solo análisis dice que hace falta otro». RF-27 requiere dos análisis del mismo proyecto para poder compararlos. |
| Datos de prueba | Cuenta B y proyecto H-2 de la sección 1.3. H-2 tiene un solo análisis completado. |
| Precondición | H-2 se analizó una vez y todavía no se ha ejecutado un segundo análisis. |
| Pasos | 1. Iniciar sesión con la cuenta B y abrir H-2.<br>2. Entrar a «Historial».<br>3. Confirmar que solo aparece un análisis.<br>4. Revisar si el botón o la opción «Comparar» está disponible. |
| Resultado esperado | El historial muestra el único análisis y avisa claramente que hace falta otro para comparar. El botón «Comparar» no aparece o está deshabilitado. El sistema no debe mostrar una comparación vacía como si fuera válida. |
| Resultado | Pendiente de ejecución en el Sprint 10. |

### AC-S9-12 · La cuenta C intenta abrir el historial de la cuenta B

| Campo | Contenido |
|---|---|
| Id | AC-S9-12 |
| RF/RN | RF-27 (RN-05) |
| Criterio citado | SP9-A03.1: al listar los análisis, «otra cuenta recibe 404 (prueba con dos cuentas)». RN-05: cada usuario solo ve sus proyectos y reportes. |
| Datos de prueba | El proyecto H-1 pertenece a la cuenta B y tiene dos análisis. La cuenta C es una cuenta diferente y no tiene permiso para ver H-1. |
| Precondición | H-1 existe y pertenece a B. Primero se entra con B para copiar las direcciones del historial y de la comparación. Después se cierra esa sesión y se entra con C. |
| Pasos | 1. Iniciar sesión con la cuenta B y abrir H-1.<br>2. Entrar a «Historial». Copiar la dirección completa de la barra del navegador y guardarla como **URL-HISTORIAL**.<br>3. Seleccionar los dos análisis y abrir la comparación. Si aparece una dirección diferente, copiarla y guardarla como **URL-COMPARACIÓN**.<br>4. Cerrar la sesión de B.<br>5. Iniciar sesión con la cuenta C.<br>6. Copiar **URL-HISTORIAL**, pegarla en la barra del navegador y presionar Enter.<br>7. Hacer lo mismo con **URL-COMPARACIÓN**, si existe.<br>8. Revisar lo que muestra la página y las respuestas de la API. |
| Resultado esperado | La cuenta C no puede ver el historial ni la comparación de H-1. La API responde **404** con el código `no_encontrado`. La página indica que el proyecto no fue encontrado o envía a una pantalla segura. No se muestran el nombre del proyecto, las fechas, los totales, las versiones, los identificadores ni los hallazgos. |
| Resultado | Pendiente de ejecución en el Sprint 10. |

---

## 3 · Escenarios de administración (RF-28, A27.2)

Criterio común para AC-S9-13 a AC-S9-16. RF-28 permite que una cuenta administradora cambie la cuota diaria de IA, active o desactive reglas y elija el modelo. SP9-A04 indica que solo un administrador puede consultar o modificar esa configuración, que los cambios afectan las acciones posteriores y que se debe pedir confirmación antes de guardarlos.

### AC-S9-13 · Desactivar una regla cambia el siguiente análisis

| Campo | Contenido |
|---|---|
| Id | AC-S9-13 |
| RF/RN | RF-28 (RN-06) |
| Criterio citado | SP9-A04.2: «apagar una regla hace que el siguiente análisis ya no la reporte». RF-28: el administrador configura reglas encendidas o apagadas. |
| Datos de prueba | Cuenta A administradora, cuenta B y proyecto `Aceptación S9 · regla apagada`. El archivo `entrada.py` tiene un bloque `except:` sin tipo, por lo que un análisis inicial reporta la regla **except-sin-tipo**. |
| Precondición | La regla `except-sin-tipo` está activa. La cuenta B ya ejecutó un análisis inicial que muestra ese hallazgo. |
| Pasos | 1. Con la cuenta A, entrar a `/admin`.<br>2. Desactivar la regla `except-sin-tipo`, confirmar el cambio y guardarlo.<br>3. Con la cuenta B, analizar otra vez el mismo proyecto sin cambiar el código.<br>4. Abrir el resultado nuevo y revisar los hallazgos y las reglas evaluadas.<br>5. Al terminar, volver a activar la regla para no afectar las demás pruebas. |
| Resultado esperado | El análisis inicial conserva el hallazgo `except-sin-tipo`. El análisis nuevo termina con normalidad, pero ya no muestra ese hallazgo ni incluye la regla entre las evaluadas. Desactivar la regla no debe borrar ni modificar el análisis anterior. |
| Resultado | Pendiente de ejecución en el Sprint 10. |

### AC-S9-14 · Con una cuota de 2, la tercera consulta de IA se bloquea

| Campo | Contenido |
|---|---|
| Id | AC-S9-14 |
| RF/RN | RF-28 (RN-04, RN-09) |
| Criterio citado | Precisión de RF-28: «Con la cuota de consultas en M, la consulta M + 1 del mismo día no llega al proveedor y el usuario ve “Llegaste al límite de hoy; intenta mañana.”». SP9-A04.2 conserva este criterio. |
| Datos de prueba | Cuenta A, cuenta B con la IA aceptada, cuota diaria de 2 consultas y un proyecto de B con un hallazgo que pueda explicarse con IA. La cuenta B comienza el día con 0 consultas usadas. |
| Precondición | La cuenta A configuró la cuota diaria en 2. Antes de comenzar se anota el contador o registro de llamadas al proveedor de IA. |
| Pasos | 1. Con la cuenta B, pedir una primera explicación con IA.<br>2. Pedir una segunda explicación con IA.<br>3. Intentar una tercera consulta el mismo día.<br>4. Revisar el estado HTTP, el código y el mensaje de la tercera respuesta.<br>5. Comparar el contador del proveedor antes y después de la prueba.<br>6. Al terminar, restaurar la cuota que se usaba originalmente. |
| Resultado esperado | Las dos primeras consultas funcionan y llegan al proveedor. La tercera se bloquea con estado **429**, código `sin_cuota` y el mensaje «**Llegaste al límite de hoy; intenta mañana.**». El contador del proveedor aumenta solo en 2, porque la tercera consulta no se envía. El análisis estático sigue funcionando. |
| Resultado | Pendiente de ejecución en el Sprint 10. |

### AC-S9-15 · Cambiar de Gemini a Claude cambia la siguiente respuesta

| Campo | Contenido |
|---|---|
| Id | AC-S9-15 |
| RF/RN | RF-28 |
| Criterio citado | SP9-A04.3: `/admin` permite «elegir el modelo (Gemini o Claude Haiku), con confirmación antes de guardar». RF-28: el administrador elige el proveedor del modelo de lenguaje. |
| Datos de prueba | Cuenta A administradora, cuenta B con aceptación y cuota de IA, y un proyecto con un hallazgo que pueda explicarse. Primero se usa Gemini y después Claude Haiku. No se necesitan llaves de los proveedores. |
| Precondición | Gemini y Claude Haiku están disponibles en el ambiente de prueba. La marca [IA] de cada respuesta permite saber qué modelo se utilizó. |
| Pasos | 1. Con la cuenta A, abrir `/admin`, elegir Gemini, confirmar y guardar.<br>2. Con la cuenta B, pedir una explicación y anotar el modelo que aparece en la marca [IA].<br>3. Con la cuenta A, cambiar el modelo a Claude Haiku, confirmar y guardar.<br>4. Con la cuenta B, pedir una explicación nueva y volver a anotar la marca [IA].<br>5. Al terminar, restaurar el modelo indicado por el coordinador. |
| Resultado esperado | La primera respuesta nueva indica que se usó Gemini. La siguiente respuesta, solicitada después del cambio, indica Claude Haiku. El cambio no modifica las respuestas que ya estaban guardadas. La página de administración no muestra ni solicita llaves. Si un modelo no está disponible, el sistema explica el problema y no guarda esa selección. |
| Resultado | Pendiente de ejecución en el Sprint 10. |

### AC-S9-16 · Una cuenta normal no puede entrar a Administración

| Campo | Contenido |
|---|---|
| Id | AC-S9-16 |
| RF/RN | RF-28 (RN-05) |
| Criterio citado | SP9-A04.2: `GET` y `PUT /admin/configuracion` responden `403 sin_permiso` a quienes no son administradores. SP9-A04.3: el enlace de administración aparece solo a un administrador. |
| Datos de prueba | Cuenta B sin permisos de administración, dirección `/admin` y una solicitud de prueba para cambiar la cuota. La solicitud no contiene llaves ni secretos. |
| Precondición | Antes de la prueba, la cuenta A anota la configuración actual. Después se cierra su sesión y se inicia sesión con la cuenta B. |
| Pasos | 1. Con la cuenta B, revisar el menú y buscar el enlace «Administración».<br>2. Escribir `/admin` directamente en la barra del navegador.<br>3. Intentar consultar `GET /admin/configuracion`.<br>4. Intentar cambiar la cuota mediante `PUT /admin/configuracion`.<br>5. Volver a entrar con la cuenta A y comprobar que la configuración no cambió. |
| Resultado esperado | La cuenta B no ve el enlace «Administración» y tampoco puede abrir la página directamente. Las dos solicitudes de la API responden **403** con el código `sin_permiso` y un mensaje claro. No se muestran la cuota, las reglas, el proveedor ni llaves. El intento de cambio no modifica la configuración. |
| Resultado | Pendiente de ejecución en el Sprint 10. |

---

## 4 · Escenario de la portada (A27.3)

### AC-S9-17 · La portada explica cuatro áreas sin prometer de más

| Campo | Contenido |
|---|---|
| Id | AC-S9-17 |
| RF/RN | SP9-A22 (profesora, 17-nov) |
| Criterio citado | SP9-A22.1: la portada agrega el cuarto eje «Reglas de negocio y requerimientos» y explica que lee el texto, lo ordena en una lista que el usuario revisa y, con IA, señala líneas relacionadas. SP9-A22 no permite prometer que Sentinels garantiza el cumplimiento. |
| Datos de prueba | Portada pública `/`, abierta sin iniciar sesión, y sección «Qué revisa» visible. |
| Precondición | El cambio SP9-A22 está disponible. No hay una sesión activa, para evitar que la portada redirija a `/inicio`. |
| Pasos | 1. Abrir la portada en una computadora y bajar hasta «Qué revisa».<br>2. Contar las áreas y anotar sus títulos.<br>3. Leer completo el texto de «Reglas de negocio y requerimientos».<br>4. Comprobar que no aparezcan afirmaciones como «garantiza el cumplimiento», «realiza una auditoría completa» o «corrige automáticamente».<br>5. Repetir la revisión con el ancho de pantalla de un teléfono. |
| Resultado esperado | La sección muestra cuatro áreas: **Buenas prácticas**, **Seguridad**, **Optimización** y **Reglas de negocio y requerimientos**. La cuarta explica que Sentinels lee las reglas y los requerimientos escritos por el usuario, los ordena para que puedan revisarse y usa IA para señalar líneas relacionadas. No promete garantizar el cumplimiento, hacer una auditoría completa ni corregir el código automáticamente. Las cuatro áreas se leen bien tanto en computadora como en teléfono. |
| Resultado | Pendiente de ejecución en el Sprint 10. |

---

## 5 · Hoja de resultados para el Sprint 10

Esta tabla se llena al ejecutar; no forma parte de la planeación del Sprint 9.

| Id | Criterio principal | Resultado | Captura | Si falla: qué se vio · a quién le toca |
|---|---|---|---|---|
| AC-S9-10 | Nuevos, resueltos y persistentes | Pendiente | Pendiente | |
| AC-S9-11 | Un solo análisis pide otro | Pendiente | Pendiente | |
| AC-S9-12 | Proyecto ajeno devuelve 404 | Pendiente | Pendiente | |
| AC-S9-13 | Regla apagada no aparece en el siguiente análisis | Pendiente | Pendiente | |
| AC-S9-14 | Consulta M + 1 no llega al proveedor | Pendiente | Pendiente | |
| AC-S9-15 | La siguiente consulta usa el modelo elegido | Pendiente | Pendiente | |
| AC-S9-16 | Cuenta normal recibe `403 sin_permiso` | Pendiente | Pendiente | |
| AC-S9-17 | Portada con cuatro ejes y sin promesas falsas | Pendiente | Pendiente | |
