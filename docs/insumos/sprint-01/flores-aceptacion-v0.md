# SP1-A25 — Pruebas de Aceptación v0 para RF-01 a RF-16

**Responsable:** Mariana Flores López  
**Fecha de entrega:** 2026-09-26

## Condiciones generales de ejecución
Antes de ejecutar cualquier prueba:
* Contar con una instancia de Sentinels disponible en un entorno de pruebas.
* Tener una cuenta de desarrollador de prueba y, cuando sea necesario, una cuenta de administrador.
* Utilizar proyectos y fragmentos de código de prueba, sin credenciales ni información personal real.
* Verificar que las herramientas de análisis y el proveedor LLM estén configurados para las pruebas que los requieran.
* Registrar el resultado real, la evidencia y cualquier incidencia.

> **Regla de seguridad:** Los ejemplos de código de seguridad de esta matriz deben analizarse en el entorno de pruebas de Sentinels. No se deben ejecutar con datos reales ni fuera del entorno aislado previsto por el proyecto.

---

## Casos de prueba de aceptación

### Módulo A — Acceso y administración de proyectos

#### PA-01 — Registro e inicio de sesión
* **RF asociadas:** RF-01 Autenticación

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Comprobar que un usuario puede registrarse e iniciar sesión con sus credenciales. |
| **Precondiciones** | El sistema está disponible y el correo de prueba no está registrado. |
| **Datos de entrada** | Correo válido, contraseña que cumpla las políticas del sistema y datos de registro requeridos. |
| **Pasos** | 1. Abrir el formulario de registro.<br>2. Ingresar los datos.<br>3. Enviar el formulario.<br>4. Cerrar sesión, si el registro inicia sesión automáticamente.<br>5. Iniciar sesión con las credenciales creadas. |
| **Resultado esperado** | La cuenta se registra correctamente y el usuario puede autenticarse y acceder a las funciones correspondientes a su rol. |
| **Estado inicial** | Pendiente |

---

#### PA-02 — Creación de proyecto
* **RF asociadas:** RF-02 Proyectos

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Verificar que el desarrollador puede crear y consultar un proyecto. |
| **Precondiciones** | Usuario autenticado. |
| **Datos de entrada** | Nombre: `ProyectoPrueba`; descripción: Proyecto para validar Sentinels. |
| **Pasos** | 1. Entrar a la sección de proyectos.<br>2. Seleccionar crear proyecto.<br>3. Capturar los datos.<br>4. Guardar.<br>5. Consultar la lista de proyectos. |
| **Resultado esperado** | El proyecto se guarda y aparece en la lista del usuario propietario, con la información capturada. |
| **Estado inicial** | Pendiente |

---

#### PA-03 — Carga de proyecto mediante ZIP
* **RF asociadas:** RF-03 Entrega de código

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Comprobar la carga de un proyecto Python comprimido y el manejo de archivos no permitidos. |
| **Precondiciones** | Usuario autenticado y proyecto creado. |
| **Datos de entrada** | ZIP con un archivo `main.py`; segundo ZIP de prueba con formato inválido o contenido no permitido. |
| **Pasos** | 1. Abrir el proyecto.<br>2. Seleccionar la opción de carga ZIP.<br>3. Cargar el archivo válido.<br>4. Comprobar que se reconoce el código Python.<br>5. Intentar cargar el archivo inválido. |
| **Resultado esperado** | El ZIP válido se procesa y sus archivos Python quedan disponibles para análisis. El archivo inválido o no permitido se rechaza con un mensaje comprensible, sin comprometer el sistema. |
| **Estado inicial** | Pendiente |

---

#### PA-04 — Análisis de repositorio público de GitHub
* **RF asociadas:** RF-04 GitHub

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Verificar que Sentinels puede obtener el código de un repositorio público. |
| **Precondiciones** | Usuario autenticado y acceso a un repositorio público de prueba. |
| **Datos de entrada** | URL de un repositorio público que contenga código Python. |
| **Pasos** | 1. Seleccionar la opción GitHub.<br>2. Ingresar la URL.<br>3. Solicitar la carga o análisis.<br>4. Consultar los archivos obtenidos. |
| **Resultado esperado** | Sentinels obtiene los archivos Python accesibles del repositorio y permite continuar con el análisis. Si la URL es inválida o el repositorio no es accesible, informa el problema. |
| **Estado inicial** | Pendiente |

---

#### PA-05 — Análisis de código pegado
* **RF asociadas:** RF-05 Entrega de código

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Comprobar que se puede proporcionar código Python directamente en la aplicación. |
| **Precondiciones** | Usuario autenticado y proyecto disponible. |
| **Datos de entrada** | `def sumar(a, b): return a + b` |
| **Pasos** | 1. Abrir la opción de pegar código.<br>2. Ingresar el fragmento Python.<br>3. Confirmar la entrada.<br>4. Solicitar el análisis. |
| **Resultado esperado** | El sistema recibe el código y lo procesa sin requerir un archivo ZIP o repositorio GitHub. |
| **Estado inicial** | Pendiente |

---

#### PA-06 — Contexto en lenguaje natural opcional
* **RF asociadas:** RF-06 Contexto

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Validar que se puede proporcionar contexto y que el análisis no depende obligatoriamente de este. |
| **Precondiciones** | Usuario autenticado y código Python disponible. |
| **Datos de entrada** | Contexto: El programa calcula el total de una compra aplicando descuentos. También se realizará una ejecución sin contexto. |
| **Pasos** | 1. Abrir el análisis.<br>2. Ingresar el contexto y ejecutar.<br>3. Registrar el resultado.<br>4. Repetir el análisis sin contexto. |
| **Resultado esperado** | Con contexto, el sistema lo incorpora como información de apoyo. Sin contexto, permite continuar y señala que el análisis no contó con ese dato. |
| **Estado inicial** | Pendiente |

---

### Módulo B — Análisis de buenas prácticas

#### PA-07 — Detección de problemas en nombres
* **RF asociadas:** RF-07 Buenas prácticas

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Verificar la detección de nombres de variables o funciones que no siguen las convenciones de Python. |
| **Precondiciones** | Proyecto Python disponible y reglas de nombres habilitadas. |
| **Datos de entrada** | `def CalcularTotalCompra(Precio): return Precio` |
| **Pasos** | 1. Cargar el fragmento.<br>2. Ejecutar el análisis de buenas prácticas.<br>3. Consultar los hallazgos y sus líneas. |
| **Resultado esperado** | El sistema identifica los nombres que incumplen las convenciones configuradas y muestra su ubicación y recomendación. |
| **Estado inicial** | Pendiente |

---

#### PA-08 — Detección de documentación faltante
* **RF asociadas:** RF-08 Buenas prácticas

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Comprobar que se identifican funciones que carecen de documentación. |
| **Precondiciones** | Proyecto Python disponible. |
| **Datos de entrada** | `def multiplicar(a, b):` seguido de `return a * b`, sin docstring. |
| **Pasos** | 1. Cargar el código.<br>2. Ejecutar el análisis.<br>3. Consultar los hallazgos relacionados con docstrings. |
| **Resultado esperado** | Se reporta la función sin documentación cuando incumple la regla configurada, indicando archivo, línea y recomendación. |
| **Estado inicial** | Pendiente |

---

#### PA-09 — Formato, imports y variables sin uso
* **RF asociadas:** RF-09 Buenas prácticas

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Validar la detección de problemas de formato, imports innecesarios y variables sin uso. |
| **Precondiciones** | Proyecto Python disponible y reglas correspondientes habilitadas. |
| **Datos de entrada** | `import math` y una función con una variable declarada pero no utilizada; incluir formato inconsistente. |
| **Pasos** | 1. Cargar el archivo de prueba.<br>2. Ejecutar el análisis.<br>3. Revisar los resultados de formato, imports y variables. |
| **Resultado esperado** | Los problemas detectables por las reglas habilitadas aparecen identificados con ubicación y explicación. |
| **Estado inicial** | Pendiente |

---

#### PA-10 — Detección de complejidad excesiva
* **RF asociadas:** RF-10 Buenas prácticas

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Comprobar que se identifican funciones cuya complejidad supera el umbral configurado. |
| **Precondiciones** | Reglas de complejidad activas y umbral de prueba conocido. |
| **Datos de entrada** | Función con múltiples condiciones y ramificaciones que supere el umbral configurado. |
| **Pasos** | 1. Configurar o consultar el umbral.<br>2. Cargar la función de prueba.<br>3. Ejecutar el análisis.<br>4. Revisar el hallazgo. |
| **Resultado esperado** | El sistema señala la función que supera el umbral e informa el indicador de complejidad y la ubicación correspondiente. |
| **Estado inicial** | Pendiente |

---

#### PA-11 — Código muerto o duplicado
* **RF asociadas:** RF-11 Buenas prácticas

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Verificar la detección de código que no se utiliza o fragmentos duplicados. |
| **Precondiciones** | Proyecto Python disponible y reglas de código muerto y duplicación activas. |
| **Datos de entrada** | Archivo de prueba con una función sin uso y dos bloques equivalentes. |
| **Pasos** | 1. Cargar el proyecto.<br>2. Ejecutar el análisis.<br>3. Consultar los hallazgos correspondientes. |
| **Resultado esperado** | El sistema identifica los casos detectables de código muerto o duplicado, mostrando su ubicación y explicación. |
| **Estado inicial** | Pendiente |

---

#### PA-12 — Manejo de excepciones
* **RF asociadas:** RF-12 Buenas prácticas

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Comprobar que se detectan prácticas inadecuadas en el manejo de excepciones. |
| **Precondiciones** | Reglas de manejo de excepciones habilitadas. |
| **Datos de entrada** | `try:` seguido de una operación y `except: pass`. |
| **Pasos** | 1. Cargar el código.<br>2. Ejecutar el análisis.<br>3. Consultar los hallazgos relacionados con excepciones. |
| **Resultado esperado** | El sistema señala el manejo inadecuado de excepciones cuando corresponda a las reglas habilitadas y proporciona una explicación o recomendación. |
| **Estado inicial** | Pendiente |

---

### Módulo C — Análisis de seguridad

#### PA-13 — Detección de inyección de código
* **RF asociadas:** RF-13 Seguridad

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Comprobar que Sentinels identifica el uso potencialmente inseguro de `eval()` o `exec()`. |
| **Precondiciones** | Proyecto de prueba disponible y reglas de seguridad activas. |
| **Datos de entrada** | `def procesar(entrada):` seguido de `eval(entrada)`. |
| **Pasos** | 1. Cargar el fragmento sin ejecutarlo.<br>2. Ejecutar el análisis estático.<br>3. Consultar los hallazgos.<br>4. Revisar severidad, línea y recomendación. |
| **Resultado esperado** | El sistema identifica el uso potencialmente peligroso de `eval()` y presenta un hallazgo con ubicación, explicación y severidad asignada conforme a las reglas. |
| **Estado inicial** | Pendiente |

---

#### PA-14 — Detección de inyección SQL
* **RF asociadas:** RF-14 Seguridad

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Verificar la detección de consultas SQL construidas de forma insegura. |
| **Precondiciones** | Reglas de seguridad SQL activas. |
| **Datos de entrada** | `query = "SELECT * FROM usuarios WHERE nombre = '" + nombre + "'"` |
| **Pasos** | 1. Cargar el código de prueba.<br>2. Ejecutar el análisis estático.<br>3. Consultar los hallazgos de seguridad. |
| **Resultado esperado** | Sentinels identifica la construcción potencialmente vulnerable de la consulta y muestra el archivo, línea, explicación y recomendación de parametrización. |
| **Estado inicial** | Pendiente |

---

#### PA-15 — Detección de secretos incrustados
* **RF asociadas:** RF-15 Seguridad

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Comprobar que se detectan posibles contraseñas, tokens o claves escritas directamente en el código. |
| **Precondiciones** | Reglas de detección de secretos habilitadas. |
| **Datos de entrada** | `API_KEY = "TEST_SECRET_PLACEHOLDER"` |
| **Pasos** | 1. Cargar el archivo de prueba.<br>2. Ejecutar el análisis.<br>3. Consultar los hallazgos relacionados con secretos. |
| **Resultado esperado** | El sistema detecta el valor que coincide con los patrones configurados y muestra su ubicación y recomendación para utilizar variables de entorno o un mecanismo seguro de gestión de secretos. |
| **Estado inicial** | Pendiente |

---

#### PA-16 — Detección de funciones inseguras
* **RF asociadas:** RF-16 Seguridad

| Campo | Descripción |
| :--- | :--- |
| **Objetivo** | Verificar la detección de funciones o prácticas inseguras contempladas por las reglas de Sentinels. |
| **Precondiciones** | Reglas de funciones inseguras habilitadas. |
| **Datos de entrada** | Fragmento de código que utilice una función incluida en las reglas de seguridad configuradas, como una llamada insegura a `subprocess`. |
| **Pasos** | 1. Cargar el fragmento.<br>2. Ejecutar el análisis estático.<br>3. Consultar el reporte de seguridad. |
| **Resultado esperado** | El sistema identifica la llamada insegura contemplada por las reglas, indica su ubicación y presenta una explicación y recomendación de corrección. |
| **Estado inicial** | Pendiente |